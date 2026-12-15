"""Compare the original and adapted Qwen on addition under two answer grammars."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import sample_divisor_skills as skills
from scripts import sample_finite_rewards as sampler
from scripts.evaluate_local import save_json

ARMS = ("base-array", "base-single", "pilot-array", "pilot-single")


def constraint(tok, width, kinds):
    """The single condition removes empty and multi-entry arrays, without supplying a value."""
    if not kinds or any(k not in ("array", "single") for k in kinds):
        raise ValueError("Unknown output grammar")
    ordinary = sampler.finite.array_constraint(tok, width, ["iterate"] * len(kinds))
    vocab = tok.get_vocab()
    excluded = {vocab["[]"], vocab[","]}
    close = vocab["]"]

    def allowed(index, prefix):
        choices = ordinary(index, prefix)
        if kinds[index] == "array":
            return choices
        # Reserve the final two positions for the closing bracket and EOS.
        if len(prefix) - width >= sampler.finite.LIMIT - 2 and close in choices:
            return [close]
        return [token for token in choices if token not in excluded]

    return allowed


def run_batch(model, tok, batch, arm, start, path):
    if arm not in ARMS:
        raise ValueError("Unknown comparison condition")
    return skills.run_batch(model, tok, batch, "sum", start, path, label=arm,
                            kind=arm.split("-")[1], constraint=constraint, compact=True)


def record_state(model, name, receipt, output):
    """Check which checkpoint is active before accepting or generating any batches."""
    adapted = name == "pilot"
    count = sum(".lora_" in key for key, _ in model.named_parameters())
    if model.training or bool(count) != adapted or str(model.dtype) != "torch.float32":
        raise RuntimeError("Unexpected training mode, adapter weights or precision")
    if adapted:
        status = model.get_model_status()
        if (status.enabled is not True or status.merged_adapters
                or status.active_adapters != ["default"] or not status.num_adapter_layers):
            raise RuntimeError("Expected a single active, unmerged adapter")
    state = {"model": name, "class": type(model).__name__, "dtype": str(model.dtype),
             "training": model.training, "lora_tensors": count, "adapter_enabled": adapted,
             "revision": receipt["revision"]}
    path = output / f"{name}-state.json"
    if path.exists():
        if json.loads(path.read_bytes()) != state:
            raise ValueError("Checkpoint state differs from the original run")
    elif any(output.glob(f"{name}-*-*.json")):
        raise ValueError("Cannot verify the original checkpoint state")
    else:
        save_json(path, state)
    print("Checkpoint", state, flush=True)


def main():
    args = sampler.parse_args(__doc__)
    skills.validate_cases(json.loads(args.suite.read_bytes()))
    cases, receipt = sampler.prepare(
        args.suite, args.adapter, args.output, args.threads,
        extra_sources=("scripts/sample_divisor_skills.py", "scripts/sample_addition_format.py"),
        study={"arms": list(ARMS), "paired_seeds": True, "compact": True},
    )
    model, tok = sampler.load_base(receipt, args.threads)
    rows = {arm: [] for arm in ARMS}
    for name in ("base", "pilot"):
        # Generate the whole control before the adapter is attached to the base.
        if name == "pilot":
            model = sampler.attach_checkpoint(model, args.adapter)
        record_state(model, name, receipt, args.output)
        for start in range(0, len(cases), sampler.BATCH):
            batch = cases[start:start + sampler.BATCH]
            for arm in (name + "-array", name + "-single"):
                path = args.output / f"{arm}-{start:03d}.json"
                print("Starting", arm, start, flush=True)
                before = monotonic()
                result = run_batch(model, tok, batch, arm, start, path)
                rows[arm].extend(result)
                print(arm, start, skills.summarize(result), f"{monotonic() - before:.1f}s", flush=True)
    totals = {arm: skills.summarize(group) for arm, group in rows.items()}
    save_json(args.output / "summary.json", totals)
    print(totals)


if __name__ == "__main__":
    main()
