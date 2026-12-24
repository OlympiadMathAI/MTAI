"""Admission gates for Proof 001. No model inference or test scoring here."""
from collections import Counter, defaultdict
import hashlib
import json
import re
import unicodedata


TOPICS = ("algebra", "combinatorics", "geometry", "number_theory")
SYSTEM = ("Give a complete mathematical proof. Justify each inference, handle all cases, "
          "and state the conclusion. For geometry use synthetic reasoning.")
BASE = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode()


def read_rows(path):
    rows = {}
    for line in path.read_bytes().splitlines():
        row = json.loads(line)
        key = row["id"]
        require(isinstance(key, str) and key and key not in rows, "Missing or duplicate ID")
        rows[key] = (row, sha(line))
    require(rows, "No rows")
    return rows


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def lower_math(text):
    value = unicodedata.normalize("NFKC", text).casefold()
    return re.sub(r"\\(?:left|right)\b", "", value).replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")


def fingerprints(text):
    lex = "".join(c for c in lower_math(text) if c.isalnum())
    require(lex, "Empty question")
    return sha(normalized(text)), sha(lex)


def shingles(text):
    seq = re.findall(r"\\[a-z]+|[a-z]+|\d+|[^\w\s]", lower_math(text))
    variant = ["#" if t.isdecimal() else "@" if len(t) == 1 and t.isalpha() else t for t in seq]
    for tokens in (seq, variant):
        yield {tuple(tokens[i:i + 5]) for i in range(max(1, len(tokens) - 4))}


def conflicts(proposals, history):
    """Index only proposals. Screen internal pairs symmetrically and against all prior text.

    Preserve the Olympiad register's lexical convention and five-token thresholds.
    Masked comparisons additionally catch many changes of numerals and variables.
    Returned hits are quarantined. Absence of hits does not rule out paraphrases.
    """
    hits = defaultdict(set)
    index = [defaultdict(list) for _ in range(2)]
    sizes = [{}, {}]
    hashes = [defaultdict(list) for _ in range(2)]
    for uid, text in proposals.items():
        for k, h in enumerate(fingerprints(text)):
            hashes[k][h].append(uid)
        for k, grams in enumerate(shingles(text)):
            sizes[k][uid] = len(grams)
            for gram in grams:
                index[k][gram].append(uid)
    for corpus, internal in ((history, False), (proposals, True)):
        for other, text in corpus.items():
            pair = fingerprints(text)
            for k, h in enumerate(pair):
                for uid in hashes[k].get(h, ()):
                    if not internal or uid != other:
                        hits[uid].add((("normalized", "lexical")[k], pair[0]))
            for k, grams in enumerate(shingles(text)):
                counts = Counter()
                for gram in grams:
                    counts.update(index[k].get(gram, ()))
                for uid, n in counts.items():
                    if internal and uid == other:
                        continue
                    a, b = sizes[k][uid], len(grams)
                    if 4 * n >= a + b - n or (n >= 8 and 20 * n >= 13 * min(a, b)):
                        hits[uid].add((("near", "masked-near")[k], pair[0]))
    return {uid: sorted(reason) for uid, reason in hits.items()}


def candidate(row, topic):
    require(set(row) == {"id", "topic", "level", "problem", "steps"}, "Unexpected data fields")
    require(row["topic"] == topic and topic in TOPICS, "Bad topic")
    require(type(row["level"]) is int and 2 <= row["level"] <= 5, "Bad level")
    require(isinstance(row["steps"], list) and len(row["steps"]) >= 2, "No proof steps")
    for value in [row["problem"], *row["steps"]]:
        require(isinstance(value, str) and value.strip() and "<|" not in value
                and "\ufffd" not in value and "\0" not in value, "Invalid proof text")
    require(re.search(r"\b(prove|show|establish|demonstrate|proof)\b", row["problem"], re.I),
            f"Proof instruction absent on {row['id']}")


def review(row, digest, vote):
    require(vote["id"] == row["id"] and vote["sha256"] == digest, "Stale review")
    require(type(vote["prompt_ok"]) is bool and vote["reason"].strip(), "Missing prompt judgment")
    steps = vote["steps"]
    require(isinstance(steps, list) and len(steps) == len(row["steps"]), "Incomplete review")
    for step in steps:
        require(type(step["ok"]) is bool and step["note"].strip(), "Missing step judgment")
    passed = vote["prompt_ok"] and all(s["ok"] for s in steps)
    require(vote["decision"] == ("accept" if passed else "reject"), "Contradictory review")
    return passed


def reviewed(rows, votes_a, votes_b, topic):
    require(rows.keys() == votes_a.keys() == votes_b.keys(), "Review coverage mismatch")
    result = {}
    for uid, (row, digest) in rows.items():
        candidate(row, topic)
        require(votes_a[uid][1] != votes_b[uid][1], "Duplicate review record")
        decisions = [review(row, digest, votes[uid][0]) for votes in (votes_a, votes_b)]
        result[uid] = decisions
    return result


def messages(problem, steps=None):
    chat = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": problem}]
    if steps is not None:
        chat.append({"role": "assistant", "content": "\n\n".join(steps)})
    return chat
