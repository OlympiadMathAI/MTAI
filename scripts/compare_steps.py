"""Compare two candidate steps locally with a previously verified digit adapter."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.paired_step_checker import Comparison, digit_scorer, step_chats
from scripts.sample_finite_rewards import load_checkpoint

MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"


def check_export(folder):
    """Check consistency against the adjacent local training record before loading."""
    receipt = json.loads((folder.parent / "result.json").read_text(encoding="utf-8"))
    if receipt["mode"] != "fit" or receipt["arm"] != "digit" or receipt["steps"] != 64:
        raise ValueError("Expected a completed Mixed 025 digit export")
    names = {"adapter_model.safetensors", "adapter_config.json"}
    if set(receipt["files"]) != names or {p.name for p in folder.iterdir()} != names:
        raise ValueError("Unexpected adapter export layout")
    for name in names:
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != receipt["files"][name]:
            raise ValueError(f"Training record mismatch for {name}")
    config = json.loads((folder / "adapter_config.json").read_text(encoding="utf-8"))
    if (config["base_model_name_or_path"], config["revision"], config["peft_type"]) != (MODEL, REVISION, "LORA"):
        raise ValueError("Wrong base model or adapter type")


def compare(adapter, problem, first, second, prior=(), threads=4):
    """Report both methods. Neither choice certifies that a proposal is valid."""
    chats = step_chats(problem, first, second, prior)
    check_export(adapter)
    if threads < 1:
        raise ValueError("Expected a positive CPU thread count")
    model, tokenizer = load_checkpoint(adapter, {"model": MODEL, "revision": REVISION}, threads)
    score = digit_scorer(model.get_base_model(), tokenizer)
    result = Comparison(*score(chats))
    choice = {1: "A", -1: "B", 0: "abstain"}
    verdict = {1: "accept", -1: "reject", 0: "abstain"}
    return {
        "independent_rank": choice[result.rank],
        "direct_both_orders": choice[result.direct],
        "position_bias": {0: None, 1: "first twice", -1: "second twice"}[result.position],
        "standalone_at_zero": dict(zip("AB", map(verdict.get, result.verdicts()))),
        "logit_differences": {"A": result.a, "B": result.b, "AB": result.ab, "BA": result.ba},
        "assumption": "Exactly one step is valid. This diagnostic does not verify a proof.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, required=True, help="Trusted Mixed 025 digit export directory")
    parser.add_argument("--problem", required=True)
    parser.add_argument("--prior", action="append", default=[], help="Prior justified step, repeat in order")
    parser.add_argument("--first", required=True, help="Candidate A")
    parser.add_argument("--second", required=True, help="Candidate B")
    parser.add_argument("--threads", type=int, default=4)
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
