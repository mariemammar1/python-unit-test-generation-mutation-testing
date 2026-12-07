import pytest

from subject.shopping_cart import calculate_subtotal, apply_coupon, calculate_total

def test_calculate_subtotal_empty_list():
    assert calculate_subtotal([]) == 0.0

def test_calculate_subtotal_single_item():
    item = {"price": 10.99, "quantity": 2}
    assert calculate_subtotal([item]) == 21.98

def test_calculate_subtotal_multiple_items():
    items = [
        {"price": 9.99, "quantity": 3},
        {"price": 14.99, "quantity": 1},
        {"price": 7.99, "quantity": 4}
    ]
    assert calculate_subtotal(items) == 76.92

def test_calculate_subtotal_invalid_price():
    item = {"price": -10.99, "quantity": 2}
    with pytest.raises(ValueError):
        calculate_subtotal([item])

def test_calculate_subtotal_invalid_quantity():
    item = {"price": 10.99, "quantity": -2}
    with pytest.raises(ValueError):
        calculate_subtotal([item])

def test_apply_coupon_subtotal_zero():
    subtotal = 0.0
    coupon_percent = 50
    assert apply_coupon(subtotal, coupon_percent) == 0.0

def test_apply_coupon_subtotal_nonzero():
    subtotal = 10.99
    coupon_percent = 25
    assert apply_coupon(subtotal, coupon_percent) == pytest.approx(8.24)

def test_apply_coupon_coupon_zero():
    subtotal = 10.99
    coupon_percent = 0
    assert apply_coupon(subtotal, coupon_percent) == pytest.approx(10.99)

def test_apply_coupon_coupon_onehundred():
    subtotal = 10.99
    coupon_percent = 100
    assert apply_coupon(subtotal, coupon_percent) == pytest.approx(0.0)

def test_apply_coupon_coupon_negative():
    subtotal = 10.99
    coupon_percent = -25
    with pytest.raises(ValueError):
        apply_coupon(subtotal, coupon_percent)

def test_apply_coupon_coupon_out_of_range():
    subtotal = 10.99
    coupon_percent = 125
    with pytest.raises(ValueError):
        apply_coupon(subtotal, coupon_percent)

def test_calculate_total_subtotal_zero():
    subtotal = 0.0
    tax_percent = 10
    shipping = 5.0
    assert calculate_total(subtotal, tax_percent, shipping) == 5.0

def test_calculate_total_subtotal_nonzero():
    subtotal = 10.99
    tax_percent = 25
    shipping = 5.0
    assert calculate_total(subtotal, tax_percent, shipping) == pytest.approx(18.74)

def test_calculate_total_tax_zero():
    subtotal = 10.99
    tax_percent = 0
    shipping = 5.0
    assert calculate_total(subtotal, tax_percent, shipping) == pytest.approx(15.99)

def test_calculate_total_tax_onehundred():
    subtotal = 10.99
    tax_percent = 100
    shipping = 5.0
    assert calculate_total(subtotal, tax_percent, shipping) == pytest.approx(26.98)

def test_calculate_total_tax_negative():
    subtotal = 10.99
    tax_percent = -10
    shipping = 5.0
    with pytest.raises(ValueError):
        calculate_total(subtotal, tax_percent, shipping)

def test_calculate_total_tax_out_of_range():
    subtotal = 10.99
    tax_percent = 110
    shipping = 5.0
    with pytest.raises(ValueError):
        calculate_total(subtotal, tax_percent, shipping)

def test_calculate_total_shipping_negative():
    subtotal = 10.99
    tax_percent = 25
    shipping = -5.0
    with pytest.raises(ValueError):
        calculate_total(subtotal, tax_percent, shipping)