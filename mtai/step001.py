"""Condition-sensitive next-step preferences. No model loading or training here."""
from collections import Counter
import json
from pathlib import Path
import re

from mtai.proof_data import TOPICS, conflicts, encode, fingerprints, messages, normalized, require, sha

FIELDS = frozenset("id topic technique template condition_a condition_b prefix step_a step_b reason_a reason_b".split())
LIMIT = 1024
BRANCHES = ("chosen", "rejected")


def _unique_keys(items):
    row = dict(items)
    require(len(items) == len(row), "Duplicate JSON field")
    return row


def _text(value):
    return (isinstance(value, str) and value.strip() == value and value
            and value.isprintable() and "<|" not in value and "|>" not in value)


def problems(group):
    return tuple(group["template"].replace("{condition}", group[k])
                 for k in ("condition_a", "condition_b"))


def validate(groups):
    """Check structure and uniqueness. Mathematical validity requires separate review."""
    seen, terms = set(), [set(), set()]
    require(groups, "Empty file")
    for g in groups:
        require(isinstance(g, dict) and g.keys() == FIELDS, "Unexpected fields")
        require(all(_text(v) for v in g.values()), "Empty, multiline or special text")
        require(all(re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", g[k])
                    for k in ("id", "technique")), "Invalid identifier")
        require(g["id"] not in seen and g["topic"] in TOPICS, "Duplicate ID or unknown topic")
        seen.add(g["id"])
        require(g["template"].count("{condition}") == 1 and all(
            "{condition}" not in g[k] for k in FIELDS - {"template"}), "Expected one condition slot")
        require(normalized(g["step_a"]) != normalized(g["step_b"]), "Identical deductions")
        for question in problems(g):
            for bank, digest in zip(terms, fingerprints(question)):
                require(digest not in bank, "Repeated question or lexical collision")
                bank.add(digest)


def load_examples(path):
    groups = [json.loads(line, object_pairs_hook=_unique_keys)
              for line in Path(path).read_bytes().splitlines()]
    validate(groups)
    return groups


def screen(groups, history):
    """Keep both sides together. The near match to one's own twin is intentional."""
    validate(groups)
    require(history and all(fingerprints(v)[0] == k for k, v in history.items()),
            "Invalid historical inventory")
    prompts = {g["id"] + side: q for g in groups for side, q in zip(("/a", "/b"), problems(g))}
    owners = {fingerprints(q)[0]: k.split("/")[0] for k, q in prompts.items()}
    blocked = {}
    for key, matches in conflicts(prompts, history).items():
        group = key.split("/")[0]
        for kind, digest in matches:
            if digest in history or owners.get(digest) != group:
                blocked.setdefault(group, set()).add(kind)
    return {k: sorted(v) for k, v in blocked.items()}


def _features(tokenizer, pair):
    """Require exact same-turn token boundaries, including TRL's temporary EOS."""
    eos = tokenizer.eos_token_id
    require(eos is not None and tokenizer.pad_token_id is not None, "Missing special token")
    tokens = lambda text: tokenizer.encode(text, add_special_tokens=False)
    prompt = tokens(pair["prompt"])
    require(prompt, "Missing prefix")
    out = {"prompt_ids": prompt}
    for side in BRANCHES:
        target = tokens(pair[side])
        require(target and set(target).isdisjoint(tokenizer.all_special_ids), "Control token in step")
        whole = tokens(pair["prompt"] + pair[side] + tokenizer.eos_token)
        require(whole == prompt + target + [eos], "Unstable token boundary")
        require(len(whole) <= LIMIT, "Would truncate a preference")
        out[side + "_ids"] = target
    require(out["chosen_ids"] != out["rejected_ids"], "Token-equivalent steps")
    return out


def compile_pairs(groups, tokenizer):
    """Render the original proof task and an open assistant turn, then flip both labels."""
    validate(groups)
    result = []
    for group in groups:
        a, b = group["step_a"], group["step_b"]
        for question, good, bad in zip(problems(group), (a, b), (b, a), strict=True):
            chat = messages(question)
            turn = tokenizer.apply_chat_template(chat, add_generation_prompt=True, tokenize=False)
            require(tokenizer.encode(turn, add_special_tokens=False) ==
                    tokenizer.apply_chat_template(chat, add_generation_prompt=True, tokenize=True,
                                                  return_dict=False), "Changed generation prompt")
            pair = dict(prompt=turn + group["prefix"] + "\n\n", chosen=good, rejected=bad)
            _features(tokenizer, pair)
            result.append(pair)
    require(Counter(p["chosen"] for p in result) == Counter(p["rejected"] for p in result),
            "Continuation-only cue")
    return result


def strip_terminator(expected, actual, eos):
    """Accept only the exact raw-string tokenization used by TRL 0.29.1."""
    require(actual["prompt_ids"] == expected["prompt_ids"], "Trainer changed the prefix")
    for side in BRANCHES:
        name = side + "_ids"
        require(actual[name] == expected[name] + [eos], "Changed or truncated step")
    return expected


def audit_collation(rows, batch, pad_id):
    """Compare all chosen rows, then all rejected rows, including attention and padding."""
    ids, att, mask = (batch[k].tolist() for k in ("input_ids", "attention_mask", "completion_mask"))
    require(len(ids) == len(att) == len(mask) == 2 * len(rows), "Missing branch")
    for j, side in enumerate(BRANCHES):
        for i, row in enumerate(rows):
            n = j * len(rows) + i
            head, tail = row["prompt_ids"], row[side + "_ids"]
            length = len(head) + len(tail)
            extra = len(ids[n]) - length
            require(extra >= 0 and ids[n] == head + tail + [pad_id] * extra
                    and att[n] == [1] * length + [0] * extra
                    and mask[n] == [0] * len(head) + [1] * len(tail) + [0] * extra,
                    "Preference collator drift")


def prepare_steps(trainer, tokenizer, pairs):
    """Run immediately after Soup setup and before any reference-logit computation."""
    from datasets import Dataset

    require(pairs and trainer.args.max_length == LIMIT and not trainer.args.precompute_ref_log_probs
            and not trainer.state.global_step and trainer.optimizer is None, "Unexpected DPO state")
    features = [strip_terminator(_features(tokenizer, pair), actual, tokenizer.eos_token_id)
                for pair, actual in zip(pairs, trainer.train_dataset, strict=True)]
    # Rebuild from the checked IDs only. Never teach a proof to terminate after this step.
    checked = Dataset.from_list(features)
    for start in range(0, len(features), 2):
        rows = features[start:start + 2]
        batch = trainer.data_collator([checked[start + i] for i in range(len(rows))])
        audit_collation(rows, batch, tokenizer.pad_token_id)
    trainer.train_dataset = checked
    lengths = [len(r[side + "_ids"]) for r in features for side in BRANCHES]
    return dict(pairs=len(pairs), branches=len(lengths), removed_eos=len(lengths),
                target_tokens=sum(lengths), max_step=max(lengths),
                max_length=max(len(row["prompt_ids"]) + len(row[side + "_ids"])
                               for row in features for side in BRANCHES),
                feature_sha256=sha(encode(features)))
