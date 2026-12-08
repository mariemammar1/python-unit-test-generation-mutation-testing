import pytest

from sample_python_project.services.calculator import calculate_total

def test_calculate_total_zero_price():
    result = calculate_total(price=0, quantity=10)
    assert result == 0

def test_calculate_total_zero_quantity():
    result = calculate_total(price=10, quantity=0)
    assert result == 0

def test_calculate_total_non_negative_price():
    result = calculate_total(price=10, quantity=10)
    assert result == 100

def test_calculate_total_negative_price():
    with pytest.raises(ValueError):
        calculate_total(price=-10, quantity=10)

def test_calculate_total_non_negative_quantity():
    result = calculate_total(price=10, quantity=10)
    assert result == 100

def test_calculate_total_negative_quantity():
    with pytest.raises(ValueError):
        calculate_total(price=10, quantity=-10)

def test_calculate_total_zero_discount():
    result = calculate_total(price=10, quantity=10, discount=0)
    assert result == 100

def test_calculate_total_discount_outside_0_to_100():
    with pytest.raises(ValueError):
        calculate_total(price=10, quantity=10, discount=101)

def test_calculate_total_discount_inside_0_to_100():
    result = calculate_total(price=10, quantity=10, discount=50)
    assert result == 50

def test_calculate_total_price_quantity_and_discount():
    result = calculate_total(price=10, quantity=10, discount=50)
    assert result == 50

def test_calculate_total_price_zero_quantity_and_discount():
    result = calculate_total(price=0, quantity=10, discount=50)
    assert result == 0

def test_calculate_total_price_non_zero_quantity_and_discount():
    result = calculate_total(price=10, quantity=0, discount=50)
    assert result == 0

def test_calculate_total__mutmut_5_price_exception_message():
    with pytest.raises(ValueError, match="price must be non-negative"):
        calculate_total(price=-10, quantity=10)

def test_calculate_total__mutmut_10_quantity_exception_message():
    with pytest.raises(ValueError, match="quantity must be non-negative"):
        calculate_total(price=10, quantity=-10)
