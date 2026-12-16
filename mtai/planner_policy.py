"""Prompt and strict parsing for the optional calculator selection experiment."""

import re

from mtai.calculator_tool import request_messages
from mtai.quantity_reward import score_request

POLICIES = ("original", "planned")
INSTRUCTION = """Plan one calculation for the question. Return exactly three short lines.
Target: the quantity asked for
Use: justify which inputs count, excluding unrelated facts
calc(expression)
Use the stated numbers and + - * / only. Keep the expression unevaluated.
Reply only SKIP when arithmetic does not help."""

DEMOS = (
    ("A tailor used 26 meters of silk and 17 meters of linen. There are 13 spare buttons. "
     "How many meters of fabric were used?",
     "Target: meters of fabric used\nUse: silk and linen are fabrics, buttons are not\ncalc(26+17)"),
    ("The café stocks 28 plates. It had 79 cups and sold 34. How many cups remain?",
     "Target: cups left\nUse: initial cups minus cups sold, excluding plates\ncalc(79-34)"),
    ("Each of 18 racks holds 41 jars. There are 7 empty bins. How many jars are on the racks?",
     "Target: jars on racks\nUse: racks times jars per rack, ignoring bins\ncalc(18*41)"),
    ("The club also owns 22 books. It splits 225 cards equally among 15 people. How many cards per person?",
     "Target: cards per person\nUse: total cards divided by people, not books\ncalc(225/15)"),
    ("Prove that the sum of two odd numbers is even.", "SKIP"),
)


def messages(problem, policy):
    if policy == "original":
        return request_messages(problem)
    if policy != "planned":
        raise ValueError("Unknown calculator policy")
    chat = [{"role": "system", "content": INSTRUCTION}]
    for q, a in DEMOS:
        chat.extend(({"role": "user", "content": q}, {"role": "assistant", "content": a}))
    return chat + [{"role": "user", "content": problem.strip()}]


def extract(raw, policy):
    """Return a calculator request only when the complete outer format matches."""
    if policy not in POLICIES:
        raise ValueError("Unknown calculator policy")
    text = raw.strip()
    if policy == "original" or text == "SKIP":
        return text
    lines = text.splitlines()
    if len(lines) != 3:
        return ""
    for label, line in zip(("Target", "Use"), lines[:2]):
        if not re.fullmatch(label + r":\s*\S.*", line.strip()) or "calc(" in line:
            return ""
    return lines[2].strip() if re.fullmatch(r"calc\(.+\)", lines[2].strip()) else ""


def reward(case, raw, *, eos, policy):
    """Grade the expression. The explanation's mathematical quality is scored separately."""
    return score_request(case, extract(raw, policy), eos=eos)


def choose(scores):
    """Select on validation only. Prefer the existing prompt in a tie."""
    return "planned" if scores["planned"] > scores["original"] else "original"
