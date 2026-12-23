"""Post-generation diagnostic for a checked expression on a matched numerical variant.

Never supply the keys, alternate inputs or this diagnostic to generation.
A match at two points does not certify a formula or a proof.
"""
import re

from .calculator_tool import handle_request


def review_transfer(expression: str, substitutions: dict[int, int], *,
                    expected: int, alternate_expected: int) -> dict:
    """Substitute whole integer literals simultaneously, leaving other constants fixed.

    Callers provide a one-to-one mapping of distinct positive problem inputs.
    Only originally correct expressions are candidates for this check. Folded
    constants can obscure a correct method, so keep inconclusive cases separate.
    """
    if type(expected) is not int or type(alternate_expected) is not int or expected == alternate_expected:
        raise ValueError("Expected two distinct integer targets")
    if (not substitutions or
            any(type(x) is not int or not 0 < x <= 999_999_999
                for pair in substitutions.items() for x in pair) or
            len(set(substitutions.values())) != len(substitutions) or
            any(a == b for a, b in substitutions.items())):
        raise ValueError("Expected distinct positive input values that change one-to-one")
    if (not isinstance(expression, str) or len(expression) > 512
            or not re.fullmatch(r"[0-9()+*/ \t-]+", expression)):
        return {"status": "invalid_expression"}
    original = handle_request("calc(" + expression + ")")
    if original["status"] != "computed":
        return {"status": "invalid_expression"}
    if original["value"] != str(expected):
        return {"status": "source_mismatch"}
    replacements = {str(k): str(v) for k, v in substitutions.items()}
    shifted = re.sub(r"[0-9]+", lambda m: replacements.get(m[0], m[0]), expression)
    if shifted == expression:
        return {"status": "no_matching_literal"}
    result = handle_request("calc(" + shifted + ")")
    value = result.get("value")
    if result["status"] != "computed":
        status = "undefined_after_substitution"
    else:
        status = "matched" if value == str(alternate_expected) else "different_value"
    return {"status": status, "expression": shifted, "value": value}
