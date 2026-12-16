"""One T4-only, on-policy Soup GRPO pass over calculator requests."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory


MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
STEPS = 24
GROUP_SIZE = 4
GROUPS_PER_STEP = 4
MAX_TOKENS = 96
REWARD_NAME = "mtai_quantity_selection"


def _config(path):
    from soup_cli.config.schema import SoupConfig

    return SoupConfig(
        base=MODEL, task="grpo", backend="transformers", output=str(path),
        data=dict(train="train.json", max_length=MAX_TOKENS, val_split=0.0),
        training=dict(
            epochs=1, batch_size=GROUP_SIZE, num_generations=GROUP_SIZE,
            gradient_accumulation_steps=GROUPS_PER_STEP, gradient_checkpointing=False,
            lr=1e-5, grpo_beta=0.0, grpo_fp16=True, quantization="none",
            optimizer="adamw_torch", weight_decay=0.0, max_grad_norm=1.0,
            scheduler="cosine", warmup_ratio=0.0, seed=42, data_seed=42,
            logging_steps=1, save_steps=1000, reward_fn=REWARD_NAME,
            lora=dict(r=16, alpha=32, dropout=0.05,
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]),
        ),
    )


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _snapshot(model):
    """Hash the actual trainable tensors independently of file serialization."""
    import torch

    hashes = {}
    count = 0
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if "lora_" not in name or ".default." not in name or p.dtype != torch.float32:
            raise ValueError(f"Unexpected trainable parameter {name} ({p.dtype})")
        data = p.detach().cpu().contiguous()
        if not torch.isfinite(data).all().item():
            raise ValueError("Nonfinite LoRA parameter")
        hashes[name] = hashlib.sha256(data.numpy().tobytes()).hexdigest()
        count += data.numel()
    if count != 4_358_144:
        raise ValueError(f"Expected Pilot 004 trainable parameter count, got {count}")
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    return hashes, digest, count


def _text(completion):
    if isinstance(completion, str):
        return completion
    if isinstance(completion, list) and len(completion) == 1:
        completion = completion[0]
    if isinstance(completion, dict) and isinstance(completion.get("content"), str):
        return completion["content"]
    raise TypeError("Expected a text completion or a single assistant message")


def _make_reward(rows, eos_token_id, log, samples):
    from mtai.planner_policy import reward

    def quantity_reward(completions, completion_ids, slot, **kwargs):
        # TRL repeats each prompt four times and calls us before shuffling the groups.
        scores = []
        for item, tokens, index in zip(completions, completion_ids, slot, strict=True):
            row = rows[index]
            ids = [int(x) for x in tokens]
            if not 1 <= len(ids) <= MAX_TOKENS or eos_token_id in ids[:-1]:
                raise ValueError("Invalid rollout length or tokens after EOS")
            raw = _text(item)
            eos = ids[-1] == eos_token_id
            result = reward(row["case"], raw, eos=eos, policy=row["policy"])
            score = float(result["reward"])
            if not math.isfinite(score):
                raise ValueError("Nonfinite planner reward")
            record = dict(id=row["id"], slot=index, policy=row["policy"], tokens=ids,
                          raw=raw, eos=eos, reward=score,
                          step=1 + len(samples) // (GROUP_SIZE * GROUPS_PER_STEP))
            log.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            samples.append(record)
            scores.append(score)
        log.flush()
        print(f"Soup GRPO: {len(samples)} rollouts, batch reward {sum(scores)/len(scores):.3f}",
              flush=True)
        return scores

    return quantity_reward


def _summarize(samples):
    slots = Counter(s["slot"] for s in samples)
    if slots != Counter({i: GROUP_SIZE for i in range(STEPS * GROUPS_PER_STEP)}):
        raise ValueError("Every training prompt must have exactly four fresh completions")
    mixed = 0
    for i in range(0, len(samples), GROUP_SIZE):
        group = samples[i:i + GROUP_SIZE]
        if len({s["slot"] for s in group}) != 1:
            raise ValueError("TRL did not preserve contiguous GRPO groups")
        mixed += int(len({s["reward"] for s in group}) > 1)
    return dict(samples=len(samples), groups=len(slots), mixed_groups=mixed,
                mean_reward=sum(s["reward"] for s in samples) / len(samples),
                eos_count=sum(s["eos"] for s in samples))


def _wrapper(model, tokenizer, rows, directory, score):
    from soup_cli.trainer.grpo import GRPOTrainerWrapper
    from soup_cli.trainer.rewards import BUILTIN_REWARDS

    class PilotGRPO(GRPOTrainerWrapper):
        def _setup_transformers(self, cfg, tcfg):
            # Soup normally initializes a new LoRA. Continue the supplied Pilot 004 actor.
            self.model, self.tokenizer = model, tokenizer

    engine = PilotGRPO(_config(directory), device="cuda", report_to="none")
    # Keep all reward keys out of the training dataset. Only slot is forwarded to the scorer.
    dataset = [{"prompt": row["messages"], "slot": i} for i, row in enumerate(rows)]
    if REWARD_NAME in BUILTIN_REWARDS:
        raise RuntimeError("Planner reward already registered")
    BUILTIN_REWARDS[REWARD_NAME] = score
    try:
        engine.setup({"train": dataset})
    finally:
        del BUILTIN_REWARDS[REWARD_NAME]
    args = engine.trainer.args
    if (engine.trainer.model is not model or args.world_size != 1
            or args.generation_batch_size != GROUP_SIZE * GROUPS_PER_STEP
            or args.num_generations != GROUP_SIZE or args.max_completion_length != MAX_TOKENS
            or not args.fp16 or args.bf16 or args.beta != 0.0 or args.learning_rate != 1e-5):
        raise RuntimeError("Unexpected effective GRPO training configuration")
    args.save_strategy = "no"
    args.save_only_model = True
    return engine


def train(model, tokenizer, rows, output: Path) -> dict:
    """Update a trainable copy of Pilot 004 and export the resulting adapter separately."""
    import torch

    if (not torch.is_grad_enabled() or torch.cuda.device_count() != 1
            or "T4" not in torch.cuda.get_device_name(0)):
        raise RuntimeError("Use a single visible free T4 with gradients enabled")
    if len(rows) != STEPS * GROUPS_PER_STEP:
        raise ValueError("Expected exactly 96 training prompts")
    if set(model.peft_config) != {"default"} or model.peft_config["default"].revision != REVISION:
        raise ValueError("Expected a single adapter for the pinned Qwen revision")
    for layer in model.modules():
        if isinstance(layer, torch.nn.Dropout):
            layer.p = 0.0
    for p in model.parameters():
        if p.requires_grad and p.dtype != torch.float32:
            p.data = p.data.float()
    before, before_sha, n = _snapshot(model)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    adapter = output / "adapter"
    log_path = output / "rollouts.jsonl"
    if adapter.exists() or log_path.exists():
        raise FileExistsError("Refusing to overwrite an earlier candidate or rollout log")
    samples = []
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    with TemporaryDirectory(dir=output, prefix="soup-") as temp, log_path.open("x", encoding="utf-8") as log:
        score = _make_reward(rows, tokenizer.eos_token_id, log, samples)
        engine = _wrapper(model, tokenizer, rows, temp, score)
        engine.train()
        steps = int(engine.trainer.state.global_step)
        loss_type = engine.trainer.args.loss_type
        del engine

    after, after_sha, _ = _snapshot(model)
    if steps != STEPS or before.keys() != after.keys():
        raise RuntimeError("Training did not finish the scheduled LoRA updates")
    changed = sum(before[k] != after[k] for k in before)
    stats = _summarize(samples)
    if not changed or not stats["mixed_groups"]:
        raise RuntimeError("No evidence of a policy update")
    model.peft_config["default"].base_model_name_or_path = MODEL
    model.peft_config["default"].revision = REVISION
    model.save_pretrained(str(adapter), selected_adapters=["default"],
                          safe_serialization=True, save_embedding_layers=False)
    model.eval()
    return dict(**stats, steps=steps, loss_type=loss_type, lr=1e-5, beta=0.0,
                trainable_params=n, trainable_tensors=len(before), changed_tensors=changed,
                before_sha256=before_sha, after_sha256=after_sha,
                adapter_sha256=_hash(adapter / "adapter_model.safetensors"),
                config_sha256=_hash(adapter / "adapter_config.json"),
                rollouts_sha256=_hash(log_path), peak_bytes=torch.cuda.max_memory_allocated())
