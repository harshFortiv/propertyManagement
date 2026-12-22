import re


def parse_indian_currency(text: str) -> list[float]:
    pattern = re.compile(
        r"(?P<number>\d+(?:\.\d+)?)\s*(?P<unit>crores?|cr|lakhs?|l|thousand|k)\b",
        re.IGNORECASE,
    )
    values = []
    factors = {"thousand": 1_000, "k": 1_000, "lakh": 100_000, "lakhs": 100_000,
               "l": 100_000, "crore": 10_000_000, "crores": 10_000_000, "cr": 10_000_000}
    for match in pattern.finditer(text):
        unit = match.group("unit").lower()
        values.append(float(match.group("number")) * factors[unit])
    return values


def extract_budgets(text: str) -> dict[str, float | None]:
    values = parse_indian_currency(text)
    if re.search(r"\b(?:between|from)\b", text, re.IGNORECASE) and len(values) >= 2:
        return {"budget_min": min(values), "budget_max": max(values)}
    low = re.search(r"(?:between\s+.+?\s+and\s+|from\s+)(.+)", text, re.IGNORECASE)
    if low:
        range_values = parse_indian_currency(low.group(1))
        if len(range_values) >= 2:
            return {"budget_min": min(range_values), "budget_max": max(range_values)}
    if re.search(r"\b(?:under|below|up to|maximum|max)\b", text, re.IGNORECASE) and values:
        return {"budget_max": values[0], "budget_min": None}
    if re.search(r"\b(?:above|at least|minimum|min)\b", text, re.IGNORECASE) and values:
        return {"budget_min": values[0], "budget_max": None}
    if len(values) >= 2:
        return {"budget_min": min(values), "budget_max": max(values)}
    if values:
        return {"budget_max": values[0], "budget_min": None}
    return {"budget_min": None, "budget_max": None}
