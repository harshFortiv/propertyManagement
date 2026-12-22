def score(price: float, preferences: dict) -> int:
    low = float(preferences.get("budget_min") or 0)
    high = float(preferences.get("budget_max") or 0)
    if not low and not high:
        return 100
    price = float(price)
    if low and price < low:
        deviation = (low - price) / low
        return round(max(0, 100 * (1 - deviation)))
    if high and price > high:
        deviation = (price - high) / high
        if deviation <= .10:
            return round(100 - deviation * 500)
        return round(max(0, 100 - deviation * 250))
    return 100
