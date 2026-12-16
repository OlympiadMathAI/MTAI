"""A two-choice policy for ranking complete candidate calculations."""

from mtai.calculator_tool import handle_request

INSTRUCTION = """Choose which expression answers the question. Identify the requested object, time and unit.
Use only the relevant facts. Reply with one uppercase letter, A or B. Do not explain."""
DEMOS = (
    ("The museum admitted 27 students on Friday and 32 on Saturday. It also admitted "
     "16 students on Thursday. How many students attended on Friday and Saturday?",
     "27+16", "27+32", "B"),
    ("There are 13 packets. Each contains 24 pins. Another shelf has 18 loose pins. "
     "How many pins are in the packets?", "24*13", "18*13", "A"),
    ("A cook holds 75 grams of salt in reserve. The cook divides 60 grams of salt "
     "equally across 5 pots. How many grams go into each pot?", "60/5", "75/5", "A"),
    ("One store has 42 bikes. Another store starts with 58 bikes and sells 17. "
     "How many bikes remain at the second store?", "42-17", "58-17", "B"),
)


def _question(problem, a, b):
    return f"{problem.strip()}\nA: {a}\nB: {b}\nAnswer:"


def messages(problem, a, b):
    if any(not isinstance(x, str) or not x.strip() for x in (problem, a, b)):
        raise ValueError("Expected a problem and two expressions")
    if a.strip() == b.strip() or any(
            handle_request(f"calc({x})")["status"] != "computed" for x in (a, b)):
        raise ValueError("Supply two different executable arithmetic expressions")
    chat = [{"role": "system", "content": INSTRUCTION}]
    for prompt, first, second, correct in DEMOS:
        chat.extend([{"role": "user", "content": _question(prompt, first, second)},
                     {"role": "assistant", "content": correct}])
    return chat + [{"role": "user", "content": _question(problem, a, b)}]


def choice(raw, eos):
    if type(eos) is not bool or not isinstance(raw, str):
        raise TypeError("Expected decoded text and a boolean stop flag")
    text = raw.strip()
    return text if eos and text in ("A", "B") else None


def reward(raw, label, eos):
    if label not in ("A", "B"):
        raise ValueError("Expected a single A/B key")
    return float(choice(raw, eos) == label)
