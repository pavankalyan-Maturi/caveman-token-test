"""Pull the final number out of a model answer and compare it with the gold answer."""
import re

_ANSWER_LINE = re.compile(r"answer\s*[:=]\s*\$?\s*(-?[\d,]*\.?\d+)", re.IGNORECASE)
_ANY_NUMBER = re.compile(r"-?[\d,]*\.?\d+")


def extract_number(text: str) -> str | None:
    """Prefer an 'Answer: N' line; otherwise fall back to the last number in the text."""
    matches = _ANSWER_LINE.findall(text or "")
    if matches:
        raw = matches[-1]
    else:
        nums = _ANY_NUMBER.findall(text or "")
        if not nums:
            return None
        raw = nums[-1]
    raw = raw.replace(",", "")
    try:
        value = float(raw)
    except ValueError:
        return None
    return str(int(value)) if value.is_integer() else str(value)


def is_correct(text: str, gold: str) -> bool:
    got = extract_number(text)
    if got is None:
        return False
    try:
        return abs(float(got) - float(gold)) < 1e-6
    except ValueError:
        return False
