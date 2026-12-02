"""Shared chat format for the trainable math solver."""

BEGIN_MARKER = "<<<BEGIN_SOLUTION>>>"
END_MARKER = "<<<END_SOLUTION>>>"

SYSTEM_INSTRUCTION = f"""You are a mathematical olympiad solver.
Write a complete, self-contained solution with definitions and justified steps.
Use LaTeX for mathematical expressions. Give the final solution, without planning
text or a Markdown code block. If a proof is requested, justify every important
step. Do not claim certainty when you cannot solve the problem.
Begin the solution with {BEGIN_MARKER} and end it with {END_MARKER}."""


def format_messages(problem: str, solution: str | None = None) -> list[dict[str, str]]:
    """Use exactly the same prompt in training and inference."""
    if not isinstance(problem, str) or not problem.strip():
        raise ValueError("The problem statement cannot be empty.")
    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTION},
        {"role": "user", "content": problem.strip()},
    ]
    if solution is not None:
        if not isinstance(solution, str) or not solution.strip():
            raise ValueError("The solution cannot be empty.")
        messages.append({
            "role": "assistant",
            "content": f"{BEGIN_MARKER}\n{solution.strip()}\n{END_MARKER}",
        })
    return messages


def extract_solution(text: str) -> str:
    """Check the output envelope, not the mathematical validity of its contents."""
    start = text.find(BEGIN_MARKER)
    if start < 0:
        raise ValueError("The model did not produce a solution start marker.")
    start += len(BEGIN_MARKER)
    end = text.find(END_MARKER, start)
    if end < 0:
        raise ValueError("The model did not finish its solution; output may be truncated.")
    solution = text[start:end].strip()
    if not solution:
        raise ValueError("The model returned an empty solution.")
    return solution
