"""Build the six student pages from the English Markdown chapters."""
import argparse
import hashlib
import math
import os
import re
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "lessons" / "handouts"
PACKET = FOLDER / "MTAI-camp.pdf"
BASE = "https://github.com/OlympiadMathAI/MTAI/blob/main/lessons/handouts/"
SHEETS = [
    ("scores", "A", "Algebra", "How does the one missing number in A1 reveal a rule for every board?"),
    ("ones", "N", "Number theory", "Explain exactly what can go wrong when you cancel a common factor."),
    ("counting", "C", "Combinatorics", "Give both a lower bound and an actual coloring. Why do you need both?"),
    ("geometry", "G", "Geometry", "Which part of the crossing count would fail without coprimality?"),
    ("intersections", "T", "Circular routes", "Return to T3. Which features of that example does T6 force?"),
    ("zero-sums", "Z", "Zero sums", "Explain why swapping pairs separately would leave a gap in Z5."),
]


# Each page links to a specific companion problem in the source archive.
COMPANIONS = [
    ("Sirius   /   2021   /   Conditional equalities, 2",
     "https://old.mccme.ru/circles/aav/leaflets/sirius2101/8-2-09-2-algebra.pdf"),
    ("Sirius   /   2024   /   Congruences, 5b",
     "https://math.mosolymp.ru/upload/files/2025/khamovniki/7/20_-_Modular_Comparison_%28Sirius%29.pdf"),
    ("Sirius   /   2024–25   /   Counting in two ways, 6",
     "https://math.mosolymp.ru/upload/files/2025/khamovniki/8/2024-11-30-two-ways"),
    ("Sirius   /   2023   /   Congruent figures, 7",
     "https://old.mccme.ru/circles/aav/leaflets/sirius2301/01-equal-figures.pdf"),
    ("Tournament of the Towns   /   2011   /   Project 1, 2.3",
     "https://olympiads.mccme.ru/lktg/2011/1/1-1en.pdf"),
    ("Tournament of the Towns   /   2006   /   Project 1, 1.1–1.3",
     "https://olympiads.mccme.ru/lktg/2006/1/1-1en.pdf"),
]


def source_hash():
    paths = [Path(__file__), *(FOLDER / (s[0] + ".md") for s in SHEETS)]
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.read_text(encoding="utf-8").encode("utf-8") + b"\0")
    return digest.hexdigest()


def read_sheet(name, code):
    text = (FOLDER / (name + ".md")).read_text(encoding="utf-8")
    intro, *blocks = text.strip().split("\n## ")
    title, link, setup = intro.strip().split("\n\n")
    assert title.startswith("# ") and link == "[Camp handouts](README.md)"
    assert len(blocks) == 6
    prompts = []
    for i, block in enumerate(blocks, 1):
        label, prompt, *notes = block.strip().split("\n\n", 2)
        assert label == code + str(i)
        assert len(notes) == 1 and "\n" not in prompt and len(prompt) > 40
        fields = re.fullmatch(
            r"<details>\n<summary>Hint</summary>\n\n(.+?)\n\n</details>\n\n"
            r"<details>\n<summary>Solution</summary>\n\n(.+?)\n\n</details>",
            notes[0], re.S,
        )
        assert fields and all(len(s) > 25 for s in fields.groups()), label
        assert block.count("<details>") == 2 and block.count("</details>") == 2
        prompts.append((label, prompt))
    return title[2:], setup, prompts


# All coordinates below are points measured from the top left of an A4 page.
W, H = 210 * 72 / 25.4, 297 * 72 / 25.4
INK, FAINT, TEAL, OCHRE = "#15283d", "#ccd8dc", "#006b65", "#a6441e"
L, R = 40, W - 40


def diagram(ax, code):
    """Small vector sketches for the opening cases, with no answer labels."""
    def point(x, y, color=INK, size=3.3):
        ax.plot(x, y, "o", ms=size, color=color, clip_on=False)

    def segment(a, b, color=INK, lw=1.2, style="-"):
        ax.plot(*zip(a, b), color=color, lw=lw, ls=style)

    def note(x, y, s, color=INK, size=10):
        ax.text(x, y, s, ha="center", va="center", color=color, fontsize=size)

    if code == "G":
        a, b, c, d = (449, 182), (537, 182), (537, 116), (449, 116)
        for start, end in [(a,b), (b,c), (c,d), (d,a)]:
            segment(start, end)
        for x, y, s in [(440,186,"A"), (546,186,"B"), (546,112,"C"), (440,112,"D"),
                        (493,192,"4"), (437,149,"3")]:
            note(x, y, s)
        ax.annotate("", xy=(492,139), xytext=a,
                    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.8, shrinkA=0))
        note(481, 170, r"$45^\circ$", OCHRE, 11)
    elif code in ("T", "C"):
        n = 7 if code == "T" else 5
        ring = [(493+36*math.sin(2*math.pi*i/n), 152-36*math.cos(2*math.pi*i/n))
                for i in range(n)]
        for i, a in enumerate(ring):
            for j, b in enumerate(ring[:i]):
                if code == "T" and (i-j) not in (1, n-1):
                    continue
                segment(a, b, TEAL if code == "T" else "#93a3ad", 1.4 if code == "T" else 1)
        for i, a in enumerate(ring):
            point(*a, size=5)
            if code == "T":
                note(493+1.32*(a[0]-493), 152+1.32*(a[1]-152), str(i+1), size=8.5)
    elif code == "N":
        for i in range(1, 5):
            note(496, 110+i*17, "  ".join(["1"] * i), TEAL if i==3 else INK, 13)
        segment((452,188), (540,188), OCHRE)
    else:
        from matplotlib.patches import Rectangle
        rows = [[2, 2, -1, -1, "?"]] if code == "A" else [[3, 3, 3], [3, 3, "x"]]
        for j, row in enumerate(rows):
            for i, value in enumerate(row):
                x = 493 + (i-(len(row)-1)/2)*25
                y = 150 + (j-(len(rows)-1)/2)*36
                missing = isinstance(value, str)
                ax.add_patch(Rectangle((x-10.5,y-15),21,30,edgecolor=OCHRE if missing else TEAL,
                                       facecolor="#fff5ee" if missing else "#edf8f6", lw=0.9))
                note(x, y, "$"+str(value)+"$", OCHRE if missing else INK, 13)


def draw_page(pdf, number, name, code, subject, question):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.font_manager import FontProperties

    title, setup, prompts = read_sheet(name, code)
    fig = Figure(figsize=(W/72, H/72), dpi=144)
    renderer = FigureCanvasAgg(fig).get_renderer()
    ax = fig.add_axes([0,0,1,1], xlim=(0,W), ylim=(H,0))
    ax.axis("off")
    accent = TEAL if number <= 4 else OCHRE

    def label(x, y, value, size=9, color=INK, weight="normal", **options):
        ax.text(x, y, value, fontsize=size, fontweight=weight, color=color, **options)

    def rule(y, color=FAINT, width=0.65):
        ax.plot([L, R], [y, y], lw=width, color=color)

    def paragraph(x, y, value, width, size, leading, bottom):
        prop = FontProperties(family="STIXGeneral", size=size)
        lines = []
        line = ""
        value = re.sub(r"\\(ge|le)(?![a-zA-Z])", r"\\\1q", value)
        # Keep a whole expression together, even when its TeX contains spaces.
        for word in re.findall(r"(?:\$[^$]+\$|[^\s$]+)+", value):
            trial = (line+" "+word).strip()
            length = renderer.get_text_width_height_descent(trial, prop, "$" in trial)[0] / 2
            if length > width:
                assert line, word
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
        for line in lines:
            assert y <= bottom, (name, value, y, bottom)
            label(x, y, line, size, family="STIXGeneral")
            y += leading

    kind = "CLASS" if number <= 4 else "PROJECT"
    label(L, 36, "MTAI   /   MATH CIRCLE", 10, accent, "bold")
    label(R, 36, f"{kind}   {number:02d}     /     {subject.upper()}", 9, INK, "bold", ha="right")
    rule(47, accent, 1.35)
    label(L, 83, title, 24, INK, "bold", family="STIXGeneral")
    paragraph(L, 117, setup, 365, 12.6, 16, 198)
    diagram(ax, code)
    rule(210)
    for i, (key, text) in enumerate(prompts):
        y = 235 + 79*i
        label(L, y, key, 12, accent, "bold")
        paragraph(L+42, y, text, R-L-48, 13.0, 16.3, y+50)
        if i != 5:
            if i == 2 and number > 4:
                label(L+42, y+58, "PAUSE   /   Hand in your first argument. Compare proofs before continuing.",
                      8.6, accent, "bold")
            else:
                rule(y+57)
    rule(708, accent, 1.1)
    label(L, 731, "AT THE BOARD", 8.8, accent, "bold")
    paragraph(L, 754, question, R-L, 12.5, 15, 771)
    rule(786)
    companion, target = COMPANIONS[number-1]
    label(L, 805, companion, 8.2, url=target)
    label(R, 805, "Hints and proofs    /    "+name+".md", 8.5, accent, ha="right",
          url=BASE+name+".md")
    pdf.savefig(fig)
    fig.clear()


def build():
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache" / "matplotlib"))
    import matplotlib as mpl
    from matplotlib.backends.backend_pdf import PdfPages
    output = BytesIO()
    metadata = {"Subject": source_hash(), "Title": "MTAI | Math circle handouts", "Author": "MTAI",
                "CreationDate": None, "ModDate": None}
    with mpl.rc_context({"mathtext.fontset": "stix", "pdf.fonttype": 42,
                         "font.family": "DejaVu Sans", "text.usetex": False}), \
            PdfPages(output, metadata=metadata) as pdf:
        for i, sheet in enumerate(SHEETS, 1):
            draw_page(pdf, i, *sheet)
    return output.getvalue()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="compare with the published packet")
    args = cli.parse_args()
    packet = build()
    if args.check:
        if PACKET.read_bytes() != packet:
            raise SystemExit("Packet differs. Check the Matplotlib version or rebuild.")
    else:
        PACKET.write_bytes(packet)
    print(f"{len(SHEETS)} pages | {len(packet)} bytes | SHA-256 {hashlib.sha256(packet).hexdigest()}")
