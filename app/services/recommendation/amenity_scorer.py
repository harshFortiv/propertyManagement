def score(property, preferences: dict) -> int:
    requested = {str(x).strip().lower() for x in (preferences.get("amenities") or []) if str(x).strip()}
    if not requested:
        return 100
    available = {str(x).strip().lower() for x in property.amenity_list}
    return round(100 * len(requested & available) / len(requested))
