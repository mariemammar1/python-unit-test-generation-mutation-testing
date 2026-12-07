import pytest

from subject.shopping_cart import calculate_subtotal, apply_coupon, calculate_total

from datetime import date

def test_calculate_subtotal_empty_list():
    items = []
    assert calculate_subtotal(items) == 0.0

def test_calculate_subtotal_single_item():
    items = [{"price": 10.99, "quantity": 1}]
    assert calculate_subtotal(items) == 10.99

def test_calculate_subtotal_multiple_items():
    items = [{"price": 5.99, "quantity": 2}, {"price": 3.99, "quantity": 1}]
    assert calculate_subtotal(items) == (5.99*2 + 3.99)

def test_calculate_subtotal_invalid_price():
    items = [{"price": -5.99, "quantity": 1}]
    with pytest.raises(ValueError):
        calculate_subtotal(items)

def test_calculate_subtotal_invalid_quantity():
    items = [{"price": 5.99, "quantity": -1}]
    with pytest.raises(ValueError):
        calculate_subtotal(items)

def test_apply_coupon_zero_subtotal():
    subtotal = 0.0
    coupon_percent = 50
    assert apply_coupon(subtotal, coupon_percent) == 0.0

def test_apply_coupon_full_discount():
    subtotal = 10.99
    coupon_percent = 100
    assert apply_coupon(subtotal, coupon_percent) == 0.0

def test_apply_coupon_partial_discount():
    subtotal = 10.99
    coupon_percent = 25
    assert apply_coupon(subtotal, coupon_percent) == pytest.approx(8.24)

def test_apply_coupon_invalid_subtotal():
    subtotal = -10.99
    coupon_percent = 25
    with pytest.raises(ValueError):
        apply_coupon(subtotal, coupon_percent)

def test_apply_coupon_invalid_coupon():
    subtotal = 10.99
    coupon_percent = -25
    with pytest.raises(ValueError):
        apply_coupon(subtotal, coupon_percent)

def test_apply_coupon_coupon_out_of_range():
    subtotal = 10.99
    coupon_percent = 125
    with pytest.raises(ValueError):
        apply_coupon(subtotal, coupon_percent)

def test_calculate_total_zero_subtotal():
    subtotal = 0.0
    tax_percent = 8
    shipping = 5.99
    assert calculate_total(subtotal, tax_percent, shipping) == 5.99

def test_calculate_total_full_tax():
    subtotal = 10.99
    tax_percent = 100
    shipping = 5.99
    assert calculate_total(subtotal, tax_percent, shipping) == pytest.approx(27.97)

def test_calculate_total_partial_tax():
    subtotal = 10.99
    tax_percent = 25
    shipping = 5.99
    assert calculate_total(subtotal, tax_percent, shipping) == pytest.approx(19.73)

def test_calculate_total_invalid_subtotal():
    subtotal = -10.99
    tax_percent = 8
    shipping = 5.99
    with pytest.raises(ValueError):
        calculate_total(subtotal, tax_percent, shipping)

def test_calculate_total_invalid_shipping():
    subtotal = 10.99
    tax_percent = 8
    shipping = -5.99
    with pytest.raises(ValueError):
        calculate_total(subtotal, tax_percent, shipping)

def test_calculate_subtotal_mutmut_11():
    items = [{"price": -1, "quantity": 1}]
    with pytest.raises(ValueError):
        calculate_subtotal(items)

def test_apply_coupon_mutmut_8():
    subtotal = 10.0
    with pytest.raises(ValueError):
        apply_coupon(subtotal, 101)

def test_calculate_total_mutmut_5():
    with pytest.raises(ValueError):
        calculate_total(-1, 0, 10)
