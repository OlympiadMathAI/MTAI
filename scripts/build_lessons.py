"""Build the English MTAI topic pages and offline practice book with the standard library."""
import argparse
import base64
import hashlib
import html
from importlib import import_module
import json
from pathlib import Path
import re
import unicodedata
import zlib

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "lessons" / "library"
BOOK = ROOT / "lessons" / "MTAI-practice.html"
TEMPLATE = ROOT / "scripts" / "lesson_library" / "reader.html"
REPO = "https://github.com/OlympiadMathAI/MTAI"
DOWNLOAD = REPO + "/blob/MTAI/lessons/MTAI-practice.html"
SUBJECTS = (
    ("A", "Algebra", "algebra"),
    ("N", "Number theory", "number_theory"),
    ("C", "Combinatorics", "combinatorics"),
    ("G", "Geometry", "geometry"),
)
LEVELS = ("Foundations", "Developing", "Intermediate", "Challenge")
MARKER = '<script type="application/json" id="course">'


def key(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def check_text(text, code):
    if not isinstance(text, str) or not text.strip() or text != text.strip():
        raise ValueError(f"{code} needs nonempty text without outer whitespace: {text!r}")
    if any(ord(c) < 32 for c in text) or any(s in text for s in ("$", "\ufffd", "://", "\\", "  ")):
        raise ValueError(f"{code} needs clean, single-line text: {text!r}")


def sample_index(version, slot):
    """Zero-based version and question position. Multiplication by 73 permutes 0..499."""
    return (5 * version + slot) * 73 % 500


def course():
    if not __debug__:
        raise RuntimeError("Case checks require Python without -O.")
    seen = {}
    titles = set()
    topics = []
    for prefix, subject, module in SUBJECTS:
        package = f"{__package__}." if __package__ else ""
        units = list(import_module(package + "lesson_library." + module).units())
        if len(units) != 25:
            raise ValueError(f"{subject} has {len(units)} topics, expected 25")
        previous = 0
        for num, (title, level, prereq, idea, pitfall, make) in enumerate(units, 1):
            code = f"{prefix}{num:02d}"
            if type(level) is not int or not max(previous, 1) <= level <= 4:
                raise ValueError(f"{code} invalid level {level}")
            previous = level
            for part in (title, prereq, idea, pitfall):
                check_text(part, code)
            if key(title) in titles:
                raise ValueError(f"{code} duplicate title")
            titles.add(key(title))
            rows = []
            for version in range(100):
                for slot in range(5):
                    i = sample_index(version, slot)
                    location = f"{code}.{version + 1:03d}/{slot} (case {i})"
                    try:
                        problem, hint, solution = make(i)
                    except Exception as error:
                        raise ValueError(f"Cannot construct {location}") from error
                    for part in (problem, hint, solution):
                        check_text(part, location)
                    if key(problem) in seen:
                        raise ValueError(f"Duplicate prompts in {location} and {seen[key(problem)]}: {problem}")
                    seen[key(problem)] = location
                    if key(hint) == key(solution):
                        raise ValueError(f"Hint repeats the solution for {location}")
                    rows.append([problem, hint, solution])
            topics.append(dict(code=code, subject=subject, level=level, title=title,
                               prereq=prereq, idea=idea, pitfall=pitfall, rows=rows))
    return topics


def md(value):
    """Preserve literal Unicode notation in Markdown and HTML."""
    return re.sub(r"([\x60*_\[\]|~])", r"\\\1", html.escape(value, quote=False))


def disclosure(label, body):
    return f"<details>\n<summary>{label}</summary>\n\n{body}\n\n</details>"


def entry(topic, previous, following):
    t = {k: md(v) if isinstance(v, str) else v for k, v in topic.items() if k != "rows"}
    code = t["code"]
    parts = [
        "[All topics](README.md) · [How to study](../README.md) · [Teacher guide](../practice-guide.md)",
        f"# {code} · {t['title']}",
        f"**{t['subject']}** · {LEVELS[t['level'] - 1]} · Version 001 of 100",
        f"**Before you start**\n\n{t['prereq']}",
        "## Try it first",
    ]
    for pos, (question, hint, solution) in enumerate(topic["rows"][:5]):
        if pos == 1:
            parts += [f"**Common mistake**\n\n{t['pitfall']}", "## Practice",
                      "Give a reason for each step. If you get stuck, open the hint first."]
        if pos > 0:
            parts.append(f"### Exercise {pos}")
        parts.append(md(question))
        parts.append(disclosure("Show a hint", md(hint)))
        if pos == 0:
            parts.append(disclosure("See the idea and worked solution",
                                    f"**Key idea**\n\n{t['idea']}\n\n{md(solution)}"))
        else:
            parts.append(disclosure("Read the solution", md(solution)))
    parts += ["## Try another version",
              f"Open the [offline practice book]({DOWNLOAD}) and choose **{code}**, version **002**. "
              "For a challenge, try a mixed sheet without looking up the topic first.",
              " · ".join([*([f"[← {previous}]({previous}.md)"] if previous else []),
                           "[Topic index](README.md)",
                           *([f"[{following} →]({following}.md)"] if following else [])])]
    return "\n\n".join(parts) + "\n"


def index(topics):
    parts = [
        "[Introductory lessons](../README.md) · [Classroom guide](../practice-guide.md) · [Proof workshops](../workshops.md) · [Hard problems](../hard/README.md)",
        "# Olympiad practice library",
        "Choose a topic below to study a worked example and solve four exercises here on GitHub. "
        "Open the hints only when you need them. The four difficulty labels are suggestions for study.",
        "**[Get the offline practice book](" + DOWNLOAD + ")** · "
        "Use **Download raw file** on GitHub, then open the saved HTML file in a recent browser. "
        "Choose a topic and a version from 001 to 100. The book works without a connection.",
        "The 100 topics have 100 generated versions apiece. Together they contain **10,000 worked examples** "
        "and **40,000 practice questions**. The 5,000 mixed sheets rearrange those same exercises. "
        "The method repeats within a topic so you can practice it with new values.",
        " · ".join(f"[{s}](#{s.lower().replace(' ', '-')})" for _, s, _ in SUBJECTS),
    ]
    for _, subject, _ in SUBJECTS:
        parts.append("## " + subject)
        lines = ["| Topic | Level | What to know first |", "| --- | --- | --- |"]
        for t in topics:
            if t["subject"] != subject:
                continue
            code = t["code"]
            lines.append(f"| [{code} · {md(t['title'])}]({code}.md) | "
                         f"{LEVELS[t['level'] - 1]} | {md(t['prereq'])} |")
        parts.append("\n".join(lines))
    parts += ["[Report a mistake or ask a question](" + REPO + "/issues/new?template=dars.yml). "
              "Include the topic code, version and exercise number. Leave out personal details.",
              "[How the book is built and checked](../../scripts/lesson_library/README.md)"]
    return "\n\n".join(parts) + "\n"


def serialize(rows):
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def packed(topic):
    rows = serialize(topic["rows"])
    metadata = {k: v for k, v in topic.items() if k != "rows"}
    return dict(metadata, digest=hashlib.sha256(rows).hexdigest(),
                pack=base64.b64encode(zlib.compress(rows, 9)).decode("ascii"))


def build_book(topics):
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("@@DATA@@") != 1:
        raise ValueError("Practice book template needs one data placeholder")
    data = json.dumps([packed(t) for t in topics], ensure_ascii=False, indent=1)
    return template.replace("@@DATA@@", data.replace("<", "\\u003c"))


def check_book(book, topics):
    before, sep, rest = book.partition(MARKER)
    data, end, after = rest.partition("</script>")
    template = TEMPLATE.read_text(encoding="utf-8")
    if not sep or not end or before + sep + "@@DATA@@" + end + after != template:
        raise ValueError("Practice reader differs from the template")
    # Different zlib builds can encode identical content differently.
    for meta, expected in zip(json.loads(data), topics, strict=True):
        binary = base64.b64decode(meta.pop("pack"), validate=True)
        decoder = zlib.decompressobj()
        raw = decoder.decompress(binary) + decoder.flush()
        if not decoder.eof or decoder.unused_data or hashlib.sha256(raw).hexdigest() != meta.pop("digest"):
            raise ValueError(f"Corrupt practice data in {expected['code']}")
        if raw != serialize(expected["rows"]) or meta != {k: v for k, v in expected.items() if k != "rows"}:
            raise ValueError(f"Outdated practice data in {expected['code']}")


def publish(check=False):
    topics = course()
    files = {LIBRARY / "README.md": index(topics)}
    for i, topic in enumerate(topics):
        prev = topics[i - 1]["code"] if i % 25 else None
        following = topics[i + 1]["code"] if i % 25 < 24 else None
        files[LIBRARY / (topic["code"] + ".md")] = entry(topic, prev, following)
    if not check:
        LIBRARY.mkdir(parents=True, exist_ok=True)
        book = build_book(topics)
        check_book(book, topics)
        BOOK.write_text(book, encoding="utf-8", newline="\n")
        for path, content in files.items():
            path.write_text(content, encoding="utf-8", newline="\n")
    check_book(BOOK.read_text(encoding="utf-8"), topics)
    for path, content in files.items():
        if path.read_text(encoding="utf-8") != content:
            raise ValueError(f"Regenerate {path.name} with scripts/build_lessons.py")
    extras = set(LIBRARY.glob("*.md")) - set(files)
    if extras:
        raise ValueError(f"Review unexpected topic files: {sorted(extras)}")
    print(f"Checked {len(topics)} topics, 10,000 worked examples, 40,000 exercises, "
          f"{len(files)} Markdown files and the offline book ({BOOK.stat().st_size:,} bytes).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the published edition without writing")
    publish(parser.parse_args().check)
