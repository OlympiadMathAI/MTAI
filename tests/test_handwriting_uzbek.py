"""Exercise the browser's local Uzbek editing tools without a model or network."""

import json
from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required to run the reader's JavaScript")
class UzbekTextTests(unittest.TestCase):
    def evaluate(self, text):
        script = """
            require("./mtai/reader/uzbek.js");
            const {normalize, toLatin, unfamiliar} = globalThis.UzbekText;
            const text = require("node:fs").readFileSync(0, "utf8");
            process.stdout.write(JSON.stringify([normalize(text), toLatin(text), unfamiliar(text)]));
        """
        result = subprocess.run(
            [NODE, "-e", script], cwd=ROOT, input=text.encode("utf-8"), capture_output=True,
            check=True, timeout=10,
        )
        return json.loads(result.stdout)

    def edit(self, text):
        return self.evaluate(text)[:2]

    def test_cyrillic_lookalikes_are_flagged_not_guessed(self):
        text = r"Тӱҥри тӱртбурчак. Ечим $ӧ_1$"
        self.assertEqual(self.evaluate(text), [
            text, r"Тӱҥри тӱртбурчак. Yechim $ӧ_1$", ["ӱ", "ҥ"],
        ])

    def test_normalize_word_marks_only(self):
        text = "O'zbek, to‘g’ri, oʼn, G\x60arb, bog'. Maʼno. g'(x), O', G′, log'(x), O'A', O'AB."
        expected = "Oʻzbek, toʻgʻri, oʻn, Gʻarb, bogʻ. Maʼno. g'(x), O', G′, log'(x), O'A', O'AB."
        self.assertEqual(self.edit(text), [expected, text])
        self.assertEqual(self.edit(expected), [expected, expected])

    def test_transliterate_uzbek_prose(self):
        text = "Тўғри тўртбурчакнинг эни 3, бўйи 5. Юзаси 15.\nҚийматни ҳисобланг."
        expected = "Toʻgʻri toʻrtburchakning eni 3, boʻyi 5. Yuzasi 15.\nQiymatni hisoblang."
        self.assertEqual(self.edit(text), [text, expected])

    def test_case_and_context(self):
        text = "Ечим, ЕЧИМ. Поезд, кетди, цирк, лицей, маъно. Шарт Ёзув ЧИЗИҚ."
        expected = "Yechim, YECHIM. Poyezd, ketdi, sirk, litsey, maʼno. Shart Yozuv CHIZIQ."
        self.assertEqual(self.edit(text), [text, expected])

    def test_protect_math_while_editing_surrounding_text(self):
        math = (
            r"$O'A+х$ \(g'x+у\) \[O'A=ч\] $$ғ+g'x$$ "
            r"\frac{\text{O'zbek}}{ғ} \begin{align*}ғ&=O'A\end{align*}"
        )
        text = "Ечим O'z " + math + " Ўн o'n"
        self.assertEqual(self.edit(text), [
            "Ечим Oʻz " + math + " Ўн oʻn",
            "Yechim O'z " + math + " Oʻn o'n",
        ])

    def test_incomplete_ocr_math_left_alone(self):
        text = r"\[O'AB, қисм"
        self.assertEqual(self.edit(text), [text, text])
