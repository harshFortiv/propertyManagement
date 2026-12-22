import re


def normalize(text: str) -> str:
    text = re.sub(r"\s+", " ", (text or "").strip())
    text = text.replace("sq.ft", "sq ft").replace("sq-ft", "sq ft")
    return text
