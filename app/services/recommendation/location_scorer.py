def score(property, preferences: dict) -> int:
    wanted = str(preferences.get("locality") or preferences.get("location") or "").lower().strip()
    if not wanted:
        return 100
    actual = str(property.location or "").lower()
    if wanted in actual or actual in wanted:
        return 100
    wanted_city = str(preferences.get("location") or "").lower()
    if wanted_city and wanted_city in actual:
        return 75
    wanted_tokens = set(wanted.split())
    actual_tokens = set(actual.replace(",", " ").split())
    return 70 if wanted_tokens & actual_tokens else 0
