# backend/utils/helpers.py

def estimate_harvest_date(current_weight: float, target_weight: float, daily_growth: float) -> int:
    """
    Estimate days needed to reach target_weight from current_weight
    given daily_growth (all in grams).
    Returns an integer number of days. If already above target, returns 0.
    """
    if daily_growth <= 0:
        # cannot estimate, avoid division by zero
        return 0

    remaining = max(0.0, target_weight - current_weight)
    days = remaining / daily_growth
    return int(days) if days.is_integer() else int(days) + 1


def cost_per_kg(feed_price: float, food_amount: float, growth: float) -> float:
    """
    Estimate cost per kg of fish produced.

    feed_price: price per kg of feed (e.g. INR/kg)
    food_amount: grams of feed given
    growth: grams of weight gained

    cost_per_kg = (feed_cost_for_that_growth) / (fish_weight_gain_kg)
    """
    if growth <= 0:
        return 0.0

    feed_cost = (food_amount / 1000.0) * feed_price          # cost for today's feed
    gain_kg = growth / 1000.0
    return feed_cost / gain_kg


def stock_tracker(current_stock: float, used_today: float) -> float:
    """
    Simple feed stock tracker.

    current_stock: kg of feed available at start of day
    used_today: kg fed today

    Returns remaining stock (never below 0).
    """
    remaining = current_stock - used_today
    return remaining if remaining > 0 else 0.0

