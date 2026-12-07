"""Shopping cart calculations and input validation."""
from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_x_calculate_subtotal__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_calculate_subtotal__mutmut)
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

def x_calculate_subtotal__mutmut_orig(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_1(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = None
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_2(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 1.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_3(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = None
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_4(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["XXpriceXX"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_5(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["PRICE"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_6(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = None
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_7(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["XXquantityXX"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_8(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["QUANTITY"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_9(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 and quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_10(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price <= 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_11(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 1 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_12(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity <= 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_13(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 1:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_14(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError(None)
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_15(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("XXprice and quantity must be non-negativeXX")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_16(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("PRICE AND QUANTITY MUST BE NON-NEGATIVE")
        subtotal += price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_17(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal = price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_18(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal -= price * quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_19(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price / quantity
    return round(subtotal, 2)

def x_calculate_subtotal__mutmut_20(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(None, 2)

def x_calculate_subtotal__mutmut_21(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, None)

def x_calculate_subtotal__mutmut_22(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(2)

def x_calculate_subtotal__mutmut_23(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, )

def x_calculate_subtotal__mutmut_24(items):
    """Items are dictionaries containing price and quantity."""
    subtotal = 0.0
    for item in items:
        price = item["price"]
        quantity = item["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError("price and quantity must be non-negative")
        subtotal += price * quantity
    return round(subtotal, 3)

mutants_x_calculate_subtotal__mutmut['_mutmut_orig'] = x_calculate_subtotal__mutmut_orig # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_1'] = x_calculate_subtotal__mutmut_1 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_2'] = x_calculate_subtotal__mutmut_2 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_3'] = x_calculate_subtotal__mutmut_3 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_4'] = x_calculate_subtotal__mutmut_4 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_5'] = x_calculate_subtotal__mutmut_5 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_6'] = x_calculate_subtotal__mutmut_6 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_7'] = x_calculate_subtotal__mutmut_7 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_8'] = x_calculate_subtotal__mutmut_8 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_9'] = x_calculate_subtotal__mutmut_9 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_10'] = x_calculate_subtotal__mutmut_10 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_11'] = x_calculate_subtotal__mutmut_11 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_12'] = x_calculate_subtotal__mutmut_12 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_13'] = x_calculate_subtotal__mutmut_13 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_14'] = x_calculate_subtotal__mutmut_14 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_15'] = x_calculate_subtotal__mutmut_15 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_16'] = x_calculate_subtotal__mutmut_16 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_17'] = x_calculate_subtotal__mutmut_17 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_18'] = x_calculate_subtotal__mutmut_18 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_19'] = x_calculate_subtotal__mutmut_19 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_20'] = x_calculate_subtotal__mutmut_20 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_21'] = x_calculate_subtotal__mutmut_21 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_22'] = x_calculate_subtotal__mutmut_22 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_23'] = x_calculate_subtotal__mutmut_23 # type: ignore # mutmut generated
mutants_x_calculate_subtotal__mutmut['x_calculate_subtotal__mutmut_24'] = x_calculate_subtotal__mutmut_24 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_apply_coupon__mutmut)
def apply_coupon(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_orig(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_1(subtotal, coupon_percent):
    if subtotal <= 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_2(subtotal, coupon_percent):
    if subtotal < 1:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_3(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError(None)
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_4(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("XXsubtotal must be non-negativeXX")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_5(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("SUBTOTAL MUST BE NON-NEGATIVE")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_6(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 and coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_7(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent <= 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_8(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 1 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_9(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent >= 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_10(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 101:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_11(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError(None)
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_12(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("XXcoupon must be between 0 and 100XX")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_13(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("COUPON MUST BE BETWEEN 0 AND 100")
    return round(subtotal * (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_14(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(None, 2)

def x_apply_coupon__mutmut_15(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), None)

def x_apply_coupon__mutmut_16(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(2)

def x_apply_coupon__mutmut_17(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), )

def x_apply_coupon__mutmut_18(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal / (1 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_19(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 + coupon_percent / 100), 2)

def x_apply_coupon__mutmut_20(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (2 - coupon_percent / 100), 2)

def x_apply_coupon__mutmut_21(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent * 100), 2)

def x_apply_coupon__mutmut_22(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 101), 2)

def x_apply_coupon__mutmut_23(subtotal, coupon_percent):
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if coupon_percent < 0 or coupon_percent > 100:
        raise ValueError("coupon must be between 0 and 100")
    return round(subtotal * (1 - coupon_percent / 100), 3)

mutants_x_apply_coupon__mutmut['_mutmut_orig'] = x_apply_coupon__mutmut_orig # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_1'] = x_apply_coupon__mutmut_1 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_2'] = x_apply_coupon__mutmut_2 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_3'] = x_apply_coupon__mutmut_3 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_4'] = x_apply_coupon__mutmut_4 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_5'] = x_apply_coupon__mutmut_5 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_6'] = x_apply_coupon__mutmut_6 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_7'] = x_apply_coupon__mutmut_7 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_8'] = x_apply_coupon__mutmut_8 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_9'] = x_apply_coupon__mutmut_9 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_10'] = x_apply_coupon__mutmut_10 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_11'] = x_apply_coupon__mutmut_11 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_12'] = x_apply_coupon__mutmut_12 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_13'] = x_apply_coupon__mutmut_13 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_14'] = x_apply_coupon__mutmut_14 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_15'] = x_apply_coupon__mutmut_15 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_16'] = x_apply_coupon__mutmut_16 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_17'] = x_apply_coupon__mutmut_17 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_18'] = x_apply_coupon__mutmut_18 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_19'] = x_apply_coupon__mutmut_19 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_20'] = x_apply_coupon__mutmut_20 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_21'] = x_apply_coupon__mutmut_21 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_22'] = x_apply_coupon__mutmut_22 # type: ignore # mutmut generated
mutants_x_apply_coupon__mutmut['x_apply_coupon__mutmut_23'] = x_apply_coupon__mutmut_23 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_calculate_total__mutmut)
def calculate_total(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_orig(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_1(subtotal, tax_percent, shipping):
    if subtotal < 0 and shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_2(subtotal, tax_percent, shipping):
    if subtotal <= 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_3(subtotal, tax_percent, shipping):
    if subtotal < 1 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_4(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping <= 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_5(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 1:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_6(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError(None)
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_7(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("XXamounts must be non-negativeXX")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_8(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("AMOUNTS MUST BE NON-NEGATIVE")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_9(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_10(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 1 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_11(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 < tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_12(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent < 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_13(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 101:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_14(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError(None)
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_15(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("XXtax must be between 0 and 100XX")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_16(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("TAX MUST BE BETWEEN 0 AND 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_17(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(None, 2)

def x_calculate_total__mutmut_18(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, None)

def x_calculate_total__mutmut_19(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(2)

def x_calculate_total__mutmut_20(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, )

def x_calculate_total__mutmut_21(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) - shipping, 2)

def x_calculate_total__mutmut_22(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal / (1 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_23(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 - tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_24(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (2 + tax_percent / 100) + shipping, 2)

def x_calculate_total__mutmut_25(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent * 100) + shipping, 2)

def x_calculate_total__mutmut_26(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 101) + shipping, 2)

def x_calculate_total__mutmut_27(subtotal, tax_percent, shipping):
    if subtotal < 0 or shipping < 0:
        raise ValueError("amounts must be non-negative")
    if not 0 <= tax_percent <= 100:
        raise ValueError("tax must be between 0 and 100")
    return round(subtotal * (1 + tax_percent / 100) + shipping, 3)

mutants_x_calculate_total__mutmut['_mutmut_orig'] = x_calculate_total__mutmut_orig # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_1'] = x_calculate_total__mutmut_1 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_2'] = x_calculate_total__mutmut_2 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_3'] = x_calculate_total__mutmut_3 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_4'] = x_calculate_total__mutmut_4 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_5'] = x_calculate_total__mutmut_5 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_6'] = x_calculate_total__mutmut_6 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_7'] = x_calculate_total__mutmut_7 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_8'] = x_calculate_total__mutmut_8 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_9'] = x_calculate_total__mutmut_9 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_10'] = x_calculate_total__mutmut_10 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_11'] = x_calculate_total__mutmut_11 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_12'] = x_calculate_total__mutmut_12 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_13'] = x_calculate_total__mutmut_13 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_14'] = x_calculate_total__mutmut_14 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_15'] = x_calculate_total__mutmut_15 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_16'] = x_calculate_total__mutmut_16 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_17'] = x_calculate_total__mutmut_17 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_18'] = x_calculate_total__mutmut_18 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_19'] = x_calculate_total__mutmut_19 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_20'] = x_calculate_total__mutmut_20 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_21'] = x_calculate_total__mutmut_21 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_22'] = x_calculate_total__mutmut_22 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_23'] = x_calculate_total__mutmut_23 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_24'] = x_calculate_total__mutmut_24 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_25'] = x_calculate_total__mutmut_25 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_26'] = x_calculate_total__mutmut_26 # type: ignore # mutmut generated
mutants_x_calculate_total__mutmut['x_calculate_total__mutmut_27'] = x_calculate_total__mutmut_27 # type: ignore # mutmut generated
