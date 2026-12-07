"""Shopping cart calculations and input validation."""

def calculate_subtotal(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def apply_coupon(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def calculate_total(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)
