"""Render paired results from public study totals using only the standard library."""

import argparse
from pathlib import Path
from xml.sax.saxutils import escape


OUTPUT = Path(__file__).resolve().parents[1] / "docs/assets/training-diagnostics.svg"

# Add one row per matched comparison. Counts refer to the named measure.
# Study, measure, correct before, correct after, shared denominator.
ROWS = (
    ("Planner RL 001", "Correct requests, planned prompt", 64, 64, 72),
    ("Selector RL 002", "Stories with all four variants correct", 17, 20, 48),
    ("Factor Proof 003", "Complete certificates", 0, 0, 48),
    ("Identity 004", "Complete identities", 0, 8, 64),
    ("Identity RL 005", "Complete identities", 27, 29, 128),
    ("Identity Format 006", "Rearranged equations", 0, 5, 24),
    ("Identity RL 007", "Rearranged equations", 6, 7, 24),
    ("Coefficients 009", "Correct factors in both variable orders", 11, 12, 24),
    ("Mixed 010", "Sound conclusions vs Pilot 004", 14, 13, 96),
    ("Transfer 011", "Pilot 004 vs 010, new families", 4, 5, 48),
    ("Mixed 012", "Sound conclusions vs 010", 26, 5, 48),
    ("Transfer 013", "010 vs 012, new families", 7, 4, 48),
    ("Mixed 018 · Repair step 4", "Complete proofs vs Qwen", 1, 1, 24),
    ("Mixed 019 · Repair", "Complete proofs vs Qwen", 0, 0, 12),
    ("Mixed 021 · Clean", "First-error decisions vs Qwen", 11, 12, 48),
    ("Mixed 021 · Stronger", "First-error decisions vs Qwen", 11, 11, 48),
    ("Mixed 022 · Internal", "Step verdicts vs Qwen", 12, 11, 24),
    ("Mixed 022 · Local", "Step verdicts vs Qwen", 12, 13, 24),
    ("Mixed 023 · Internal", "Step verdicts vs 022", 11, 12, 24),
    ("Mixed 023 · Internal", "Complete pairs vs 022", 1, 0, 12),
    ("Mixed 023 · Local", "Step verdicts vs 022", 13, 13, 24),
    ("Mixed 023 · Local", "Complete pairs vs 022", 1, 1, 12),
    ("Mixed 024 · Internal", "Step verdicts vs 023", 12, 11, 24),
    ("Mixed 024 · Internal", "Complete pairs vs 023", 0, 1, 12),
    ("Mixed 024 · Local", "Step verdicts vs 023", 13, 12, 24),
    ("Mixed 024 · Local", "Complete pairs vs 023", 1, 0, 12),
    ("Mixed 024 · Changed givens", "Step verdicts vs 023", 14, 16, 32),
    ("Mixed 024 · Changed givens", "Both rankings correct vs 023", 0, 1, 8),
    ("Mixed 025 · Training", "Binary vs fixed · complete pairs", 5, 8, 16),
    ("Mixed 025 · Held out", "Binary vs fixed · complete pairs", 0, 0, 16),
    ("Mixed 025 · Held out", "Binary vs digit · step verdicts", 20, 16, 32),
    ("Mixed 025 · Held out", "Binary vs digit · complete pairs", 5, 0, 16),
    ("Mixed 026 · Seed 42", "Complete pairs vs 025 digit", 23, 23, 32),
    ("Mixed 026 · Seed 137", "Complete pairs vs 025 digit", 23, 23, 32),
    ("Mixed 026 · Seed 2027", "Complete pairs vs 025 digit", 23, 19, 32),
    ("Mixed 027 · Choice", "Both orders vs separate scores", 35, 11, 48),
    ("Mixed 027 · Cutoff", "Complete pairs vs zero", 20, 20, 48),
    ("Mixed 028 · Verdicts", "With observation vs plain", 59, 54, 96),
    ("Mixed 028 · Complete pairs", "With observation vs plain", 19, 18, 48),
    ("Mixed 028 · One valid", "Complete pairs vs plain", 8, 7, 24),
    ("Mixed 028 · Both valid", "Complete pairs vs plain", 9, 1, 12),
    ("Mixed 028 · Both invalid", "Complete pairs vs plain", 2, 10, 12),
    ("Mixed 029 · Development", "Useful facts vs original", 1, 10, 24),
    ("Mixed 029 · Development", "Both versions useful", 0, 3, 12),
    ("Mixed 030 · Correct values", "Passed to next step", 5, 5, 24),
    ("Mixed 030 · Wrong values", "Blocked before next step", 0, 19, 19),
    ("Mixed 031 · Recoveries", "High or low vs rejection only", 0, 0, 21),
    ("Mixed 031 · Closer on retry", "Reduced absolute error", 0, 1, 21),
    ("Mixed 031 · Verified total", "Including first successes", 3, 3, 24),
    ("Mixed 032 · Recoveries", "Expression vs direct integer", 2, 6, 19),
    ("Mixed 032 · Closer on retry", "Reduced absolute error", 3, 11, 19),
    ("Mixed 032 · Verified total", "Including first successes", 7, 11, 24),
    ("Mixed 033 · Recoveries", "Expression vs direct integer", 0, 8, 18),
    ("Mixed 033 · Conditions", "Both conditions verified", 2, 4, 12),
    ("Mixed 033 · Numbers", "Both number sets verified", 2, 6, 12),
    ("Mixed 033 · Full families", "All four variants verified", 1, 2, 6),
    ("Mixed 033 · Verified total", "Including first successes", 6, 14, 24),
    ("Mixed 034 · Recoveries", "Plan vs expression alone", 7, 8, 22),
    ("Mixed 034 · Conditions", "Both conditions verified", 2, 2, 12),
    ("Mixed 034 · Numbers", "Both number sets verified", 4, 4, 12),
    ("Mixed 034 · Full families", "All four variants verified", 1, 1, 6),
    ("Mixed 034 · Verified total", "Including first successes", 9, 10, 24),
    ("Mixed 035 · Expression", "Digit-free vs no plan", 0, 1, 18),
    ("Mixed 035 · Recoveries", "Digit-free vs original plan", 1, 1, 18),
    ("Mixed 035 · Quoted word", "Changed word in quote", 0, 2, 18),
    ("Mixed 035 · Conditions", "Both conditions verified", 2, 2, 12),
    ("Mixed 035 · Numbers", "Both number sets verified", 3, 3, 12),
    ("Mixed 035 · Full families", "All four variants verified", 1, 1, 6),
    ("Mixed 035 · Verified total", "Including first successes", 7, 7, 24),
    ("Mixed 036 · Recoveries", "Assisted vs self-selected", 3, 4, 15),
    ("Mixed 036 · Operation", "Reference operation matched", 2, 3, 15),
    ("Mixed 036 · Conditions", "Both conditions verified", 4, 5, 12),
    ("Mixed 036 · Numbers", "Both number sets verified", 5, 6, 12),
    ("Mixed 036 · Full families", "All four variants verified", 1, 2, 6),
    ("Mixed 036 · Verified total", "Including first successes", 12, 13, 24),
    ("Mixed 037 · Baseline", "Phrase vs self-selected", 6, 7, 20),
    ("Mixed 037 · Recoveries", "Concept vs phrase alone", 7, 8, 20),
    ("Mixed 037 · Operation", "Used the planned operation", 5, 5, 20),
    ("Mixed 037 · Conditions", "Both conditions verified", 2, 2, 12),
    ("Mixed 037 · Numbers", "Both number sets verified", 5, 5, 12),
    ("Mixed 037 · Full families", "All four variants verified", 1, 1, 6),
    ("Mixed 037 · Verified total", "Including first successes", 11, 12, 24),
)

INK, MUTED = "#162d43", "#50647a"
BEFORE, AFTER = "#526d91", "#08766d"
WIDTH, TOP, ROW_HEIGHT = 960, 140, 86
START, SPAN = 340, 264


def render(rows=ROWS):
    if not rows:
        raise ValueError("Expected at least one comparison")
    descriptions = []
    for name, measure, before, after, n in rows:
        if (not name.strip() or not measure.strip()
                or any(type(x) is not int for x in (before, after, n))
                or n <= 0 or not (0 <= before <= n and 0 <= after <= n)):
            raise ValueError(f"Invalid comparison for {name}")
        descriptions.append(f"{name}. {measure}. Before {before} of {n}, after {after} of {n}.")

    height = TOP + len(rows) * ROW_HEIGHT + 14
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title description" '
        'font-family="Arial, Helvetica, sans-serif">',
        '<title id="title">Training diagnostics by study</title>',
        '<desc id="description">Each row compares methods on the same questions. '
        'The upper bar shows the reference model and the lower bar shows the candidate. '
        'Change counts additional correct results. ' + escape(" ".join(descriptions)) + '</desc>',
        f'<rect x="1" y="1" width="{WIDTH-2}" height="{height-2}" rx="16" '
        'fill="#ffffff" stroke="#d6e0ea"/>',
    ]

    def text(x, y, value, size, color=INK, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(value)}</text>')

    text(30, 42, "Training diagnostics", 28, weight=700)
    text(30, 71, "Each row compares methods on the same questions. Scoring differs by study.", 17, MUTED)
    out.append('<rect x="15" y="92" width="930" height="48" rx="6" fill="#f1f5f9"/>')
    text(30, 122, "Study and measure", 16, weight=700)
    for pct in (0, 25, 50, 75, 100):
        text(START + SPAN * pct // 100, 121, f"{pct}%", 15, MUTED, anchor="middle")
    for x, label, color in ((687, "Before", BEFORE), (796, "After", AFTER)):
        out.append(f'<rect x="{x-39}" y="112" width="12" height="8" rx="3" fill="{color}"/>')
        text(x+7, 122, label, 16, color, 700, "middle")
    text(894, 122, "Change", 16, weight=700, anchor="middle")

    for i, (name, measure, before, after, n) in enumerate(rows):
        y = TOP + ROW_HEIGHT * i
        if i:
            out.append(f'<path d="M30 {y}H930" stroke="#dfe7ef"/>')
        out.append('<g>')
        text(30, y+36, name, 19, weight=700)
        text(30, y+61, measure, 16, MUTED)
        for offset, x, value, color in ((28, 687, before, BEFORE), (47, 796, after, AFTER)):
            out.append(f'<rect x="{START}" y="{y+offset}" width="{SPAN}" height="11" rx="4" fill="#e6edf4"/>')
            if value:
                out.append(f'<rect x="{START}" y="{y+offset}" width="{SPAN*value/n:.3f}" '
                           f'height="11" rx="4" fill="{color}"/>')
            text(x, y+50, f"{value}/{n}", 20, color, 700, "middle")
        delta = after - before
        tint = AFTER if delta > 0 else "#a03b20" if delta < 0 else MUTED
        text(894, y+50, f"{delta:+}" if delta else "0", 19, tint, 700, "middle")
        out.append('</g>')
    return "\n".join([*out, "</svg>", ""])


def main(argv=None, *, output=OUTPUT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the checked-in chart is missing or stale")
    args = parser.parse_args(argv)
    data = render().encode("utf-8")
    if args.check:
        if not output.is_file() or output.read_bytes() != data:
            parser.exit(1, "Missing or stale chart. Run python scripts/build_diagnostic_chart.py\n")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)


if __name__ == "__main__":
    main()
