def score(property, preferences: dict) -> int:
    parts = []
    bhk = preferences.get("bhk")
    if bhk:
        parts.append(100 if int(property.bhk) == int(bhk) else max(0, 100 - abs(int(property.bhk)-int(bhk))*50))
    wanted_type = str(preferences.get("property_type") or "").lower()
    if wanted_type:
        parts.append(100 if wanted_type in str(property.property_type).lower() else 0)
    return round(sum(parts) / len(parts)) if parts else 100
