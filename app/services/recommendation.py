"""Backward-compatible facade for the modular recommendation package."""
from app.services.recommendation.engine import RecommendationEngine

WEIGHTS = {"budget": .30, "location": .25, "bhk": .15, "area": .10,
           "property_type": .05, "amenities": .10, "possession": .05}


def score_property(prop, preferences: dict):
    result = RecommendationEngine().rank([prop], preferences, 1)
    if not result:
        return {"property": prop, "score": 0, "reasons": ["Inactive property"], "components": {}}
    item = result[0]
    components = {k: v / 100 for k, v in item["components"].items()}
    reasons = item["reasons"]
    if prop.location.lower() == str(preferences.get("location") or "").lower():
        reasons = [f"Preferred location: {prop.location}"] + reasons
    return {"property": prop, "score": item["score"], "reasons": reasons,
            "components": components}


def recommend(properties, preferences, limit=10):
    return RecommendationEngine().rank(properties, preferences, limit)
