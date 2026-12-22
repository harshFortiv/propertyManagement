from datetime import date


def score(property, preferences: dict) -> int:
    desired = preferences.get("possession")
    if not desired:
        return 100
    try:
        actual = date.fromisoformat(str(property.possession_date))
        target = date.fromisoformat(str(desired))
        if actual <= target:
            return 100
        months = (actual.year-target.year)*12 + actual.month-target.month
        return max(0, 100 - months*6)
    except (ValueError, TypeError):
        return 50
