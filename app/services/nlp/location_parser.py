import re

CITIES = ["Gurgaon", "Gurugram", "Mumbai", "Delhi", "Noida", "Bangalore", "Bengaluru",
          "Pune", "Hyderabad", "Chennai", "Kolkata", "Thane", "Navi Mumbai"]


def extract(text: str) -> dict[str, str | None]:
    result = {"location": None, "locality": None}
    known = next((city for city in CITIES if re.search(rf"\b{re.escape(city)}\b", text, re.I)), None)
    if known:
        result["location"] = "Bengaluru" if known.lower() == "bangalore" else known
    near = re.search(r"\b(?:near|around)\s+([A-Za-z][A-Za-z0-9 &.-]*?)(?=\b(?:in|near|with|and|for|my|budget|at)\b|[,.]|$)", text, re.I)
    if near:
        candidate = near.group(1).strip(" ,.")
        if candidate.lower() not in [x.lower() for x in CITIES]:
            result["locality"] = candidate
    in_city = re.search(r"\bin\s+(Gurgaon|Gurugram|Mumbai|Delhi|Noida|Bangalore|Bengaluru|Pune|Hyderabad|Chennai|Kolkata|Thane|Navi Mumbai)\b", text, re.I)
    if in_city and not result["location"]:
        result["location"] = in_city.group(1)
    if not result["location"] and result["locality"]:
        result["location"] = result["locality"]
    return result
