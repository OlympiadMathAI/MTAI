"""Typeset the English circle sheets and graph solutions using Tectonic."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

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
    ("Sirius, 2021, Conditional equalities, 2",
     "https://old.mccme.ru/circles/aav/leaflets/sirius2101/8-2-09-2-algebra.pdf"),
    ("Sirius, 2024, Congruences, 5b",
     "https://math.mosolymp.ru/upload/files/2025/khamovniki/7/20_-_Modular_Comparison_%28Sirius%29.pdf"),
    ("Sirius, 2024--25, Counting in two ways, 6",
     "https://math.mosolymp.ru/upload/files/2025/khamovniki/8/2024-11-30-two-ways"),
    ("Sirius, 2023, Congruent figures, 7",
     "https://old.mccme.ru/circles/aav/leaflets/sirius2301/01-equal-figures.pdf"),
    ("Tournament of the Towns, 2011, Project 1, 2.3",
     "https://olympiads.mccme.ru/lktg/2011/1/1-1en.pdf"),
    ("Tournament of the Towns, 2006, Project 1, 1.1--1.3",
     "https://olympiads.mccme.ru/lktg/2006/1/1-1en.pdf"),
]


GRAPH_DIR = FOLDER / "graphs"
GRAPH_PACKET = GRAPH_DIR / "MTAI-graphs.pdf"
GRAPH_KEY = GRAPH_DIR / "MTAI-graph-solutions.pdf"
MANIFEST = FOLDER / "print.json"
STYLE = Path(__file__).with_name("lesson_library") / "circle.tex"
SIRIUS = "https://sochisirius.ru/uploads/2022/11/"
READINGS = [
    ("7A. Graphs 2, problems 1 and 4", "math_1022_7a_08_grafy_2.pdf"),
    ("7A. Graphs 2, problems 2, 3 and 5", "math_1022_7a_08_grafy_2.pdf"),
    ("7B. Trees, problems 2 and 8", "math_1022_7b_05_derev%27ya.pdf"),
    ("9B. Hamiltonian paths and cycles, problems 1 and 6", "math_1022_9b_12_gamil%27tonovy_puti_i_cikly.pdf"),
    ("8V. Tables as bipartite graphs, problem 0.3", "math_1022_8v_18_tablica_kak_dvudol%27nyj_graf.pdf"),
    ("8G. Coloring vertices, problems 3 and 5", "math_1022_8g_13_vershinnye_raskraski.pdf"),
    ("9A. Directed graphs, problems 4 and 5", "math_1022_9a_08_orgrafy.pdf"),
    ("9B. Turán's theorem, problems 1 and 3", "math_1022_9b_19_teorema_turana.pdf"),
]


def chapter(path, prefix="", count=8):
    intro, *blocks = path.read_text(encoding="utf-8").strip().split("\n## ")
    title, link, setup = intro.strip().split("\n\n")
    expected = "Camp handouts" if prefix else "Graph sheets"
    assert title.startswith("# ") and link == f"[{expected}](README.md)", path
    assert len(blocks) == count, path
    entries = []
    for i, block in enumerate(blocks, 1):
        label, prompt, notes = block.strip().split("\n\n", 2)
        assert label == prefix + str(i), (path, label)
        assert "\n" not in prompt and len(prompt) > 40
        fields = re.fullmatch(
            r"<details>\n<summary>Hint</summary>\n\n(.+?)\n\n</details>\n\n"
            r"<details>\n<summary>Solution</summary>\n\n(.+?)\n\n</details>",
            notes, re.S,
        )
        assert fields and all(len(s) > 25 for s in fields.groups()), (path, label)
        assert block.count("<details>") == block.count("</details>") == 2
        entries.append((prompt, *fields.groups()))
    return title[2:], setup, entries


def tex(text):
    """Accept the small set of inline math commands used by the chapters."""
    parts = text.split("$")
    if len(parts) % 2 != 1:
        raise ValueError(text)
    for i, part in enumerate(parts):
        if i % 2:
            if re.search(r"[%&#~]|\\(?![a-zA-Z{}])|\^\^", part):
                raise ValueError(part)
            commands = set(re.findall(r"\\([a-zA-Z]+)", part))
            allowed = set("binom cap cdot cdots circ ell equiv frac gcd ge lceil ldots le "
                          "lfloor mapsto max mid min ne nmid pmod prec rceil rfloor sum to".split())
            if commands - allowed or parts[i+1][:1].isalnum():
                raise ValueError((part, commands - allowed))
        elif re.search(r"[\\{}%&#_^~<>]", part):
            raise ValueError(part)
    return text


def directions(source, label, url):
    # Percent signs in URI components must survive TeX tokenization.
    return (r"\reading{" + source.replace("%", r"\%") + "}{" + label +
            "}{" + url + "}{Hints and solutions}")


def document(packet):
    graph = packet != PACKET
    solutions = packet == GRAPH_KEY
    main_title = ("Graph theory, solutions" if solutions else
                  "Graph theory, exercises" if graph else "Math circle handouts")
    lines = [STYLE.read_text(encoding="utf-8").replace("@@TITLE@@", main_title)]
    total = len(READINGS) if graph else len(SHEETS)
    for i in range(1, total+1):
        if graph:
            name = f"graphs/{i:02}.md"
            title, setup, entries = chapter(FOLDER / name)
            title = title.removeprefix(f"Graphs {i}. ")
            course = f"Graph theory. Sheet {i}."
            label, file = READINGS[i-1]
            label, url = "Sirius, " + label, SIRIUS + file
            size = 15.1
        else:
            stem, code, subject, discussion = SHEETS[i-1]
            title, setup, entries = chapter(FOLDER / (stem + ".md"), code, 6)
            name = stem + ".md"
            course = f"{subject}. Sheet {code}."
            label, url = COMPANIONS[i-1]
            size = 15.5
        if solutions:
            course = f"Graph theory. Solutions to sheet {i}."
            size = 11.1 if i in (6, 8) else 11.5
        lines.append(r"\sheet{" + course + "}{" + title + "}{" + str(size) + "}")
        lines.append(tex(setup) + r"\par")
        if solutions:
            lines.append(r"\pagestyle{plain}")
        for j, (problem, _, proof) in enumerate(entries, 1):
            # Begin the second page between proofs. Sheets with longer last problems
            # put five solutions on the first page.
            if solutions and j == (5 if i in (1, 2, 5) else 6):
                lines.append(r"\newpage")
            lines.append(r"\task{" + ("" if graph else code) + str(j) + "}" + tex(problem) + r"\par")
            if solutions:
                lines.append(r"\nobreak\smallskip\noindent\textit{Solution.}\enspace " +
                             tex(proof).replace("\n\n", r"\par\smallskip ") + r"\par\medskip")
        if not graph:
            lines.append(r"\par\medskip\textit{For discussion.} " + tex(discussion))
        if not solutions:
            lines.append(directions(url, label, BASE + name))
    lines.append(r"\end{document}")
    return "\n".join(lines) + "\n"


def record(packet, data):
    return {"source": hashlib.sha256(document(packet).encode()).hexdigest(),
            "pdf": hashlib.sha256(data).hexdigest()}


def build(packet, directory, offline):
    cache = ROOT / ".cache" / "tectonic"
    env = dict(os.environ, TECTONIC_CACHE_DIR=str(cache), SOURCE_DATE_EPOCH="1704067200")
    if os.name == "nt":
        env.update(APPDATA=str(cache), LOCALAPPDATA=str(cache))
    cmd = ["tectonic", "--untrusted", "-Z", "deterministic-mode"]
    if offline:
        cmd.append("--only-cached")
    run = subprocess.run(cmd+["-"], cwd=directory, input=document(packet).encode(),
                         env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = run.stdout.decode("utf-8", "replace")
    if run.returncode or "Overfull" in output or "Missing character" in output:
        raise RuntimeError(output[-2200:])
    data = (directory / "texput.pdf").read_bytes()
    info = subprocess.check_output(["pdfinfo", "texput.pdf"], cwd=directory)
    pages = int(re.search(rb"Pages:\s*(\d+)", info)[1])
    if packet == GRAPH_KEY:
        if pages != 2 * len(READINGS):
            raise ValueError("Each sheet needs exactly two pages of solutions")
    else:
        count = len(SHEETS) if packet == PACKET else len(READINGS)
        if pages != count:
            raise ValueError(f"{packet.name} should have {count} pages, got {pages}")
        urls = subprocess.check_output(["pdfinfo", "-url", "texput.pdf"], cwd=directory)
        links = re.findall(rb"https://\S+", urls)
        expected = re.findall(r"\\reading\{(.+?)\}\{.+?\}\{(.+?)\}", document(packet))
        targets = [s.replace(r"\%", "%").encode() for pair in expected for s in pair]
        if links != targets:
            raise ValueError((links, targets))
    print(f"{packet.name}: {pages} pages, {len(data)} bytes")
    return data


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--offline", action="store_true", help="use only cached TeX packages")
    cli.add_argument("--check", action="store_true", help="rebuild in memory and compare")
    args = cli.parse_args()
    tmp = ROOT / ".cache" / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    packets = {}
    for packet in (PACKET, GRAPH_PACKET, GRAPH_KEY):
        with tempfile.TemporaryDirectory(dir=tmp) as work:
            packets[packet] = build(packet, Path(work), args.offline)
    manifest = {p.name: record(p, data) for p, data in packets.items()}
    if args.check:
        assert manifest == json.loads(MANIFEST.read_text(encoding="utf-8"))
        assert all(p.read_bytes() == data for p, data in packets.items())
    else:
        for p, data in packets.items():
            p.write_bytes(data)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
