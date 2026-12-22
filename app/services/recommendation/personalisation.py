def apply_feedback_adjustment(preferences: dict, feedback_rows: list) -> dict:
    adjusted = dict(preferences)
    liked_types = [f.property_type for f in feedback_rows if getattr(f, "status", "") == "interested" and getattr(f, "property_type", None)]
    if liked_types and not adjusted.get("property_type"):
        adjusted["property_type"] = liked_types[-1]
    return adjusted
