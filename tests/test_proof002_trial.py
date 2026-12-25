"""Offline tests with invented IDs and binary votes. No held-out data or models."""
import unittest
from collections import Counter
from copy import deepcopy
from mtai.proof_data import TOPICS
from mtai.proof002_trial import (LEVELS, QUARTER, PANEL, STEPS, audit_order, blind,
                                 curriculum, decide, gates, panel_check, select, unblind)


def make_rows(counts):
    rows = {}
    for topic, line in zip(TOPICS, counts):
        for level, n in zip(LEVELS, line):
            for j in range(n):
                k = f"{topic}_class{level}_item{j}"
                rows[k] = dict(id=k, problem=f"Test placeholder {k}", topic=topic,
                               level=level, steps=["placeholder"])
    return rows


def scores(panel, n):
    return {key: dict(complete=i < n, answer=True, style=True)
            for i, key in enumerate(panel)}


class Proof002Tests(unittest.TestCase):
    def test_curriculum(self):
        rows = list(make_rows([[4 * n for n in QUARTER]] * 4).values())
        orders = curriculum(rows)
        self.assertEqual(orders, curriculum(rows))
        table = audit_order(rows, orders)
        self.assertEqual([r["step"] for r in table], list(STEPS))
        self.assertEqual(table[0]["levels"], [140, 196, 140, 84])
        self.assertEqual(table[-1]["topics"], [1120] * 4)
        self.assertEqual(table[4]["unique"], 2240)
        self.assertNotEqual(orders[0], orders[1])
        broken = deepcopy(orders)
        pos = next(i for i in range(560, 1120) if rows[broken[0][i]]["level"] != rows[broken[0][0]]["level"])
        broken[0][pos], broken[0][0] = broken[0][0], broken[0][pos]
        with self.assertRaises(ValueError):
            audit_order(rows, broken)
        rows[4]["problem"] = rows[1]["problem"].upper() + "!"
        with self.assertRaises(ValueError):
            curriculum(rows)

    def test_panel_shapes(self):
        for phase, target in (("dev", [25, 35, 25, 15]), ("locked", [30, 45, 45, 30])):
            panel = make_rows(PANEL[phase])
            panel_check(panel, phase)
            counts = Counter(r["level"] for r in panel.values())
            self.assertEqual([counts[i] for i in LEVELS], target)
            panel.popitem()
            with self.assertRaises(ValueError):
                panel_check(panel, phase)

    def test_selection(self):
        dev = make_rows(PANEL["dev"])
        arms = {"base": scores(dev, 10), **{str(k): scores(dev, 13) for k in STEPS}}
        self.assertFalse(select(dev, arms)["proceed"])
        arms["420"] = scores(dev, 14)
        arms["560"] = scores(dev, 14)
        for row in arms["420"].values():
            row["style"] = False
        choice = select(dev, arms)
        self.assertEqual(choice["step"], 420)
        self.assertTrue(choice["proceed"])
        arms.pop("840")
        with self.assertRaises(ValueError):
            select(dev, arms)

    def test_identical_outputs_receive_one_vote_pair(self):
        dev = make_rows(PANEL["dev"])
        arms = ["base", *map(str, STEPS)]
        pred = {arm: {k: {"text": "same", "limited": False} for k in dev} for arm in arms}
        pred["140"][next(iter(dev))]["text"] = "new"
        packet, key = blind(dev, pred, arms, "dev")
        self.assertEqual(len(packet), 101)
        self.assertTrue(all(set(r) == {"id", "problem", "reference", "response", "limited"}
                            for r in packet.values()))
        votes = scores(packet, 20)
        result = unblind(dev, arms, key, packet, votes)
        self.assertEqual(result["280"], result["base"])
        self.assertEqual(sum(map(len, result.values())), 900)
        next(iter(key.values()))["arms"].clear()
        with self.assertRaises(ValueError):
            unblind(dev, arms, key, packet, votes)

    def test_locked_gate(self):
        test = make_rows(PANEL["locked"])
        sel = {"step": 140, "proceed": False, "reports": {"140": {"all": {"complete": {"delta": 4}}}}}
        pair = {"base": scores(test, 1), "140": scores(test, 9)}
        with self.assertRaises(ValueError):
            decide(test, pair, sel)
        sel["proceed"] = True
        output = decide(test, pair, sel)
        self.assertTrue(output["eligible"])
        self.assertEqual(output["paired_p"], "1/256")
        report = output["report"]
        for name, limit in (("level/4", 0), ("level/5", 0), ("level/3", -2), ("topic/geometry", -2)):
            prior = report[name]["complete"]["delta"]
            report[name]["complete"]["delta"] = limit
            self.assertTrue(gates(report)["eligible"])
            report[name]["complete"]["delta"] -= 1
            self.assertFalse(gates(report)["eligible"])
            report[name]["complete"]["delta"] = prior
        report["all"]["complete"].update(wins=38, losses=30)
        self.assertFalse(gates(report)["eligible"])
        report["all"]["complete"].update(wins=7, losses=0, delta=7)
        self.assertFalse(gates(report)["eligible"])
        report["all"]["complete"].update(wins=0, losses=0, delta=0)
        self.assertEqual(gates(report)["paired_p"], "1")
