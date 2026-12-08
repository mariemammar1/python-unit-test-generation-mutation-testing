def calculate_total(price, quantity, discount=0):
    """Calculate total price after discount.

    Raises ValueError for negative price/quantity or discount outside 0..100.
    """
    if price < 0:
        raise ValueError("price must be non-negative")
    if quantity < 0:
        raise ValueError("quantity must be non-negative")
    if not 0 <= discount <= 100:
        raise ValueError("discount must be between 0 and 100")

    subtotal = price * quantity
    return subtotal * (1 - discount / 100)
