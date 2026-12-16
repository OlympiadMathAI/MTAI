"""One Soup GRPO pass for the two-expression selector, starting at Pilot 004."""

from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from mtai.selector_policy import reward
from scripts.planner_soup import (
    GROUP_SIZE, GROUPS_PER_STEP, MODEL, REVISION, _config as _planner_config,
    _hash, _snapshot, _text,
)

STEPS = 96
MAX_TOKENS = 3
LR = 2e-5
BATCH = GROUP_SIZE * GROUPS_PER_STEP
REWARD_NAME = "mtai_selector"


def _config(directory):
    cfg = _planner_config(directory)
    cfg.training.lr = LR
    cfg.training.reward_fn = REWARD_NAME
    return type(cfg).model_validate(cfg.model_dump())


def _configure(trainer, model, tokenizer):
    """Soup's data.max_length has a minimum of 64. Apply the short cap to TRL itself."""
    args = trainer.args
    gen = trainer.generation_config
    kwargs = trainer.generation_kwargs
    # TRL 0.29.1 caches both a GenerationConfig and a second dict used during unwrap.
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
    )
    for key, value in expected.items():
        if getattr(args, key) != value:
            raise RuntimeError(f"Unexpected effective GRPO setting for {key}")
    for key in ("max_completion_length", "num_generations", "loss_type", "beta", "num_iterations"):
        if getattr(trainer, key) != expected[key]:
            raise RuntimeError(f"Inconsistent GRPO setting for {key}")
    for key, value in dict(max_new_tokens=MAX_TOKENS, do_sample=True,
                           eos_token_id=tokenizer.eos_token_id).items():
        if kwargs[key] != value or getattr(gen, key) != value:
            raise RuntimeError(f"Unexpected generation setting for {key}")
    if (trainer.model is not model or trainer.eos_token_id != tokenizer.eos_token_id
            or args.max_steps > 0 or args.report_to or args.generation_kwargs):
        raise RuntimeError("Unexpected trainer override")


def _make_reward(rows, eos_token_id, log, samples):
    def selection_reward(completions, completion_ids, slot, **kwargs):
        scores = []
        for item, tokens, index in zip(completions, completion_ids, slot, strict=True):
            if type(index) is not int or not 0 <= index < len(rows):
                raise ValueError("Unknown prompt slot")
            row = rows[index]
            ids = [int(x) for x in tokens]
            if not 1 <= len(ids) <= MAX_TOKENS or eos_token_id in ids[:-1]:
                raise ValueError("Invalid completion length or tokens after EOS")
            eos = ids[-1] == eos_token_id
            if not eos and len(ids) != MAX_TOKENS:
                raise ValueError("Unexpected short completion without EOS")
            raw = _text(item)
            score = reward(raw, row["label"], eos)
            record = dict(id=row["id"], slot=index, step=1 + len(samples) // BATCH,
                          tokens=ids, raw=raw, eos=eos, reward=score)
            log.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            samples.append(record)
            scores.append(score)
        log.flush()
        print(f"Soup GRPO: {len(samples)} rollouts, batch reward {sum(scores)/len(scores):.3f}",
              flush=True)
        return scores

    return selection_reward


def _summarize(samples):
    if Counter(s["slot"] for s in samples) != Counter(
            {i: GROUP_SIZE for i in range(STEPS * GROUPS_PER_STEP)}):
        raise ValueError("Expected four fresh completions per prompt")
    mixed = 0
    for i in range(0, len(samples), GROUP_SIZE):
        group = samples[i:i + GROUP_SIZE]
        if len({s["slot"] for s in group}) != 1 or any(s["step"] != 1 + i // BATCH for s in group):
            raise ValueError("Broken rollout group or step order")
        mixed += len({s["reward"] for s in group}) > 1
    return dict(samples=len(samples), groups=len(samples) // GROUP_SIZE, mixed_groups=mixed,
                mean_reward=sum(s["reward"] for s in samples) / len(samples),
                eos_count=sum(s["eos"] for s in samples))


def _dataset(rows):
    n = STEPS * GROUPS_PER_STEP
    if (len(rows) != n or len({r["id"] for r in rows}) != n
            or Counter(r["label"] for r in rows) != {"A": n // 2, "B": n // 2}
            or any(not r["messages"] or r["messages"][-1]["role"] != "user" for r in rows)):
        raise ValueError("Expected 384 unique, counterbalanced selector prompts")
    return [{"prompt": r["messages"], "slot": i} for i, r in enumerate(rows)]


def _wrapper(model, tokenizer, dataset, directory, score):
    from soup_cli.trainer.grpo import GRPOTrainerWrapper
    from soup_cli.trainer.rewards import BUILTIN_REWARDS

    class SelectorGRPO(GRPOTrainerWrapper):
        def _setup_transformers(self, cfg, tcfg):
            self.model, self.tokenizer = model, tokenizer

    engine = SelectorGRPO(_config(directory), device="cuda", report_to="none")
    if REWARD_NAME in BUILTIN_REWARDS:
        raise RuntimeError("Selector reward already registered")
    BUILTIN_REWARDS[REWARD_NAME] = score
    try:
        engine.setup({"train": dataset})
    finally:
        del BUILTIN_REWARDS[REWARD_NAME]
    _configure(engine.trainer, model, tokenizer)
    return engine


def train(model, tokenizer, rows, output: Path) -> dict:
    """Continue one pinned FP32 LoRA on a frozen base and export only the adapter."""
    import torch

    dataset = _dataset(rows)
    if (not torch.is_grad_enabled() or torch.cuda.device_count() != 1
            or "T4" not in torch.cuda.get_device_name(0)):
        raise RuntimeError("Use a single visible free T4 with gradients enabled")
    if set(model.peft_config) != {"default"} or model.peft_config["default"].revision != REVISION:
        raise ValueError("Expected the pinned Pilot 004 adapter")
    for layer in model.modules():
        if isinstance(layer, torch.nn.Dropout):
            layer.p = 0.0
    for p in model.parameters():
        if p.requires_grad and p.dtype != torch.float32:
            p.data = p.data.float()
    before, before_sha, n = _snapshot(model)
    output.mkdir(parents=True, exist_ok=True)
    adapter, path = output / "adapter", output / "rollouts.jsonl"
    if adapter.exists() or path.exists():
        raise FileExistsError("Refusing to overwrite rollout evidence or an adapter")
    samples = []
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    with TemporaryDirectory(dir=output, prefix="soup-") as temp, path.open("x", encoding="utf-8") as log:
        score = _make_reward(rows, tokenizer.eos_token_id, log, samples)
        engine = _wrapper(model, tokenizer, dataset, temp, score)
        engine.train()
        steps = int(engine.trainer.state.global_step)
        loss_type = engine.trainer.args.loss_type
        del engine

    after, after_sha, _ = _snapshot(model)
    if steps != STEPS or before.keys() != after.keys():
        raise RuntimeError("Training did not finish the scheduled updates")
    stats = _summarize(samples)
    changed = sum(before[k] != after[k] for k in before)
    if not changed or not stats["mixed_groups"]:
        raise RuntimeError("No evidence of a policy update")
    model.peft_config["default"].base_model_name_or_path = MODEL
    model.peft_config["default"].revision = REVISION
    model.save_pretrained(str(adapter), selected_adapters=["default"],
                          safe_serialization=True, save_embedding_layers=False)
    model.eval()
    return dict(**stats, steps=steps, loss_type=loss_type, lr=LR, beta=0.0,
                trainable_params=n, trainable_tensors=len(before), changed_tensors=changed,
                before_sha256=before_sha, after_sha256=after_sha,
                adapter_sha256=_hash(adapter / "adapter_model.safetensors"),
                config_sha256=_hash(adapter / "adapter_config.json"),
                rollouts_sha256=_hash(path), peak_bytes=torch.cuda.max_memory_allocated())
