def optimize_feed(current_weight, target_weight, days_left):
    """
    Simple feed optimization:
    Formula: required_food = (target - current) / days_left * factor
    """
    if days_left <= 0:
        return 0

    growth_needed = target_weight - current_weight
    daily_growth_required = growth_needed / days_left

    # Feed rule: 1g feed = 0.05g growth
    feed_factor = 20
    today_feed = daily_growth_required * feed_factor

    return round(today_feed, 2)
