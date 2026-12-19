"""Recognize bounded arithmetic in a spoken or typed local-chat request."""

import math
import re

from ultron.tools.calculator import safe_eval

_SMALL = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),
    range(20),
))
_TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
_SMALL_PATTERN = "|".join(_SMALL)
_ONES_PATTERN = "|".join(list(_SMALL)[1:10])
_TENS_PATTERN = "|".join(_TENS)
_PAIR = rf"(?:(?:{_TENS_PATTERN})(?:[ -](?:{_ONES_PATTERN}))?|{_SMALL_PATTERN})"
_HUNDREDS = rf"(?:(?:(?:a|{_ONES_PATTERN}) +)?hundred(?: +(?:and +)?{_PAIR})?|{_PAIR})"
_NUMBER = re.compile(
    rf"(?:(?:(?:a|{_HUNDREDS}) +)?thousand(?: +(?:and +)?{_HUNDREDS})?|{_HUNDREDS}|\d{{1,9}}(?:\.\d{{1,9}})?)\b"
)
_WORD_OPERATORS = re.compile(
    r"\b(added to|plus|subtract|minus|multipl(?:ied|y) by|times|divid(?:ed|e) by|over)\b"
)
_SIGNS = {
    "added to": "+", "plus": "+", "subtract": "-", "minus": "-",
    "multiplied by": "*", "multiply by": "*", "times": "*",
    "divided by": "/", "divide by": "/", "over": "/",
}
_PREFIX = re.compile(r"^(?:what(?:'s| is)|how much is|calculate|compute|evaluate)\s+")


def _number_value(label: str) -> str:
    if label[0].isdigit():
        return label
    thousands = group = 0
    for word in label.replace("-", " ").split():
        if word == "hundred":
            group = (group or 1) * 100
        elif word == "thousand":
            thousands = (group or 1) * 1000
            group = 0
        else:
            group += _SMALL.get(word, _TENS.get(word, 0))
    return str(thousands + group)


def calculate(text: str) -> str | None:
    """Use standard precedence. An explicit 'then' applies to the prior result."""
    if len(text) > 240:
        return None
    text = _PREFIX.sub("", text.lower().strip()).rstrip("?.! ")
    text = _WORD_OPERATORS.sub(lambda match: _SIGNS[match[0]], text)
    text = re.sub(r"\bnegative\b", "-", text)
    steps = re.split(r"\s*,?\s*\b(?:and then|then)\b\s*", text)
    expression = ""
    for step in steps:
        step = step.strip()
        if expression and not step.startswith(("+", "-", "*", "/")):
            return None
        step = re.sub(r"(?:,\s*(?:and\s+)?|\band\s+)(?=[+*/-])", " ", step)
        translated = _NUMBER.sub(lambda match: _number_value(match[0]), step)
        if not re.fullmatch(r"[0-9.\s()+*/-]+", translated) or re.search(r"\*\*|//", translated):
            return None
        if re.search(r"\d\s+\d", translated):
            return None
        expression = f"({expression}){translated}" if expression else translated
    if not re.search(r"\d\s*(?:\)\s*)?[+*/-]\s*[(-]?\s*\d", expression):
        return None
    try:
        result = safe_eval(expression.strip())
    except (ValueError, ArithmeticError):
        return None
    if not math.isfinite(result):
        return "You can't divide by zero."
    return f"The answer is {result:.12g}."
