"""One Soup GRPO pass starting at a verified supervised identity checkpoint."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from mtai.factor_identity import grade, messages
from scripts.planner_soup import (
    GROUP_SIZE, GROUPS_PER_STEP, MODEL, REVISION, STEPS, _config as _planner_config,
    _hash, _snapshot, _summarize, _text,
)

START_TENSORS = "cfcd7b22f1caa21eda24595e6f87f39533874e55eef2084d452756a2340161a4"
MAX_TOKENS = 24
FORMAT_TENSORS = "2ac9098b1e50b5b54c0785e97391f8a6c14e1a6fc97589f3835025125db83562"
LR = 1e-5
BATCH = GROUP_SIZE * GROUPS_PER_STEP
INITIAL_SCALE = 1024.0
REWARD_NAME = "mtai_identity"


def _config(directory):
    cfg = _planner_config(directory)
    cfg.training.lr = LR
    cfg.training.reward_fn = REWARD_NAME
    return type(cfg).model_validate(cfg.model_dump())


def _configure(trainer, model, tokenizer):
    # Soup's length field requires at least 64. TRL 0.29.1 stores the actual
    # limit in both a GenerationConfig and the kwargs passed during unwrap.
    args, gen, kwargs = trainer.args, trainer.generation_config, trainer.generation_kwargs
    args.max_completion_length = trainer.max_completion_length = MAX_TOKENS
    gen.max_new_tokens = kwargs["max_new_tokens"] = MAX_TOKENS
    args.save_strategy = "no"
    args.save_only_model = True
    expected = dict(
        world_size=1, num_train_epochs=1, per_device_train_batch_size=GROUP_SIZE,
        gradient_accumulation_steps=GROUPS_PER_STEP, steps_per_generation=GROUPS_PER_STEP,
        num_generations=GROUP_SIZE, generation_batch_size=BATCH, num_iterations=1,
        max_completion_length=MAX_TOKENS, loss_type="dapo", learning_rate=LR, beta=0.0,
        seed=42, data_seed=42, lr_scheduler_type="cosine", warmup_steps=0, use_vllm=False,
        fp16=True, bf16=False, weight_decay=0.0, remove_unused_columns=False,
        mask_truncated_completions=False,
    )
    for key, value in expected.items():
        if getattr(args, key) != value:
            raise RuntimeError(f"Unexpected GRPO setting for {key}")
    for key in ("max_completion_length", "num_generations", "loss_type", "beta", "num_iterations"):
        if getattr(trainer, key) != expected[key]:
            raise RuntimeError(f"Inconsistent GRPO setting for {key}")
    generation = dict(max_new_tokens=MAX_TOKENS, do_sample=True, eos_token_id=tokenizer.eos_token_id,
                      temperature=1.0, top_p=1.0, top_k=0, min_p=None, repetition_penalty=1.0)
    for key, value in generation.items():
        if kwargs[key] != value or getattr(gen, key) != value:
            raise RuntimeError(f"Unexpected generation setting for {key}")
    if (trainer.model is not model or trainer.eos_token_id != tokenizer.eos_token_id
            or args.max_steps > 0 or args.report_to or args.generation_kwargs):
        raise RuntimeError("Unexpected trainer override")
    scaler = trainer.accelerator.scaler
    if scaler is None or not scaler.is_enabled():
        raise RuntimeError("Expected FP16 gradient scaling")
    scaler.load_state_dict({**scaler.state_dict(), "scale": INITIAL_SCALE})
    if scaler.get_scale() != INITIAL_SCALE:
        raise RuntimeError("Could not set the initial loss scale")


def _dataset(rows):
    n = STEPS * GROUPS_PER_STEP
    if len(rows) != n or len({r["id"] for r in rows}) != n:
        raise ValueError("Expected 96 distinct identity prompts")
    dataset = []
    for index, row in enumerate(rows):
        case = row["case"]
        prompt = messages(case)
        if row["id"] != case["id"] or row["messages"] != prompt:
            raise ValueError("Prompt or ID does not match the source equation")
        # Only the opaque slot is needed to associate generated attempts with cases.
        dataset.append({"prompt": prompt, "slot": index})
    return dataset


def _make_reward(rows, tokenizer, log, samples):
    def identity_reward(prompts, completions, completion_ids, slot, trainer_state, **kwargs):
        # One complete generation batch precedes the four accumulated microbatches.
        step = trainer_state.global_step + 1
        if (len(slot) != BATCH or len(samples) != (step - 1) * BATCH or step > STEPS
                or any(type(i) is not int or not 0 <= i < len(rows) for i in slot)
                or len(set(slot)) != GROUPS_PER_STEP
                or set(slot).intersection(s["slot"] for s in samples)
                or any(len(set(slot[i:i+GROUP_SIZE])) != 1 for i in range(0, BATCH, GROUP_SIZE))):
            raise ValueError("Unexpected generation step, repeated prompt or broken group")
        batch = []
        for prompt, item, ids, index in zip(prompts, completions, completion_ids, slot, strict=True):
            row = rows[index]
            if prompt != row["messages"]:
                raise ValueError("Rollout prompt does not match its slot")
            if (not 1 <= len(ids) <= MAX_TOKENS or any(type(t) is not int or t < 0 for t in ids)
                    or tokenizer.eos_token_id in ids[:-1]):
                raise ValueError("Invalid token sequence")
            eos = ids[-1] == tokenizer.eos_token_id
            if not eos and len(ids) != MAX_TOKENS:
                raise ValueError("Unexpected short completion without EOS")
            raw = _text(item)
            if raw != tokenizer.decode(ids, skip_special_tokens=True):
                raise ValueError("Completion text disagrees with its token IDs")
            score = float(grade(row["case"], raw, eos)["valid"])
            batch.append(dict(id=row["id"], slot=index, step=step, tokens=list(ids),
                              raw=raw, eos=eos, reward=score))
        for sample in batch:
            log.write(json.dumps(sample, ensure_ascii=False, allow_nan=False) + "\n")
        log.flush()
        samples.extend(batch)
        scores = [r["reward"] for r in batch]
        print(f"Soup GRPO step {step}/{STEPS}: {int(sum(scores))}/{BATCH} exact identities", flush=True)
        return scores

    return identity_reward


def _wrapper(model, tokenizer, dataset, directory, score):
    from soup_cli.trainer.grpo import GRPOTrainerWrapper
    from soup_cli.trainer.rewards import BUILTIN_REWARDS

    class IdentityGRPO(GRPOTrainerWrapper):
        def _setup_transformers(self, cfg, tcfg):
            self.model, self.tokenizer = model, tokenizer

    engine = IdentityGRPO(_config(directory), device="cuda", report_to="none")
    if REWARD_NAME in BUILTIN_REWARDS:
        raise RuntimeError("Identity reward already registered")
    BUILTIN_REWARDS[REWARD_NAME] = score
    try:
        engine.setup({"train": dataset})
    finally:
        del BUILTIN_REWARDS[REWARD_NAME]
    _configure(engine.trainer, model, tokenizer)
    return engine


def train(model, tokenizer, rows, output: Path, *, parent="identity-004") -> dict:
    """Update the approved LoRA copy on one free T4 and retain the adapter and sampled attempts."""
    import torch

    dataset = _dataset(rows)
    if (not torch.is_grad_enabled() or torch.cuda.device_count() != 1
            or "T4" not in torch.cuda.get_device_name(0)):
        raise RuntimeError("Use a single visible free T4 with gradients enabled")
    if (set(model.peft_config) != {"default"} or model.peft_config["default"].revision != REVISION
            or model.get_input_embeddings().weight.dtype != torch.float16):
        raise ValueError("Expected the pinned Qwen FP16 base and one adapter")
    for layer in model.modules():
        if isinstance(layer, torch.nn.Dropout):
            layer.p = 0.0
    before, before_sha, n = _snapshot(model)
    expected = {"identity-004": START_TENSORS, "identity-format-006": FORMAT_TENSORS}
    if parent not in expected or before_sha != expected[parent]:
        raise ValueError("Unexpected supervised identity weights")
    output.mkdir(parents=True, exist_ok=True)
    adapter, path = output / "adapter", output / "rollouts.jsonl"
    if adapter.exists() or path.exists():
        raise FileExistsError("Refusing to overwrite rollout evidence or an adapter")
    samples = []
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    with TemporaryDirectory(dir=output, prefix="soup-") as temp, path.open("x", encoding="utf-8") as log:
        score = _make_reward(rows, tokenizer, log, samples)
        engine = _wrapper(model, tokenizer, dataset, temp, score)
        if _snapshot(model)[1] != before_sha:
            raise RuntimeError("Trainer setup changed the starting weights")
        engine.train()
        steps = int(engine.trainer.state.global_step)
        # AMP can advance the trainer counter while skipping an optimizer update.
        optimizer_steps = engine.trainer.lr_scheduler.state_dict()["last_epoch"]
        loss_type = engine.trainer.args.loss_type
        del engine

    after, after_sha, _ = _snapshot(model)
    if steps != STEPS or optimizer_steps != STEPS or before.keys() != after.keys():
        raise RuntimeError("Training did not finish the scheduled LoRA updates")
    stats = _summarize(samples)
    changed = sum(before[k] != after[k] for k in before)
    if not changed or not stats["mixed_groups"]:
        raise RuntimeError("No evidence of a policy update")
    model.peft_config["default"].base_model_name_or_path = MODEL
    model.peft_config["default"].revision = REVISION
    model.save_pretrained(str(adapter), selected_adapters=["default"],
                          safe_serialization=True, save_embedding_layers=False)
    model.eval()
    return dict(**stats, steps=steps, optimizer_steps=optimizer_steps, initial_loss_scale=INITIAL_SCALE,
                loss_type=loss_type, lr=LR, beta=0.0, trainable_params=n, trainable_tensors=len(before),
                changed_tensors=changed, before_sha256=before_sha, after_sha256=after_sha,
                adapter_sha256=_hash(adapter / "adapter_model.safetensors"),
                config_sha256=_hash(adapter / "adapter_config.json"),
                rollouts_sha256=_hash(path), peak_bytes=torch.cuda.max_memory_allocated())
