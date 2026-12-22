def explanations(property, preferences: dict, breakdown: dict) -> list[str]:
    reasons = []
    if breakdown["budget"] >= 95:
        reasons.append("Within your specified budget")
    if breakdown["location"] >= 95:
        reasons.append("Located in your preferred location")
    if breakdown["configuration"] >= 95:
        reasons.append("Matches your configuration requirement")
    if breakdown["area"] >= 95:
        reasons.append("Meets your minimum area requirement")
    requested = {str(x).lower() for x in (preferences.get("amenities") or [])}
    available = {str(x).lower() for x in property.amenity_list}
    if requested:
        reasons.append(f"Offers {len(requested & available)} of {len(requested)} requested amenities")
    if breakdown["possession"] >= 95 and preferences.get("possession"):
        reasons.append("Meets your possession timeline")
    return reasons or ["A general match for your preferences"]
