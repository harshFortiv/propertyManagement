from .budget_scorer import score as budget_score
from .location_scorer import score as location_score
from .configuration_scorer import score as configuration_score
from .area_scorer import score as area_score
from .amenity_scorer import score as amenity_score
from .possession_scorer import score as possession_score
from .explanation_generator import explanations

DEFAULT_WEIGHTS = {"budget": 25, "location": 25, "configuration": 15,
                   "area": 10, "amenities": 15, "possession": 10}


class RecommendationEngine:
    def __init__(self, weights: dict | None = None):
        self.weights = weights or DEFAULT_WEIGHTS.copy()
        if set(self.weights) != set(DEFAULT_WEIGHTS) or any(v < 0 for v in self.weights.values()):
            raise ValueError("Weights must include all ranking components and non-negative values")
        total = sum(self.weights.values())
        if abs(total - 100) > .001:
            raise ValueError("Weights must sum to 100")

    def rank(self, properties, preferences: dict, limit: int = 10):
        ranked = []
        for prop in properties:
            if str(prop.status).lower() != "active":
                continue
            breakdown = {
                "budget": budget_score(prop.price, preferences),
                "location": location_score(prop, preferences),
                "configuration": configuration_score(prop, preferences),
                "area": area_score(prop, preferences),
                "amenities": amenity_score(prop, preferences),
                "possession": possession_score(prop, preferences),
            }
            final = round(sum(breakdown[k] * self.weights[k] for k in breakdown) / 100, 1)
            ranked.append({"property": prop, "score": final, "reasons": explanations(prop, preferences, breakdown),
                           "components": breakdown, "ranking_breakdown": breakdown})
        return sorted(ranked, key=lambda item: item["score"], reverse=True)[:limit]
