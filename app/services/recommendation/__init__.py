from .engine import RecommendationEngine

_engine = RecommendationEngine()


def recommend(properties, preferences: dict, limit: int = 10):
    return _engine.rank(properties, preferences, limit)


def score_property(prop, preferences: dict):
    result = recommend([prop], preferences, 1)
    if not result:
        return {"property": prop, "score": 0, "reasons": ["Inactive property"], "components": {}}
    item = result[0]
    reasons = item["reasons"]
    if prop.location.lower() == str(preferences.get("location") or "").lower():
        reasons = [f"Preferred location: {prop.location}"] + reasons
    return {"property": prop, "score": item["score"], "reasons": reasons,
            "components": {k: v / 100 for k, v in item["components"].items()}}


__all__ = ["RecommendationEngine", "recommend", "score_property"]
