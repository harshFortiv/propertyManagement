import re

AMENITIES = {
    "Parking": ["parking", "car park", "covered parking"],
    "Gym": ["gym", "fitness center", "fitness centre"],
    "Swimming Pool": ["swimming pool", "pool"],
    "Clubhouse": ["clubhouse", "club house"],
    "Lift": ["lift", "elevator"],
    "Security": ["security", "gated security"],
    "Power Backup": ["power backup", "generator"],
}


def extract(text: str) -> list[str]:
    found = []
    low = text.lower()
    for canonical, aliases in AMENITIES.items():
        if any(re.search(rf"\b{re.escape(alias)}\b", low) for alias in aliases):
            found.append(canonical)
    return found
