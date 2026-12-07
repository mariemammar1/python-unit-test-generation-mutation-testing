import pytest
from subject.discount import apply_discount, is_eligible_for_free_shipping, calculate_tax, final_price
from datetime import date

def test_apply_discount_valid():
    price = 100
    discount = 20
    result = apply_discount(price, discount)
    assert result == 80

def test_apply_discount_negative_price():
    price = -10
    discount = 20
    with pytest.raises(ValueError):
        apply_discount(price, discount)

def test_apply_discount_invalid_discount():
    price = 100
    discount = 120
    with pytest.raises(ValueError):
        apply_discount(price, discount)

def test_is_eligible_for_free_shipping_eligible():
    total = 60
    assert is_eligible_for_free_shipping(total)

def test_is_eligible_for_free_shipping_ineligible():
    total = 40
    assert not is_eligible_for_free_shipping(total)

def test_calculate_tax_valid():
    price = 100
    tax_rate = 10
    result = calculate_tax(price, tax_rate)
    assert result == 10

def test_calculate_tax_negative_price():
    price = -10
    tax_rate = 10
    with pytest.raises(ValueError):
        calculate_tax(price, tax_rate)

def test_calculate_tax_negative_tax_rate():
    price = 100
    tax_rate = -10
    with pytest.raises(ValueError):
        calculate_tax(price, tax_rate)

def test_final_price_valid():
    price = 100
    discount = 20
    tax_rate = 10
    result = final_price(price, discount, tax_rate)
    assert pytest.approx(result, 0.01) == 88.0

def test_final_price_negative_price():
    price = -10
    discount = 20
    tax_rate = 10
    with pytest.raises(ValueError):
        final_price(price, discount, tax_rate)

def test_final_price_invalid_discount():
    price = 100
    discount = 120
    tax_rate = 10
    with pytest.raises(ValueError):
        final_price(price, discount, tax_rate)

def test_final_price_negative_tax_rate():
    price = 100
    discount = 20
    tax_rate = -10
    with pytest.raises(ValueError):
        final_price(price, discount, tax_rate)

def test_apply_discount__mutmut_1():
    price = -1
    discount = 20
    with pytest.raises(ValueError):
        apply_discount(price, discount)

def test_apply_discount__mutmut_2():
    price = 0
    discount = 20
    assert apply_discount(price, discount) == 0

def test_apply_discount__mutmut_3():
    price = 1
    discount = 20
    assert apply_discount(price, discount) == price * 0.8

def test_apply_discount__mutmut_8():
    price = 100
    discount = -1
    with pytest.raises(ValueError):
        apply_discount(price, discount)

def test_apply_discount__mutmut_9():
    price = 100
    discount = 0
    assert apply_discount(price, discount) == price

def test_is_eligible_for_free_shipping__mutmut_1():
    total = 50
    assert is_eligible_for_free_shipping(total)

def test_is_eligible_for_free_shipping__mutmut_2():
    total = 49
    assert not is_eligible_for_free_shipping(total)

def test_x_apply_discount__mutmut_10():
    price = 100
    discount = 100
    result = apply_discount(price, discount)
    assert result == 0

def test_x_final_price__mutmut_12():
    price = 100
    discount = 20
    tax_rate = 10
    result = final_price(price, discount, tax_rate)
    assert round(result, 2) == round((100 * (1 - 20 / 100)) + ((100 * (1 - 20 / 100)) * 10 / 100), 2)

def test_calculate_tax_zero_tax_rate():
    price = 100
    tax_rate = 0
    result = calculate_tax(price, tax_rate)
    assert result == 0

def test_apply_discount_invalid_discount_boundary():
    price = 100
    discount = 101
    with pytest.raises(ValueError):
        apply_discount(price, discount)
