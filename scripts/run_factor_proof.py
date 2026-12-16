"""Train a factorization certificate writer and sample training-side proof attempts."""

import argparse
import os
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.factor_proof import messages, solution
from scripts.run_planner_rl import BASE, REV, OUT, PILOT, digest, generate, load, read, record

LIMIT = 160
COUNTS = {"train": 128, "valid": 16, "test": 48, "probe": 24}
FIELDS = {"id", "p", "q", "r", "s", "L", "M", "alternate"}


def check(rows, size):
    if len(rows) != size or len({r["id"] for r in rows}) != size:
        raise ValueError("Unexpected split size or repeated ID")
    for row in rows:
        if set(row) != FIELDS or not isinstance(row["id"], str) or not row["id"]:
            raise ValueError("Expected a problem and an identifier only")
        if type(row["alternate"]) is not bool:
            raise ValueError("Expected a wording flag")
        messages(row)


def train(rows):
    from scripts.factor_soup import train as update

    examples = [dict(prompt=messages(row), answer=solution(row)) for row in rows]
    record("training-ids.json", [row["id"] for row in rows])
    model, tok = load(PILOT, training=True)
    stats = update(model, tok, examples, OUT)
    path = OUT / "adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path / "adapter_model.safetensors"),
                   config_sha256=digest(path / "adapter_config.json"))
    if (stats["changed_tensors"] < 1 or stats["steps"] != 32
            or receipt["adapter_sha256"] != stats["adapter_sha256"]
            or receipt["config_sha256"] != stats["config_sha256"]):
        raise ValueError("Unverified factorization update")
    record("adapter/pilot-checkpoint.json", receipt)
    record("training.json", stats)
    print("Saved candidate", stats, flush=True)


def sample(model, tok, cases):
    import torch
    from transformers import set_seed

    set_seed(73)
    start = monotonic()
    rows = []
    for i, case in enumerate(cases):
        chat = messages(case)
        prompt = tok.apply_chat_template([chat], tokenize=True, add_generation_prompt=True,
                                         return_tensors="pt", return_dict=True)
        prompt = {k: v.to("cuda") for k, v in prompt.items()}
        ids = prompt["input_ids"][0].tolist()
        if len(ids) + LIMIT > model.config.max_position_embeddings:
            raise ValueError("Probe too long")
        with torch.inference_mode():
            batch = model.generate(**prompt, do_sample=True, num_return_sequences=8,
                                   temperature=0.8, top_p=0.95, top_k=0,
                                   max_new_tokens=LIMIT, use_cache=True,
                                   eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id)
        if batch.shape[0] != 8:
            raise ValueError("Incomplete probe group")
        for k, tokens in enumerate(batch[:, len(ids):].tolist()):
            eos = tok.eos_token_id in tokens
            if eos:
                tokens = tokens[:tokens.index(tok.eos_token_id) + 1]
            elif len(tokens) != LIMIT:
                raise ValueError("Unexpected stop")
            rows.append(dict(id=case["id"], sample=k, input_ids=ids, tokens=tokens, eos=eos,
                             raw=tok.decode(tokens, skip_special_tokens=True)))
        print("Generated probe", i + 1, "/", len(cases), flush=True)
    record("probe-results.json", dict(seed=73, temperature=0.8, top_p=0.95, top_k=0,
                                      seconds=monotonic() - start, rows=rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("baseline", "train", "candidate"))
    stage = parser.parse_args().stage
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "0":
        raise RuntimeError("Use only the first free T4")
    for name, expected in read(ROOT / "inputs.json").items():
        if digest(ROOT / name) != expected:
            raise ValueError("Frozen input changed")
    OUT.mkdir(exist_ok=True)
    if stage == "train":
        rows = read(ROOT / "train.json")
        check(rows, COUNTS["train"])
        train(rows)
        return
    model, tok = load(PILOT if stage == "baseline" else OUT / "adapter")
    for split in ("valid", "test"):
        rows = read(ROOT / f"{split}.json")
        check(rows, COUNTS[split])
        result = generate(model, tok, [(r["id"], messages(r)) for r in rows], LIMIT)
        record(f"{stage}-{split}.json", result)
    if stage == "candidate":
        rows = read(ROOT / "probe.json")
        check(rows, COUNTS["probe"])
        sample(model, tok, rows)


if __name__ == "__main__":
    main()
