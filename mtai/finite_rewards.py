"""A binary reward on raw numerical completions for the three finite task families."""

from mtai.finite_checks import check


def exact_reward(kind: str, params: tuple[int, ...], text: str, *, eos: bool) -> int:
    """Score only the model's own completed text, before any filtering or repair.

    The caller supplies the actual generation stop flag. An incomplete response
    can have a parseable prefix, so the checker verdict alone is insufficient.
    """
    if type(eos) is not bool:
        raise TypeError("Expected the generation stop flag")
    if not eos:
        return 0
    return int(check(kind, params, text)["verdict"] == "pass")
