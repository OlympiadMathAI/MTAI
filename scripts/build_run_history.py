"""Build the project's public score history from explicitly matched comparisons."""

import argparse
import csv
from dataclasses import dataclass, fields
from pathlib import Path
import re
from xml.sax.saxutils import escape

if __package__:
    from .evaluation_progress_data import load_series
else:
    from evaluation_progress_data import load_series


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 1200
INK, MUTED, GRID = "#132e48", "#49617a", "#dbe4ec"
BLUE, GAIN, LOSS, FLAT, REVIEW = "#215ccd", "#007760", "#b43b25", "#51657a", "#85530b"
PAPER, SNOW = "#ffffff", "#f2f6fa"


@dataclass(frozen=True)
class Entry:
    id: str
    name: str
    kind: str
    change: str
    measure: str
    reference: str
    candidate: str
    before: int | None
    after: int | None
    total: int
    detail: str
    source: str
    practice: str = ""

    @property
    def delta(self):
        if self.before is None or self.after is None:
            return None
        return 100 * (self.after - self.before) / self.total

    @property
    def color(self):
        if self.kind == "Provisional":
            return REVIEW
        if not self.delta:
            return FLAT
        return GAIN if self.delta > 0 else LOSS

    def score(self, value):
        return "—" if value is None else f"{value}/{self.total}"

    def difference(self):
        if self.delta is None:
            return "Pending" if self.after is None else "No base"
        return f"{self.delta:+.2f}" if self.delta else "0.00"


# Display metadata only. Use the same score registry as the complete-solution chart.
EARLY = {
    "report-001-run001": ("R1", "Run 001", "Train", "First proof fine-tune on NuminaMath", "405 examples",
                          "Of 500 selected examples, 405 reached the optimizer. The model solved three of six numerical questions and neither proof."),
    "report-002-run001": ("R1b", "Run 001", "Test", "Retest on a larger mixed set", "",
                          "The same adapter gave 89/140 correct final answers and 1/20 valid proofs."),
    "report-002-run002": ("R2", "Run 002", "Train", "Scale up training from base Qwen", "10,125 examples",
                          "A separate run of 1,266 updates gave 64/140 correct final answers and 5/20 valid proofs."),
    "report-003-locked": ("P3", "Pilot 003", "Train", "Compare two learning rates", "144 per run",
                          "Both runs took 18 updates. The selected checkpoint scored 16/24 on development problems and 27/32 on the locked test."),
    "report-004-locked": ("P4", "Pilot 004", "Train", "Select an earlier checkpoint", "315 examples",
                          "The run took 40 updates. Step 14 was selected before scoring a different locked test."),
    "report-005-overall": ("B5", "Report 005", "Test", "Retest Pilot 004 on broader MATH tasks", "",
                           "The checkpoint stayed fixed. The next row is a subset of these 173 questions."),
    "report-005-level5": ("L5", "Report 005", "Subset", "Inspect the hardest difficulty label", "",
                          "The overall gain hid a loss of three complete solutions on level 5."),
    "olympiad-proof-dev-001": ("OP", "Proof dev 001", "Test", "Require complete Olympiad proofs", "",
                               "Both models missed all twelve development proofs. The reserved test stayed separate."),
}


def initial_runs(root):
    runs = []
    for source in load_series(root):
        label = source["candidate_label"].removeprefix("Unchanged ")
        metadata = EARLY.get(source["id"])
        if metadata is None:
            raise ValueError(f"Add history labels for {source['id']}")
        key, name, kind, change, practice, detail = metadata
        measure = "Complete proofs" if key == "OP" else "Complete solutions"
        runs.append(Entry(key, name, kind, change, measure, "Qwen", label, source["base_correct"],
                          source["candidate_correct"], source["total"], detail,
                          Path(source["report"]).name, practice))
    return runs


def read_entries(path, *, diagnostics=False):
    columns = [f.name for f in fields(Entry)]
    if diagnostics:
        columns.remove("practice")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name} has unexpected columns")
        entries = []
        for i, row in enumerate(reader, 1):
            code = f"D{i:02}" if diagnostics else f"{i:03}"
            if None in row or row["id"] != code or any(v is None for v in row.values()):
                raise ValueError(f"{path.name} expected a complete row for {code}")
            for key in ("before", "after", "total"):
                row[key] = int(row[key]) if row[key] else None
            entries.append(Entry(**row))
    return entries


def validate(entry, directory):
    def check(condition, message):
        if not condition:
            raise ValueError(f"{entry.id} {message}")

    check(entry.kind in ("Train", "Test", "Subset", "Unscored", "Provisional"), "unknown status")
    check(re.fullmatch(r"[a-z0-9-]+\.md", entry.source)
          and (directory / entry.source).is_file(), "missing public report")
    for key, limit in (("name", 23), ("change", 43), ("measure", 24), ("detail", 200),
                       ("reference", 19), ("candidate", 19), ("practice", 22)):
        value = getattr(entry, key)
        check((value or key in ("reference", "candidate", "practice")) and len(value) <= limit
              and value == value.strip() and not re.search(r"[|<>\r\n\[\]\x60]", value), f"bad {key}")
    check(type(entry.total) is int and entry.total > 0, "invalid sample size")
    for label, value in [(entry.reference, entry.before), (entry.candidate, entry.after)]:
        check(bool(label) == (value is not None), "missing score or label")
        check(value is None or type(value) is int and 0 <= value <= entry.total, "invalid score")
    check((entry.after is None) == (entry.kind == "Unscored"), "inconsistent status")
    check(entry.before is not None or entry.kind in ("Test", "Unscored"), "missing reference")
    check(entry.after is not None or entry.before is None, "partial unscored comparison")


def checker_scores(directory, key):
    """Read the public held-out table, excluding training and subject breakdowns."""
    report = (directory / f"mixed-{key}.md").read_text(encoding="utf-8")
    if key == "025":
        table = report.split("### Held-out verdicts by subject")[0]
        names = ("Qwen", "Digit", "Fixed", "Binary")
    else:
        table = report.split("## Held-out results")[-1].split("### Held-out verdicts by subject")[0]
        names = ("Original Qwen", "Mixed 025 digit", "Seed 42", "Seed 137", "Seed 2027")
    scores = {}
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if key == "025":
            if cells[0] != "Held out":
                continue
            cells = cells[1:]
        if len(cells) != 8 or cells[0] not in names:
            continue
        if cells[0] in scores:
            raise ValueError(f"Duplicate checker in Mixed {key}")
        scores[cells[0]] = tuple(cells[i] for i in (1, 4, 7))
    if tuple(scores) != names:
        raise ValueError(f"Missing checker results in Mixed {key}")
    return scores


def history(root=ROOT):
    directory = root / "docs/evaluations"
    groups = [
        ("Runs, pilots and proof tests", initial_runs(root)),
        ("Diagnostic experiments", read_entries(directory / "history-diagnostics.csv", diagnostics=True)),
        ("Numbered studies", read_entries(directory / "history-studies.csv")),
    ]
    ids = set()
    for title, rows in groups:
        if not rows:
            raise ValueError(f"Empty section {title}")
        for row in rows:
            validate(row, directory)
            if row.id in ids:
                raise ValueError(f"Duplicate history ID {row.id}")
            ids.add(row.id)
    # A newly published numbered study should never silently disappear from the charts.
    for report in directory.glob("mixed-*.md"):
        match = re.fullmatch(r"mixed-(\d{3})(?:-(\d{3}))?\.md", report.name)
        if match:
            first = int(match[1])
            for number in range(first, int(match[2] or first) + 1):
                if f"{number:03}" not in ids:
                    raise ValueError(f"Register {report.name} study {number:03} in history-studies.csv")
    for key, label in (("025", "Digit"), ("026", "Mixed 025 digit")):
        e = next(row for row in groups[-1][1] if row.id == key)
        scores = checker_scores(directory, key)
        for verdicts, pairs, families in scores.values():
            for score, n in ((verdicts, 2 * e.total), (pairs, e.total), (families, e.total // 2)):
                a, b = map(int, score.split("/"))
                if b != n or not 0 <= a <= n:
                    raise ValueError(f"Invalid held-out score in Mixed {key}")
        if (scores[label][1] != e.score(e.after if key == "025" else e.before)
                or key == "025" and scores["Qwen"][1] != e.score(e.before)):
            raise ValueError(f"History disagrees with Mixed {key}")
    return groups


def matched_lines(groups):
    """Only join explicitly identified measurements made on the same prompts."""
    data = {e.id: e for _, rows in groups for e in rows}
    one, two = data["R1b"], data["R2"]
    if (one.source, one.measure, one.total, one.reference, one.before) != (
            two.source, two.measure, two.total, two.reference, two.before):
        raise ValueError("Report 002 must use one baseline and test")
    local = [data[key] for key in ("022", "023", "024")]
    for a, b in zip(local, local[1:]):
        if (a.measure, a.total, a.candidate, a.after) != (b.measure, b.total, b.reference, b.before):
            raise ValueError("Local step comparisons do not join")
    planner, vote = data["001"], data["026"]
    # Additional controls in the published Planner RL 001 and Mixed 026 tables.
    return [
        ("Report 002", "Complete solutions", one.total,
         [("Qwen", one.before), ("Run 001", one.after), ("Run 002", two.after)]),
        ("Planner RL 001", "Correct calculator requests", planner.total,
         [("Original", 59), ("Planned", planner.before), ("After RL", planner.after)]),
        ("Mixed 022–024", "Local step verdicts", local[0].total,
         [("Qwen", local[0].before)] + [(e.id, e.after) for e in local]),
        ("Mixed 026", "Complete pairs on the new test", vote.total,
         [("Qwen", 0), ("025 digit", vote.before), ("026 vote", vote.after)]),
    ]


class Graphic:
    """Small, script-free SVG with a fixed light canvas for both GitHub themes."""

    def __init__(self, title, description, height):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
            f'width="{WIDTH}" height="{height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<g font-family="Arial, Helvetica, sans-serif" style="font-variant-numeric:tabular-nums">',
        ]
        self.rect(0, 0, WIDTH, height, PAPER)
        self.rect(0, 0, WIDTH, 7, BLUE)
        self.text(40, 46, "MTAI    /    EXPERIMENTS", 17, BLUE, 700)
        self.text(40, 95, title, 38, INK, 700)

    def text(self, x, y, value, size=17, color=INK, weight=400, anchor="start"):
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def rect(self, x, y, width, height, color, radius=0):
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" '
            f'rx="{radius}" fill="{color}"/>'
        )

    def line(self, x1, y1, x2, y2, color=GRID, weight=1):
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{weight}"/>'
        )

    def point(self, x, y, color, r=6):
        self.parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="white" stroke-width="2"/>'
        )

    def finish(self):
        return "\n".join(self.parts + ["</g>", "</svg>", ""])


def draw_panel(svg, x, y, title, measure, total, points):
    svg.rect(x, y, 550, 240, SNOW, 14)
    svg.text(x + 24, y + 34, title, 22, INK, 700)
    svg.text(x + 24, y + 59, measure, 17, MUTED)
    left, right = x + 100, x + 488
    for p in (0, 50, 100):
        yy = y + 194 - p
        svg.line(left - 20, yy, right + 24, yy, "#cfdae5")
        svg.text(x + 67, yy + 5, f"{p}%", 14, MUTED, 400, "end")
    coords = [(left + i * (right - left) / (len(points) - 1), y + 194 - 100 * n / total)
              for i, (_, n) in enumerate(points)]
    path = " ".join(f"{xx:.1f},{yy:.1f}" for xx, yy in coords)
    svg.parts.append(f'<polyline points="{path}" fill="none" stroke="{BLUE}" '
                     'stroke-width="4" stroke-linejoin="round"/>')
    for (xx, yy), (label, count) in zip(coords, points):
        svg.point(xx, yy, BLUE, 7)
        svg.text(xx, yy - 13, f"{count}/{total}", 18, INK, 700, "middle")
        svg.text(xx, y + 224, label, 16, MUTED, 400, "middle")


def draw_changes(svg, y, title, rows, scale):
    svg.text(40, y, title, 18, INK, 700)
    zero = y + 103
    for mark, offset in ((scale, -65), (0, 0), (-scale, 65)):
        svg.text(83, zero + offset + 5, f"{mark:+}" if mark else "0", 15, MUTED, 400, "end")
        svg.line(97, zero + offset, 1162, zero + offset, "#9cb1c6" if not mark else GRID)
    for index, entry in enumerate(rows):
        x = 98 + (index + .5) * 1064 / len(rows)
        svg.text(x, zero + 104, entry.id, 15, INK, 700, "middle")
        if entry.delta is None:
            svg.rect(x - 11, zero - 8, 22, 16, PAPER)
            svg.text(x, zero + 5, "—", 17, MUTED, 700, "middle")
            continue
        tip = zero - 65 * entry.delta / scale
        svg.line(x, zero, x, tip, entry.color, 5)
        svg.point(x, tip, entry.color)
        label = f"{entry.delta:+.1f}" if entry.delta else "0"
        if entry.kind == "Provisional":
            label += "*"
        svg.text(x, tip + (22 if entry.delta < 0 else -12), label, 14, entry.color, 700, "middle")


def render_history(groups):
    first, diagnostics, studies = (rows for _, rows in groups)
    series = [("Runs and pilots, followed by diagnostic tests (D01 onward)", first + diagnostics),
              ("Numbered studies · training and evaluation", studies)]
    # Balance the strips so the latest study never occupies a row by itself.
    strips = []
    for title, rows in series:
        count = (len(rows) + 26) // 27
        width = (len(rows) + count - 1) // count
        strips.extend((title, rows[i:i+width]) for i in range(0, len(rows), width))
    peak = max(abs(e.delta or 0) for _, rows in groups for e in rows)
    scale = 50 if peak <= 50 else 100
    height = 853 + 258 * len(strips)
    svg = Graphic("How the scores changed",
                  "Four line graphs compare checkpoints or methods on the same questions. "
                  "Below them, each study has its own change in percentage points. "
                  "See the linked run register for exact comparisons.", height)
    svg.text(40, 130, "Each line uses one test. The labels show how many items each model or method got right.", 19, MUTED)
    for i, panel in enumerate(matched_lines(groups)):
        draw_panel(svg, 40 + 570 * (i % 2), 158 + 258 * (i // 2), *panel)
    svg.text(40, 720, "Change by study", 30, INK, 700)
    svg.text(40, 752, "Percentage points relative to each study’s own reference. Question sets and grading rules vary.", 18, MUTED)
    for i, (title, rows) in enumerate(strips):
        draw_changes(svg, 801 + 258 * i, title, rows, scale)
    svg.line(40, height - 65, 1160, height - 65)
    for x, label, color in [(41, "Gain", GAIN), (142, "Loss", LOSS), (242, "Tie", FLAT)]:
        svg.point(x + 5, height - 35, color, 7)
        svg.text(x + 22, height - 29, label, 17, color, 700)
    svg.text(340, height - 29, "* Provisional", 17, REVIEW, 700)
    svg.text(501, height - 29, "— No comparison", 17, MUTED)
    svg.text(1160, height - 29, "IDs match the run register", 17, MUTED, 400, "end")
    return svg.finish()


def draw_entry(svg, y, e, odd, scale):
    if odd:
        svg.rect(24, y, 1152, 72, SNOW, 6)
    svg.text(40, y + 41, e.id, 16, BLUE, 700)
    svg.text(104, y + 29, e.name, 18, INK, 700)
    sub = e.kind + (f" · {e.practice}" if e.practice else "")
    svg.text(104, y + 53, sub, 15, REVIEW if e.kind == "Provisional" else MUTED)
    svg.text(353, y + 29, e.change, 17, INK)
    svg.text(353, y + 53, e.measure, 15, MUTED)
    for x, name, count in [(804, e.reference, e.before), (975, e.candidate, e.after)]:
        svg.text(x, y + 29, e.score(count), 19, INK, 700, "middle")
        svg.text(x, y + 53, name or ("" if e.after is None else "No reference"),
                 14, MUTED, 400, "middle")
    if e.delta is None:
        svg.text(1110, y + 41, f"{e.total} planned" if e.after is None else "—", 16, MUTED, 400, "middle")
    else:
        svg.text(1110, y + 29, e.difference(), 19, e.color, 700, "middle")
        svg.line(1060, y + 47, 1160, y + 47)
        svg.line(1110, y + 40, 1110, y + 54, "#8da4b9")
        end = 1110 + 50 * e.delta / scale
        svg.line(1110, y + 47, end, y + 47, e.color, 5)
        svg.point(end, y + 47, e.color, 5)


def draw_checkers(svg, y):
    svg.text(40, y, "Step checkers · each variant", 28, INK, 700)
    svg.text(40, y + 32, "The panels use different questions. Compare models within each panel.", 18, MUTED)
    for x, key in ((40, "025"), (610, "026")):
        svg.rect(x, y + 56, 550, 252, SNOW, 12)
        svg.text(x + 22, y + 92, "Mixed " + key, 21, INK, 700)
        columns = (246, 364, 480)
        for xx, heading in zip(columns, ("Verdicts", "Pairs", "Families")):
            svg.text(x + xx, y + 92, heading, 17, MUTED, 700, "middle")
        for j, (model, scores) in enumerate(checker_scores(ROOT / "docs/evaluations", key).items()):
            yy = y + 132 + 38 * j
            svg.text(x + 22, yy, model, 17)
            for xx, score in zip(columns, scores):
                svg.text(x + xx, yy, score, 18, BLUE if xx == 364 else INK, 700, "middle")
    svg.text(40, y + 355, "What counts as a complete pair?", 21, INK, 700)
    svg.text(40, y + 390, "Illustration · Each vertex of a convex octagon connects to five nonadjacent vertices.", 18)
    svg.text(40, y + 424, "Accept", 18, GAIN, 700)
    svg.text(129, y + 424, "8 × 5 ÷ 2 = 20 diagonals. Each diagonal has two endpoints.", 18)
    svg.text(40, y + 456, "Reject", 18, LOSS, 700)
    svg.text(129, y + 456, "8 × 5 = 40 diagonals. This counts each diagonal twice.", 18)
    svg.text(40, y + 495, "A pair requires both decisions. A family requires both pairs after a change to the question.", 17, MUTED)


def render_register(groups):
    height = 765 + sum(72 * len(rows) + 70 for _, rows in groups)
    svg = Graphic("Run register",
                  "Study names, example counts, changes, scores and differences in percentage points. "
                  "Source reports and additional variants are linked in the accessible table.", height)
    svg.text(40, 131, "Training sizes count examples, prompts or pairs as marked. Scores use each test’s own denominator.", 18, MUTED)
    scale = 100 if any(abs(e.delta or 0) > 50 for _, rows in groups for e in rows) else 50
    y = 159
    for heading, rows in groups:
        svg.rect(24, y, 1152, 54, INK, 7)
        svg.text(40, y + 34, heading, 18, PAPER, 700)
        svg.text(353, y + 34, "Change and measure", 16, PAPER, 700)
        for x, label in [(804, "Reference"), (975, "Result"), (1110, "Δ points")]:
            svg.text(x, y + 34, label, 16, PAPER, 700, "middle")
        y += 58
        for index, row in enumerate(rows):
            draw_entry(svg, y, row, index % 2, scale)
            y += 72
        y += 12
    svg.text(40, y + 32, "Δ points = 100 × (result − reference) / test size. An unscored test has no measured change.", 17, MUTED)
    draw_checkers(svg, y + 93)
    return svg.finish()


def render_markdown(groups):
    lines = [
        "<!-- Generated by scripts/build_run_history.py. Edit the public registries. -->",
        "# MTAI run history", "",
        "[Score graph](../assets/run-history.svg) · [Full register image](../assets/run-register.svg) · "
        "[Sources and updates](progress.md#run-history) · [All reports](README.md)", "",
        "![Same-test score lines and changes for each study](../assets/run-history.svg)", "",
        "## Reading the graphs", "",
        "Each line holds the questions and grading rule fixed. The first two runs started separately from Qwen. "
        "The [planner baseline](planner-rl-001-before.md) separates a prompt change from reinforcement learning. "
        "Mixed 022–024 reused a local diagnostic. The Mixed 026 line compares Qwen, "
        "the frozen Mixed 025 checker and a vote across three new seeds on the **same 32 pairs**.", "",
        "The lower marks show percentage-point changes within each study. The trials are grouped by series. "
        "Each entry uses a named comparison from its own report. "
        "Different tasks, sample sizes and references make a pooled accuracy misleading. "
        "An evaluation can reuse an existing model. Follow the report link for other variants and measures.", "",
        "## Run register", "",
        "![Study names, changes, training sizes, scores and differences](../assets/run-register.svg)", "",
        "## Exact results and source reports", "",
        "The codes match both figures. The D series covers diagnostic tests. Training sizes refer to "
        "the model updates, while each fraction uses its own evaluation denominator. "
        "The change column gives percentage points. A dash means a comparison is unavailable.", "",
    ]
    for heading, rows in groups:
        lines += [f"### {heading}", "",
                  "| Report | What changed | Measure | Reference | Result | Change | Details |",
                  "|---|---|---|---|---|---:|---|"]
        for e in rows:
            label = f"{e.name} {e.id}" if e.id.isdigit() else f"{e.id} · {e.name}"
            left = f"{e.reference} {e.score(e.before)}" if e.before is not None else "—"
            right = f"{e.candidate} {e.score(e.after)}" if e.after is not None else f"{e.total} planned"
            practice = f" · {e.practice}" if e.practice else ""
            change = f"{e.difference()} pp" if e.delta is not None else "—"
            lines.append(f"| [{label}]({e.source}) · {e.kind}{practice} | {e.change} | {e.measure} | "
                         f"{left} | {right} | {change} | {e.detail} |")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if a generated file differs")
    args = parser.parse_args()
    groups = history()
    files = {
        "assets/run-history.svg": render_history(groups),
        "assets/run-register.svg": render_register(groups),
        "evaluations/run-history.md": render_markdown(groups),
    }
    for relative, text in files.items():
        path = ROOT / "docs" / relative
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                raise SystemExit(f"Regenerate {relative} with scripts/build_run_history.py")
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Verified {sum(len(rows) for _, rows in groups)} history entries in {len(files)} files.")


if __name__ == "__main__":
    main()
