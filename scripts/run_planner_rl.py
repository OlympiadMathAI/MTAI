"""Run a fixed planner comparison, a single Soup GRPO update run, and a held-out evaluation.

Each stage is a fresh process in a private Kaggle notebook. The test input contains
only IDs and problems. Test answer keys are kept on the local grading machine.
"""
from pathlib import Path
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.calculator_tool import handle_request, with_calculation
from mtai.planner_policy import POLICIES, messages, extract, reward, choose
from mtai.providers import qwen_messages

OUT = ROOT / "result"
PILOT = ROOT / "checkpoint"
BASE = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REV = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
SHA = "2a027677fc30609fe4b8432c9b6b9f5987b9ffa0a579791a38ef0a293156e432"
CONFIG = "b3cfed67ecedb12776f36ae2a8f68a129b573413762bcc8e05f02c3cd8269035"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def record(name, obj):
    print(name, "saved", flush=True)
    with (OUT / name).open("x", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)


def training_rows(rows, policy):
    """Use one version per training story, weighted toward the extra-last condition."""
    counts = Counter()
    used = set()
    subset = []
    for row in rows:
        if row["variant"] != "plain":
            continue
        group = row["group"]
        wanted = ("after", "plain", "before", "after")[counts[group] % 4]
        counts[group] += 1
        candidates = [r for r in rows if r["pair"] == row["pair"] and r["variant"] == wanted]
        if len(candidates) != 1 or row["pair"] in used or not row["id"].startswith("train-"):
            raise ValueError("Malformed training set")
        used.add(row["pair"])
        case = candidates[0]
        subset.append(dict(id=case["id"], policy=policy, case=case,
                           messages=messages(case["problem"], policy)))
    if len(subset) != 96 or len(counts) != 6 or set(counts.values()) != {16}:
        raise ValueError("Unbalanced training set")
    return subset


def load(adapter, *, training=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from peft import PeftModel

    if torch.cuda.device_count() != 1 or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("Expected one visible T4")
    set_seed(42)
    receipt = read(adapter / "pilot-checkpoint.json")
    expected = (SHA, CONFIG) if adapter == PILOT else (receipt["adapter_sha256"], receipt["config_sha256"])
    if (receipt["model"] != BASE or receipt["revision"] != REV or
            (digest(adapter/"adapter_model.safetensors"),digest(adapter/"adapter_config.json")) != expected):
        raise ValueError("Unexpected adapter or revision")
    tok = AutoTokenizer.from_pretrained(BASE, revision=REV, trust_remote_code=False)
    tok.padding_side = "left"
    base = AutoModelForCausalLM.from_pretrained(BASE, revision=REV, dtype=torch.float16,
                                               device_map={"": 0}, trust_remote_code=False)
    model = PeftModel.from_pretrained(base, str(adapter), is_trainable=training)
    if training:
        for name, param in model.named_parameters():
            if param.requires_grad:
                if "lora_" not in name:
                    raise ValueError("Unexpected trainable tensor")
                param.data = param.data.float()
        model.train()
    else:
        model.eval()
    return model, tok


def generate(model, tok, items, limit):
    import torch

    rows = []
    start = monotonic()
    for off in range(0, len(items), 8):
        group = items[off:off+8]
        chats = [m for _, m in group]
        inputs = tok.apply_chat_template(chats, tokenize=True, add_generation_prompt=True,
                                         padding=True, return_tensors="pt", return_dict=True)
        inputs = {k:v.to("cuda") for k,v in inputs.items()}
        width = inputs["input_ids"].shape[1]
        if width + limit > model.config.max_position_embeddings:
            raise ValueError("Prompt too long")
        with torch.inference_mode():
            outputs = model.generate(**inputs, do_sample=False, max_new_tokens=limit, use_cache=True,
                                     eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id)
        for i, ((uid, _), tokens) in enumerate(zip(group, outputs[:,width:].tolist(), strict=True)):
            eos = tok.eos_token_id in tokens
            if eos:
                tokens = tokens[:tokens.index(tok.eos_token_id)+1]
            elif len(tokens) != limit:
                raise ValueError("Unexpected stop")
            ids = inputs["input_ids"][i][inputs["attention_mask"][i].bool()].tolist()
            rows.append(dict(id=uid, raw=tok.decode(tokens, skip_special_tokens=True), eos=eos,
                             input_ids=ids, tokens=tokens))
        print("Generated",len(rows),"/",len(items),round(monotonic()-start,1),"seconds",flush=True)
    return dict(rows=rows, seconds=monotonic()-start)


def requests(model, tok, cases, policy):
    items = [(r["id"], messages(r["problem"],policy)) for r in cases]
    return dict(policy=policy, **generate(model,tok,items,96))


def validate():
    model, tok = load(PILOT)
    # Exclude a shared warm-up from both prompt timings.
    generate(model, tok, [("warm", messages("Find 10 plus 12.", "original"))], 8)
    cases = read(ROOT/"valid.json")
    scores = {}
    for policy in POLICIES:
        outputs = requests(model,tok,cases,policy)
        for row, case in zip(outputs["rows"], cases, strict=True):
            row["score"] = reward(case,row["raw"],eos=row["eos"],policy=policy)
        scores[policy] = sum(r["score"]["selection_correct"] for r in outputs["rows"])
        record("valid-"+policy+".json",outputs)
    result = dict(validation=scores,policy=choose(scores))
    print("Pre-training choice", result, flush=True)
    record("choice.json",result)


def train():
    from scripts.planner_soup import train as update
    policy = read(OUT/"choice.json")["policy"]
    examples = training_rows(read(ROOT/"train.json"),policy)
    record("training-ids.json",[r["id"] for r in examples])
    model, tok = load(PILOT,training=True)
    stats = update(model, tok, examples, OUT)
    path = OUT/"adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path/"adapter_model.safetensors"),
                   config_sha256=digest(path/"adapter_config.json"))
    if stats["changed_tensors"] < 1 or stats["mixed_groups"] < 1 or receipt["adapter_sha256"] == SHA:
        raise ValueError("No verified reinforcement update")
    record("adapter/pilot-checkpoint.json",receipt)
    record("training.json",stats)
    print("Saved candidate",stats,flush=True)


def test_items():
    tests = read(ROOT/"test-questions.json")
    if len(tests)!=72 or len({t["id"] for t in tests})!=72 or any(set(t)!={"id","problem"} for t in tests):
        raise ValueError("Test should contain 72 unique prompts without answers")
    return tests


def evaluate(stage):
    adapter = PILOT if stage == "baseline" else OUT/"adapter"
    model, tok = load(adapter)
    tests = test_items()
    chosen = read(OUT/"choice.json")["policy"]
    generate(model, tok, [("warm", messages("Find 10 plus 12.", "original"))], 8)
    for policy in (POLICIES if stage == "baseline" else [chosen]):
        result = requests(model,tok,tests,policy)
        record(stage+"-"+policy+".json",result)


def write_answers():
    model, tok = load(PILOT)
    chosen = read(OUT/"choice.json")["policy"]
    tests = test_items()
    subset = read(ROOT/"writer-ids.json")
    if len(set(subset))!=24 or not set(subset) <= {t["id"] for t in tests}:
        raise ValueError("Bad writer sample")
    for stage,policy in dict.fromkeys([("baseline","original"), ("baseline",chosen), ("candidate",chosen)]):
        data = read(OUT/(stage+"-"+policy+".json"))
        items = []
        for r,c in zip(data["rows"],tests,strict=True):
            if r["id"] != c["id"]:
                raise ValueError("Unmatched calculator response")
            if r["id"] in subset:
                call = extract(r["raw"],policy) if r["eos"] else ""
                problem = with_calculation(c["problem"],handle_request(call))
                items.append((r["id"],qwen_messages(problem)))
        record("written-"+stage+"-"+policy+".json",generate(model,tok,items,768))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["validate","train","baseline","candidate","write"])
    args = p.parse_args()
    OUT.mkdir(exist_ok=True)
    for key,val in read(ROOT/"inputs.json").items():
        if digest(ROOT/key)!=val:
            raise ValueError("Changed frozen input " + key)
    if os.environ.get("CUDA_VISIBLE_DEVICES")!="0":
        raise ValueError("Only device zero may be used")
    if args.stage in ("baseline","candidate"):
        evaluate(args.stage)
    else:
        {"validate":validate,"train":train,"write":write_answers}[args.stage]()


if __name__ == "__main__":
    main()
