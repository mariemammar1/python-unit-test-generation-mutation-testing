def apply_discount(price, discount):
    if price < 0:
        raise ValueError("Price cannot be negative")
    if discount < 0 or discount > 100:
        raise ValueError("Invalid discount")
    return price * (1 - discount / 100)


def is_eligible_for_free_shipping(total):
    return total >= 50


def calculate_tax(price, tax_rate):
    if price < 0 or tax_rate < 0:
        raise ValueError("Invalid values")
    return price * tax_rate / 100


def final_price(price, discount, tax_rate):
    discounted = apply_discount(price, discount)
    tax = calculate_tax(discounted, tax_rate)
    return round(discounted + tax, 2)