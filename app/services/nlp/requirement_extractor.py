import re
from .text_normalizer import normalize
from .currency_parser import extract_budgets
from .location_parser import extract as extract_location
from .amenity_parser import extract as extract_amenities
from .date_parser import extract as extract_date


PROPERTY_TYPES = ["Apartment", "Villa", "Penthouse", "Plot", "Independent House"]


class RequirementExtractor:
    def extract(self, text: str) -> dict:
        text = normalize(text)
        result = {}
        locations = extract_location(text)
        if locations["location"]:
            result["location"] = locations["location"]
        if locations["locality"]:
            result["locality"] = locations["locality"]
        bhk = re.search(r"\b(\d(?:\.\d)?)[-\s]?bhk\b|\b(\d+)\s*bed(?:room)?(?:s)?\b", text, re.I)
        if bhk:
            result["bhk"] = int(float(bhk.group(1) or bhk.group(2)))
        budgets = extract_budgets(text)
        if budgets["budget_min"] is not None:
            result["budget_min"] = int(budgets["budget_min"])
        if budgets["budget_max"] is not None:
            result["budget_max"] = int(budgets["budget_max"])
        area = re.search(r"(?:at least\s+)?(\d[\d,]*)\s*(?:sq(?:uare)?\.?\s*(?:ft|feet)|sqft|sft)", text, re.I)
        if area:
            result["min_area"] = int(area.group(1).replace(",", ""))
        for property_type in PROPERTY_TYPES:
            if re.search(rf"\b{re.escape(property_type)}\b", text, re.I):
                result["property_type"] = property_type
                break
        amenities = extract_amenities(text)
        if amenities:
            result["amenities"] = amenities
        possession = extract_date(text)
        if possession:
            result["possession"] = possession

        possible = {"location", "bhk", "budget_max", "min_area", "property_type", "amenities", "possession"}
        missing = sorted(field for field in possible if field not in result)
        confidence = round(sum(1 for field in result if field in possible) / max(len(possible), 1), 2)
        return {"success": True, "extracted_preferences": result, "missing_fields": missing, "confidence": confidence}
