import re
from datetime import date


def extract(text: str) -> str | None:
    iso = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    if iso:
        try:
            date.fromisoformat(iso.group(1))
            return iso.group(1)
        except ValueError:
            pass
    before = re.search(r"\b(?:before|by|possession before|possession by)\s+(?:([A-Za-z]+)\s+)?(20\d{2})\b", text, re.I)
    if before:
        month_name = before.group(1)
        year = int(before.group(2))
        months = {"january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
                  "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12}
        month = months.get((month_name or "").lower(), 12)
        if month == 12:
            return f"{year}-12-31"
        import calendar
        return f"{year}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    only_year = re.search(r"\b(?:before|by)\s+(20\d{2})\b", text, re.I)
    if only_year:
        return f"{int(only_year.group(1))}-12-31"
    return None
