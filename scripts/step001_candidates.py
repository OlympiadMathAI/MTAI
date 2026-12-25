"""Stage fresh questions for later error collection. No model calls or training rows."""
from collections import Counter
import json
from pathlib import Path

from mtai.proof_data import TOPICS, encode, fingerprints, require, sha
from mtai.step001 import load_examples, problems, screen, validate

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "outputs/step-001"
HISTORY = "031133fac21d2f82eb97b6f375281fa0648ea01ebd09293eecae4301e6982a93"


def historical_index():
    manifest = (WORK / "exclusion-manifest.json").read_bytes()
    require(sha(manifest) == HISTORY, "Unrecognized exclusions")
    index = json.loads(manifest)
    data = (WORK / "history.json").read_bytes()
    require(sha(data) == index["history_sha256"], "Changed history")
    past = json.loads(data)
    require({k: fingerprints(t)[1] for k, t in past.items()} == index["fingerprints"],
            "Historical fingerprints inconsistent")
    return past


def package(groups, demos, history):
    """Both twins stay in one private collection. Only statements and opaque IDs leave it."""
    validate(demos + groups)
    require(groups, "No proposals")
    require(not {g["technique"] for g in demos} & {g["technique"] for g in groups},
            "Teaching technique reused")
    excluded = dict(history)
    for group in demos:
        for question in problems(group):
            excluded[fingerprints(question)[0]] = question
    blocked = screen(groups, excluded)
    require(not blocked, "Group quarantine required: " + str(blocked))
    prompts, links = [], {}
    for g in sorted(groups, key=lambda x: x["id"]):
        for side, question in zip("ab", problems(g), strict=True):
            uid = sha("step-001/collection/" + question)
            prompts.append(dict(id=uid, problem=question))
            links[uid] = dict(group=g["id"], side=side, source=sha(encode(g)))
    require(len(links) == len(prompts) == 2 * len(groups), "Missing counterpart")
    raw = b"".join(encode(row) for row in sorted(prompts, key=lambda r: r["id"]))
    count = Counter(g["topic"] for g in groups)
    inventory = dict(groups=len(groups), statements=len(prompts), techniques=len({g["technique"] for g in groups}),
                     groups_by_topic={k: count[k] for k in TOPICS}, questions_sha256=sha(raw),
                     links_sha256=sha(encode(links)), teaching_sha256=sha(encode(demos)))
    return raw, encode(links), inventory


def stage():
    demos = load_examples(ROOT / "examples/step001.jsonl")
    groups = [group for path in sorted((WORK / "ideas").glob("*.jsonl")) for group in load_examples(path)]
    questions, links, inventory = package(groups, demos, historical_index())
    inventory.update(exclusions_sha256=HISTORY, stage="authored proposals only",
                     sources={name: sha((ROOT / name).read_bytes()) for name in (
                         "scripts/step001_candidates.py", "mtai/step001.py", "mtai/proof_data.py")})
    dest = WORK / "proposals"
    dest.mkdir(exist_ok=True)
    files = {"questions.jsonl": questions, "links.json": links, "manifest.json": encode(inventory)}
    for name, content in files.items():
        path = dest / name
        require(not path.is_symlink() and (not path.exists() or path.read_bytes() == content),
                "Refusing to overwrite a different proposal set")
    for name, content in files.items():
        path = dest / name
        if not path.exists():
            with path.open("xb") as out:
                out.write(content)
        require(path.read_bytes() == content, "Write mismatch")
    print("Candidate questions only", inventory["groups_by_topic"], inventory["statements"],
          "manifest", sha(files["manifest.json"]))


if __name__ == "__main__":
    stage()
