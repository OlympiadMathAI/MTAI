"""Continue the Pilot 004 LoRA with answer-only Soup SFT for factorization tasks."""

import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.planner_soup import MODEL, REVISION, _hash, _snapshot

ROWS = 128
EPOCHS = 2
BATCH = 2
ACCUMULATION = 4
STEPS = 32
MAX_LENGTH = 1024
LR = 1e-4
SEED = 42
INITIAL_SCALE = 1024.0


def _schedule(name):
    """Select the fixed split and optimizer count independently of the supplied data."""
    if name == "certificate":
        return ROWS, STEPS
    if name == "identity":
        return 256, 64
    raise ValueError("Expected the certificate or identity schedule")


def _config(directory):
    from soup_cli.config.schema import SoupConfig

    return SoupConfig(
        base=MODEL, task="sft", backend="transformers", output=str(directory),
        data=dict(train="train.jsonl", format="chatml", max_length=MAX_LENGTH,
                  train_on_responses_only=True, val_split=0.0),
        training=dict(
            epochs=EPOCHS, batch_size=BATCH, gradient_accumulation_steps=ACCUMULATION,
            gradient_checkpointing=True, lr=LR, quantization="none", train_on_eot=True,
            optimizer="adamw_torch", weight_decay=0.0, max_grad_norm=1.0,
            scheduler="cosine", warmup_ratio=0.0, seed=SEED, data_seed=SEED,
            logging_steps=1, save_steps=1000, packing=False, rewind_log=False,
            lora=dict(r=16, alpha=32, dropout=0.05,
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]),
        ),
    )


def _chats(rows, *, expected_rows=ROWS):
    if len(rows) != expected_rows:
        raise ValueError(f"Expected {expected_rows} training examples")
    chats = []
    for row in rows:
        prompt, answer = row["prompt"], row["answer"]
        if ([m["role"] for m in prompt] != ["system", "user"]
                or not all(isinstance(t, str) and t.strip() for t in
                           (prompt[0]["content"], prompt[1]["content"], answer))):
            raise ValueError("Expected a system message, user question and nonempty answer")
        chats.append({"messages": [*prompt, {"role": "assistant", "content": answer}]})
    return chats


def _exact_feature(tok, chat, feature):
    """Retain complete template tokens but supervise only the answer through EOS."""
    def render(messages, generate=False):
        return tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=generate,
                                       return_dict=False)

    full, prompt, prefix = render(chat), render(chat[:-1]), render(chat[:-1], True)
    start = len(prefix)
    if (len(full) > MAX_LENGTH or feature["input_ids"] != full
            or feature["attention_mask"] != [1] * len(full)
            or full[:start] != prefix or prefix[:len(prompt)] != prompt):
        raise ValueError("Soup changed or truncated a complete prompt or answer")
    endings = [i for i in range(start, len(full)) if full[i] == tok.eos_token_id]
    if len(endings) != 1 or endings[0] <= start:
        raise ValueError("Expected one nonempty response ending at EOS")
    stop = endings[0] + 1
    if tok.decode(full[start:stop-1], clean_up_tokenization_spaces=False) != chat[-1]["content"]:
        raise ValueError("Assistant tokens differ from the supplied answer")
    source = feature["labels"]
    if (len(source) != len(full) or any(x != -100 for x in source[:len(prompt)])
            or source[start:stop] != full[start:stop]):
        raise ValueError("Soup supervised the prompt or masked part of the answer")
    # Soup's incremental template fallback can also label the assistant header
    # and a newline following the terminator. Neither is a generation target.
    labels = [-100] * len(full)
    labels[start:stop] = full[start:stop]
    return dict(input_ids=full, labels=labels, attention_mask=[1]*len(full),
                assistant_masks=[int(x != -100) for x in labels])


def _audit_batch(features, batch, pad_id):
    inputs, labels, attention = (batch[k].tolist() for k in ("input_ids", "labels", "attention_mask"))
    for row, ids, targets, mask in zip(features, inputs, labels, attention, strict=True):
        padding = len(ids) - len(row["input_ids"])
        if (ids != row["input_ids"] + [pad_id] * padding
                or targets != row["labels"] + [-100] * padding
                or mask != row["attention_mask"] + [0] * padding):
            raise ValueError("Actual collator changed tokens, targets or padding")


def _supervision(trainer, tok, chats):
    from datasets import Dataset

    features = [_exact_feature(tok, chat["messages"], source)
                for chat, source in zip(chats, trainer.train_dataset, strict=True)]
    trainer.train_dataset = Dataset.from_list(features)
    for start in range(0, len(features), BATCH):
        pair = [trainer.train_dataset[i] for i in range(start, start + BATCH)]
        _audit_batch(features[start:start+BATCH], trainer.data_collator(pair), tok.pad_token_id)
    supervised = sum(sum(f["assistant_masks"]) for f in features)
    return dict(examples=len(features), supervised_tokens=supervised,
                total_supervised_tokens=supervised * EPOCHS, supervised_eos=len(features),
                max_tokens=max(len(f["input_ids"]) for f in features),
                supervision_sha256=hashlib.sha256(json.dumps(features, sort_keys=True).encode()).hexdigest())


def _wrapper(model, tokenizer, chats, directory, device="cuda"):
    from soup_cli.trainer.sft import SFTTrainerWrapper

    class PilotSFT(SFTTrainerWrapper):
        def _setup_transformers(self, cfg, tcfg):
            # Do not create a fresh adapter or reload the base.
            self.model, self.tokenizer = model, tokenizer

    engine = PilotSFT(_config(directory), device=device, report_to="none")
    engine.setup({"train": chats})
    return engine


def _settings(trainer, model, *, expected_rows=ROWS):
    args = trainer.args
    args.save_strategy = "no"
    args.save_only_model = True
    args.logging_nan_inf_filter = False
    expected = dict(
        world_size=1, num_train_epochs=EPOCHS, per_device_train_batch_size=BATCH,
        gradient_accumulation_steps=ACCUMULATION, gradient_checkpointing=True,
        max_length=MAX_LENGTH, packing=False, learning_rate=LR, seed=SEED, data_seed=SEED,
        lr_scheduler_type="cosine", warmup_steps=0, weight_decay=0, optim="adamw_torch",
        logging_steps=1, fp16=True, bf16=False, dataloader_drop_last=False,
    )
    for k, v in expected.items():
        if getattr(args, k) != v:
            raise RuntimeError(f"Unexpected SFT setting for {k}")
    if (trainer.model is not model or args.max_steps > 0 or args.report_to
            or len(trainer.train_dataset) != expected_rows or trainer.eval_dataset is not None):
        raise RuntimeError("Unexpected SFT model, split or training override")
    return {k: getattr(args, k) for k in expected}


def _scale(trainer):
    # Use a conservative FP16 start. The default 65536 can skip early updates
    # while the dynamic scaler learns the range of the new task.
    scaler = trainer.accelerator.scaler
    if scaler is None or not scaler.is_enabled():
        raise RuntimeError("Expected FP16 gradient scaling")
    scaler.load_state_dict({**scaler.state_dict(), "scale": INITIAL_SCALE})
    if scaler.get_scale() != INITIAL_SCALE:
        raise RuntimeError("Could not set the starting loss scale")


def _metrics(state, optimizer_steps, *, expected_steps=STEPS):
    # Trainer.global_step advances on AMP overflows. The cosine scheduler only
    # advances after successful optimizer steps on a single GPU.
    rows = [r for r in state.log_history if "loss" in r]
    if (optimizer_steps != expected_steps or state.global_step != expected_steps
            or [r["step"] for r in rows] != list(range(1, expected_steps + 1))
            or state.epoch != EPOCHS):
        raise RuntimeError("Incomplete SFT epochs, steps or loss history")
    losses = [float(r["loss"]) for r in rows]
    final, = [float(r["train_loss"]) for r in state.log_history if "train_loss" in r]
    if any(not math.isfinite(v) or v < 0 for v in [final, *losses]):
        raise RuntimeError("Invalid SFT loss")
    return dict(steps=state.global_step, optimizer_steps=optimizer_steps, initial_loss_scale=INITIAL_SCALE,
                training_loss=final, step_losses=losses, lr=LR)


def train(model, tokenizer, rows, output: Path, *, schedule="certificate") -> dict:
    """Run certificate (003) or identity (004) SFT and export the candidate LoRA to output/adapter."""
    expected_rows, expected_steps = _schedule(schedule)
    chats = _chats(rows, expected_rows=expected_rows)
    import torch

    if (not torch.is_grad_enabled() or torch.cuda.device_count() != 1
            or "T4" not in torch.cuda.get_device_name(0)):
        raise RuntimeError("Expected one visible free T4 with gradients enabled")
    if (set(model.peft_config) != {"default"} or model.peft_config["default"].revision != REVISION
            or model.get_input_embeddings().weight.dtype != torch.float16):
        raise ValueError("Expected the pinned Pilot 004 adapter on the frozen FP16 base")
    output.mkdir(parents=True, exist_ok=True)
    adapter = output / "adapter"
    if adapter.exists():
        raise FileExistsError("Refusing to overwrite an existing candidate")
    before, before_sha, n = _snapshot(model)
    side, cache = tokenizer.padding_side, model.config.use_cache
    tokenizer.padding_side, model.config.use_cache = "right", False
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    try:
        with TemporaryDirectory(dir=output, prefix="soup-") as directory:
            engine = _wrapper(model, tokenizer, chats, directory)
            settings = _settings(engine.trainer, model, expected_rows=expected_rows)
            _scale(engine.trainer)
            evidence = _supervision(engine.trainer, tokenizer, chats)
            if _snapshot(model)[1] != before_sha:
                raise RuntimeError("Trainer setup replaced the initial LoRA weights")
            print("Verified complete SFT supervision", evidence, flush=True)
            engine.train()
            metrics = _metrics(engine.trainer.state, engine.trainer.lr_scheduler.state_dict()["last_epoch"],
                               expected_steps=expected_steps)
            del engine
    finally:
        tokenizer.padding_side, model.config.use_cache = side, cache

    after, after_sha, _ = _snapshot(model)
    if before.keys() != after.keys() or before_sha == after_sha:
        raise RuntimeError("Expected updated weights on the same LoRA modules")
    model.peft_config["default"].base_model_name_or_path = MODEL
    model.peft_config["default"].revision = REVISION
    model.save_pretrained(str(adapter), selected_adapters=["default"],
                          safe_serialization=True, save_embedding_layers=False)
    model.eval()
    return dict(**metrics, **evidence, settings=settings, trainable_params=n,
                trainable_tensors=len(before), changed_tensors=sum(before[k] != after[k] for k in before),
                before_sha256=before_sha, after_sha256=after_sha,
                adapter_sha256=_hash(adapter / "adapter_model.safetensors"),
                config_sha256=_hash(adapter / "adapter_config.json"),
                peak_bytes=torch.cuda.max_memory_allocated())
