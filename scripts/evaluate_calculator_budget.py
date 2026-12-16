"""Repeat the calculator answer pass with 768 tokens and compare the original 192-token prefixes."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import evaluate_calculator as original
from scripts.evaluate_local import digest, save_json
from scripts.sample_finite_rewards import load_checkpoint

SHORT = original.ANSWER_TOKENS
LONG = 768
ARMS = ("direct", "assisted")


def read(path):
    return json.loads(path.read_bytes())


def rebuild(row, tok, limit):
    tokens = row["tokens"]
    if not isinstance(tokens, list) or any(type(t) is not int or not 0 <= t < len(tok) for t in tokens):
        raise ValueError("Invalid completion tokens")
    replay = original.record(tok, row["id"], row["messages"], row["input_ids"], tokens, limit)
    if replay != row or type(row["eos"]) is not bool:
        raise ValueError("Stored tokens, text or stop condition differ")
    return replay


def compare_prefix(original, extended, tok):
    """Compare token IDs, including early EOS. Never substitute the old answer for a changed prefix."""
    for field in ("id", "messages", "input_ids"):
        if original[field] != extended[field]:
            raise ValueError("Changed prompt or identifier")
    old = rebuild(original, tok, SHORT)
    new = rebuild(extended, tok, LONG)
    short = make_record(tok, new, new["tokens"][:SHORT], SHORT)
    a, b = old["tokens"], short["tokens"]
    first = next((i for i, (x, y) in enumerate(zip(a, b), 1) if x != y), None)
    if first is None and len(a) != len(b):
        first = min(len(a), len(b)) + 1
    return dict(id=new["id"], match=first is None, first_difference=first, short=short)


def make_record(tok, row, tokens, limit):
    return original.record(tok, row["id"], row["messages"], row["input_ids"], tokens, limit)


def prepare(previous, audit, adapter, output):
    """Require the original model, software, prompts and six saved answer batches."""
    src = previous / "run"
    prior = read(src / "manifest.json")
    evidence = read(audit)
    receipt = read(adapter / "pilot-checkpoint.json")
    if (digest(src / "manifest.json") != evidence["manifest_sha256"]
            or digest(previous / "cases.json") != prior["suite"]
            or digest(previous / "controls.json") != prior["controls"]
            or prior["answer_tokens"] != SHORT or prior["batch"] != original.BATCH
            or prior["generation"] != "CPU FP32 greedy" or prior["checkpoint"] != receipt
            or digest(adapter / "adapter_model.safetensors") != receipt["adapter_sha256"]
            or digest(adapter / "adapter_config.json") != receipt["config_sha256"]):
        raise ValueError("Original run inputs or checkpoint changed")
    sources = {p: digest(ROOT / p) for p in original.SOURCES}
    packages = {p: version(p) for p in ("torch", "transformers", "peft")}
    if sources != prior["source"] or packages != prior["packages"]:
        raise ValueError("Original solver code or package versions changed")
    problems, controls = original.read_problems(previous / "cases.json", previous / "controls.json")
    requests, batches, hashes = {}, {}, {}
    for arm in ("request", *ARMS):
        suite = problems + controls if arm == "request" else problems
        for start in range(0, len(suite), original.BATCH):
            name = f"{arm}-{start:03d}.json"
            hashes[name] = digest(src / name)
            if hashes[name] != evidence["batches_sha256"][name]:
                raise ValueError("Changed source batch " + name)
            items = suite[start:start + original.BATCH]
            chats = original.prompts(arm, items, requests)
            rows = read(src / name)
            for row, (key, _), chat in zip(rows, items, chats, strict=True):
                if row["id"] != key or row["messages"] != chat:
                    raise ValueError("Original prompt mismatch")
                if arm == "request":
                    requests[key] = row["raw"]
            if arm != "request":
                batches[name] = rows
    manifest = {**prior, "answer_tokens": LONG, "short_tokens": SHORT, "training": False,
                "runner_sha256": digest(Path(__file__)), "prior_batches": hashes,
                "prior_manifest_sha256": digest(src / "manifest.json"), "prior_audit_sha256": digest(audit)}
    output.mkdir(parents=True, exist_ok=True)
    path = output / "manifest.json"
    if not any(output.iterdir()):
        save_json(path, manifest)
    elif not path.is_file() or read(path) != manifest:
        raise ValueError("Output directory does not match this study")
    return manifest, batches


def generate(path, model, tok, rows):
    import torch
    from transformers import StoppingCriteria

    chats = [r["messages"] for r in rows]
    inputs = tok.apply_chat_template(chats, tokenize=True, add_generation_prompt=True,
                                     padding=True, return_tensors="pt", return_dict=True)
    width = inputs["input_ids"].shape[1]
    if width + LONG > model.config.max_position_embeddings:
        raise ValueError("Prompt and answer exceed context")
    for i, row in enumerate(rows):
        ids = inputs["input_ids"][i][inputs["attention_mask"][i].bool()].tolist()
        if ids != row["input_ids"]:
            raise ValueError("Tokenized input differs from baseline")
    began = monotonic()

    class Progress(StoppingCriteria):
        def __call__(self, input_ids, scores, **kwargs):
            n = input_ids.shape[1] - width
            if n == 1 or n % 32 == 0:
                ids = input_ids[:, width:]
                state = dict(batch=path.name, tokens=n, seconds=round(monotonic() - began, 2),
                             stopped=int((ids == tok.eos_token_id).any(dim=1).sum()))
                if n == SHORT:
                    state["matches"] = sum(ids[i, :len(row["tokens"])].tolist() == row["tokens"]
                                           for i, row in enumerate(rows))
                save_json(path.parent / "progress.json", state)
                print(state, flush=True)
            return input_ids.new_zeros((len(rows),), dtype=torch.bool)

    # The model sees only the original chat inputs, never a saved completion.
    with torch.inference_mode():
        generated = model.generate(**inputs, max_new_tokens=LONG, do_sample=False,
                                   eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id,
                                   stopping_criteria=[Progress()])
    output = []
    for row, ids in zip(rows, generated[:, width:].tolist(), strict=True):
        if tok.eos_token_id in ids:
            end = ids.index(tok.eos_token_id) + 1
            if any(t != tok.pad_token_id for t in ids[end:]):
                raise ValueError("Unexpected token after EOS")
            ids = ids[:end]
        output.append(make_record(tok, row, ids, LONG))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "audit", "adapter", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    manifest, batches = prepare(args.previous, args.audit, args.adapter, args.output)
    model, tok = load_checkpoint(args.adapter, manifest["checkpoint"], manifest["threads"])
    results = {}
    for name in sorted(batches, key=lambda key: (int(key[-8:-5]), key)):
        path = args.output / name
        baseline = batches[name]
        print("Processing", name, flush=True)
        fresh = not path.exists()
        full = generate(path, model, tok, baseline) if fresh else read(path)
        checks = [compare_prefix(a, b, tok) for a, b in zip(baseline, full, strict=True)]
        if fresh:
            save_json(path, full)
        prefix_path = args.output / ("prefix-" + name)
        if prefix_path.exists() and read(prefix_path) != checks:
            raise ValueError("Saved prefix checks differ from replay")
        save_json(prefix_path, checks)
        results[name] = dict(matches=sum(c["match"] for c in checks), count=len(full),
                             stopped=sum(r["eos"] for r in full), sha256=digest(path),
                             prefix_sha256=digest(prefix_path))
        print(name, results[name], flush=True)
    save_json(args.output / "summary.json", results)
    save_json(args.output / "progress.json", {"complete": True, "batches": len(results)})


if __name__ == "__main__":
    main()
