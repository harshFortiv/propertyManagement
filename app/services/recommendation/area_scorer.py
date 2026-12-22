def score(property, preferences: dict) -> int:
    minimum = int(preferences.get("min_area") or 0)
    if not minimum:
        return 100
    area = int(property.carpet_area)
    if area >= minimum:
        return 100
    return round(max(0, 100 * area / minimum))
