from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_x_apply_discount__mutmut: MutantDict = {}  # type: ignore # mutmut generated
@_mutmut_mutated(mutants_x_apply_discount__mutmut)
def apply_discount(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_orig(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_1(price, discount):

    if price <= 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_2(price, discount):

    if price < 1:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_3(price, discount):

    if price < 0:

        raise ValueError(None)

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_4(price, discount):

    if price < 0:

        raise ValueError("XXPrice cannot be negativeXX")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_5(price, discount):

    if price < 0:

        raise ValueError("price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_6(price, discount):

    if price < 0:

        raise ValueError("PRICE CANNOT BE NEGATIVE")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_7(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 and discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_8(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount <= 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_9(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 1 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_10(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount >= 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_11(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 101:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_12(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError(None)

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_13(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("XXInvalid discountXX")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_14(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("invalid discount")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_15(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("INVALID DISCOUNT")

    return price * (1 - discount / 100)
def x_apply_discount__mutmut_16(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price / (1 - discount / 100)
def x_apply_discount__mutmut_17(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 + discount / 100)
def x_apply_discount__mutmut_18(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (2 - discount / 100)
def x_apply_discount__mutmut_19(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount * 100)
def x_apply_discount__mutmut_20(price, discount):

    if price < 0:

        raise ValueError("Price cannot be negative")

    if discount < 0 or discount > 100:

        raise ValueError("Invalid discount")

    return price * (1 - discount / 101)

mutants_x_apply_discount__mutmut['_mutmut_orig'] = x_apply_discount__mutmut_orig # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_1'] = x_apply_discount__mutmut_1 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_2'] = x_apply_discount__mutmut_2 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_3'] = x_apply_discount__mutmut_3 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_4'] = x_apply_discount__mutmut_4 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_5'] = x_apply_discount__mutmut_5 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_6'] = x_apply_discount__mutmut_6 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_7'] = x_apply_discount__mutmut_7 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_8'] = x_apply_discount__mutmut_8 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_9'] = x_apply_discount__mutmut_9 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_10'] = x_apply_discount__mutmut_10 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_11'] = x_apply_discount__mutmut_11 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_12'] = x_apply_discount__mutmut_12 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_13'] = x_apply_discount__mutmut_13 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_14'] = x_apply_discount__mutmut_14 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_15'] = x_apply_discount__mutmut_15 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_16'] = x_apply_discount__mutmut_16 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_17'] = x_apply_discount__mutmut_17 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_18'] = x_apply_discount__mutmut_18 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_19'] = x_apply_discount__mutmut_19 # type: ignore # mutmut generated
mutants_x_apply_discount__mutmut['x_apply_discount__mutmut_20'] = x_apply_discount__mutmut_20 # type: ignore # mutmut generated
mutants_x_is_eligible_for_free_shipping__mutmut: MutantDict = {}  # type: ignore # mutmut generated





@_mutmut_mutated(mutants_x_is_eligible_for_free_shipping__mutmut)
def is_eligible_for_free_shipping(total):

    return total >= 50





def x_is_eligible_for_free_shipping__mutmut_orig(total):

    return total >= 50





def x_is_eligible_for_free_shipping__mutmut_1(total):

    return total > 50





def x_is_eligible_for_free_shipping__mutmut_2(total):

    return total >= 51

mutants_x_is_eligible_for_free_shipping__mutmut['_mutmut_orig'] = x_is_eligible_for_free_shipping__mutmut_orig # type: ignore # mutmut generated
mutants_x_is_eligible_for_free_shipping__mutmut['x_is_eligible_for_free_shipping__mutmut_1'] = x_is_eligible_for_free_shipping__mutmut_1 # type: ignore # mutmut generated
mutants_x_is_eligible_for_free_shipping__mutmut['x_is_eligible_for_free_shipping__mutmut_2'] = x_is_eligible_for_free_shipping__mutmut_2 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut: MutantDict = {}  # type: ignore # mutmut generated





@_mutmut_mutated(mutants_x_calculate_tax__mutmut)
def calculate_tax(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_orig(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_1(price, tax_rate):

    if price < 0 and tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_2(price, tax_rate):

    if price <= 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_3(price, tax_rate):

    if price < 1 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_4(price, tax_rate):

    if price < 0 or tax_rate <= 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_5(price, tax_rate):

    if price < 0 or tax_rate < 1:

        raise ValueError("Invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_6(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError(None)

    return price * tax_rate / 100





def x_calculate_tax__mutmut_7(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("XXInvalid valuesXX")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_8(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("invalid values")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_9(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("INVALID VALUES")

    return price * tax_rate / 100





def x_calculate_tax__mutmut_10(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate * 100





def x_calculate_tax__mutmut_11(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price / tax_rate / 100





def x_calculate_tax__mutmut_12(price, tax_rate):

    if price < 0 or tax_rate < 0:

        raise ValueError("Invalid values")

    return price * tax_rate / 101

mutants_x_calculate_tax__mutmut['_mutmut_orig'] = x_calculate_tax__mutmut_orig # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_1'] = x_calculate_tax__mutmut_1 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_2'] = x_calculate_tax__mutmut_2 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_3'] = x_calculate_tax__mutmut_3 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_4'] = x_calculate_tax__mutmut_4 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_5'] = x_calculate_tax__mutmut_5 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_6'] = x_calculate_tax__mutmut_6 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_7'] = x_calculate_tax__mutmut_7 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_8'] = x_calculate_tax__mutmut_8 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_9'] = x_calculate_tax__mutmut_9 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_10'] = x_calculate_tax__mutmut_10 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_11'] = x_calculate_tax__mutmut_11 # type: ignore # mutmut generated
mutants_x_calculate_tax__mutmut['x_calculate_tax__mutmut_12'] = x_calculate_tax__mutmut_12 # type: ignore # mutmut generated
mutants_x_final_price__mutmut: MutantDict = {}  # type: ignore # mutmut generated





@_mutmut_mutated(mutants_x_final_price__mutmut)
def final_price(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_orig(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_1(price, discount, tax_rate):

    discounted = None

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_2(price, discount, tax_rate):

    discounted = apply_discount(None, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_3(price, discount, tax_rate):

    discounted = apply_discount(price, None)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_4(price, discount, tax_rate):

    discounted = apply_discount(discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_5(price, discount, tax_rate):

    discounted = apply_discount(price, )

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_6(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = None

    return round(discounted + tax, 2)





def x_final_price__mutmut_7(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(None, tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_8(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, None)

    return round(discounted + tax, 2)





def x_final_price__mutmut_9(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(tax_rate)

    return round(discounted + tax, 2)





def x_final_price__mutmut_10(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, )

    return round(discounted + tax, 2)





def x_final_price__mutmut_11(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(None, 2)





def x_final_price__mutmut_12(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, None)





def x_final_price__mutmut_13(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(2)





def x_final_price__mutmut_14(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, )





def x_final_price__mutmut_15(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted - tax, 2)





def x_final_price__mutmut_16(price, discount, tax_rate):

    discounted = apply_discount(price, discount)

    tax = calculate_tax(discounted, tax_rate)

    return round(discounted + tax, 3)

mutants_x_final_price__mutmut['_mutmut_orig'] = x_final_price__mutmut_orig # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_1'] = x_final_price__mutmut_1 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_2'] = x_final_price__mutmut_2 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_3'] = x_final_price__mutmut_3 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_4'] = x_final_price__mutmut_4 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_5'] = x_final_price__mutmut_5 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_6'] = x_final_price__mutmut_6 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_7'] = x_final_price__mutmut_7 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_8'] = x_final_price__mutmut_8 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_9'] = x_final_price__mutmut_9 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_10'] = x_final_price__mutmut_10 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_11'] = x_final_price__mutmut_11 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_12'] = x_final_price__mutmut_12 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_13'] = x_final_price__mutmut_13 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_14'] = x_final_price__mutmut_14 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_15'] = x_final_price__mutmut_15 # type: ignore # mutmut generated
mutants_x_final_price__mutmut['x_final_price__mutmut_16'] = x_final_price__mutmut_16 # type: ignore # mutmut generated