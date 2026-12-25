"""Coverage, tamper resistance and small independent counts for Proof 002."""

import json
import unittest
from collections import Counter
from itertools import combinations, product
from unittest.mock import patch

from mtai import proof002_combinatorics as bank


class CombinatoricsTests(unittest.TestCase):
    def test_bank_round_trip(self):
        rows = list(bank.rows())
        self.assertEqual(rows, list(bank.rows()))
        self.assertEqual(len(rows), len({r["id"] for r in rows}))
        self.assertEqual(len(rows), len({r["problem"].casefold() for r in rows}))
        counts = Counter(r["level"] for r in rows)
        for level, minimum in ((2, 160), (3, 225), (4, 160), (5, 100)):
            self.assertGreaterEqual(counts[level], minimum)
            self.assertGreaterEqual(len({r["family"] for r in rows if r["level"] == level}), 3)
        for row in rows:
            with self.subTest(row=row["id"]):
                self.assertTrue(row["id"].startswith("C2-"))
                self.assertEqual(row["topic"], "combinatorics")
                self.assertTrue(bank.validate(json.loads(json.dumps(row, sort_keys=True))))

    def test_statement_and_proof_mutations_in_every_family(self):
        examples = {row["family"]: row for row in bank.rows()}
        for name, row in examples.items():
            steps = row["steps"]
            with self.subTest(family=name):
                for altered in (steps[1:], steps[::-1], [*steps, steps[-1]], tuple(steps)):
                    with self.assertRaises(ValueError):
                        bank.validate(dict(row, steps=altered))
                for i, step in enumerate(steps):
                    changed = list(steps)
                    changed[i] = step.replace("1", "9") if "1" in step else step + " Therefore 0 = 1."
                    with self.assertRaises(ValueError):
                        bank.validate(dict(row, steps=changed))
                with self.assertRaises(ValueError):
                    bank.validate(dict(row, problem=row["problem"] + " Assume the result."))

    def test_invalid_schema_parameters_and_labels(self):
        row = next(bank.rows())
        params = row["params"]
        self.assertEqual(params["x"], 1)
        for invalid in (
            None, [], {}, {k: v for k, v in row.items() if k != "problem"},
            dict(row, extra=1), dict(row, topic="algebra"), dict(row, level=3),
            dict(row, level=2.0), dict(row, id="C2-other"), dict(row, family="runs"),
            dict(row, family=[]), dict(row, family="missing"), dict(row, params=[]),
            dict(row, params={}), dict(row, params=dict(params, extra=1)),
            *(dict(row, params=dict(params, x=v)) for v in (1.0, True, "1", 0, -3, 2, 10**7)),
        ):
            with self.assertRaises(ValueError):
                bank.validate(invalid)

    def test_canonical_rendering_is_insufficient(self):
        # Simulate a generation bug that changes the intermediate arithmetic
        # consistently in the row AND in the renderer used at validation time.
        examples = {row["family"]: row for row in bank.rows()}
        for name, row in examples.items():
            family = bank._FAMILIES[name]
            proof = family.render(*row["params"].values())
            faulty = proof._replace(
                steps=["The first count is -1.", *proof.steps[1:]],
                certificate=(-1, *proof.certificate[1:]),
            )
            broken = family._replace(render=lambda *args: faulty)
            with self.subTest(family=name), patch.dict(bank._FAMILIES, {name: broken}):
                with self.assertRaises(ValueError):
                    bank.validate(dict(row, steps=faulty.steps))

    def test_small_counts_and_extreme_cases(self):
        for name, args, expected in (
            ("detour", (5, 4, 1, 1), 56),
            ("spacing", (8, 3, 1), 20),
            ("pairs", (3, 4), 10),       # Three triples realize three pairs.
            ("pairs", (3, 6), 12),       # Every ball is required.
            ("runs", (7, 3, 2), 20),
            ("tiles", (6, 1, 1), 13),
            ("fixed", (6, 3), 40),
            ("capacity", (6, 2, 6), 141),  # Two violations leave zero counters.
            ("chords", (5, 2), 19),
            ("theta", (3, 2, 2, 2), 30),
            ("necklace", (8, 4), 8),
            ("graphs", (5, 4), 125),
            ("walks", (5, 1, 3), 14),
        ):
            with self.subTest(family=name):
                family = bank._FAMILIES[name]
                self.assertIn(args, family.cases)
                self.assertEqual(family.render(*args).certificate[-1], expected)
                self.assertEqual(family.check(*args)[-1], expected)

    def test_component_counts_by_explicit_graphs(self):
        edges = list(combinations(range(5), 2))
        for k in (4, 5, 6):
            counts = Counter()
            for selected in combinations(edges, k):
                reached = {0}
                for _ in range(4):
                    for u, v in selected:
                        if u in reached or v in reached:
                            reached.update((u, v))
                counts[len(reached)] += 1
            _, _, terms, _, connected = bank._graphs_check(5, k)
            self.assertEqual((*terms, connected), tuple(counts[j] for j in range(1, 6)))

    def test_necklace_with_several_proper_periods(self):
        orbit_sizes = {}
        for ones in combinations(range(12), 6):
            word = "".join("1" if i in ones else "0" for i in range(12))
            orbit = {word[i:] + word[:i] for i in range(12)}
            orbit_sizes[min(orbit)] = len(orbit)
        _, table, answer = bank._necklace_check(12, 6)
        sizes = Counter(orbit_sizes.values())
        self.assertEqual(set(sizes), {2, 4, 6, 12})
        self.assertEqual(answer, sizes[12])
        for length, _, _, _, primitive in table:
            self.assertEqual(primitive, length * sizes[length])

    def test_walk_pairs_by_exhaustive_steps(self):
        ways = Counter()
        for moves in product((-1, 1), repeat=12):
            x, y = 0, 2
            for i in range(0, 12, 2):
                x += moves[i]
                y += moves[i + 1]
                if x < 0 or y < 0 or x == y:
                    break
            else:
                ways[x, y] += 1
        for n, a, b in bank._FAMILIES["walks"].cases:
            if n == 6:
                self.assertEqual(bank._walks_check(n, a, b)[-1], ways[a, b])


if __name__ == "__main__":
    unittest.main()
