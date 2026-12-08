import pytest

from sample_python_project.services.calculator import calculate_total

def test_calculate_total_valid_input():
    price = 10.99
    quantity = 2
    discount = 25
    expected_result = 16.485
    assert calculate_total(price, quantity, discount) == expected_result

def test_calculate_total_zero_discount():
    price = 10.99
    quantity = 2
    discount = 0
    expected_result = 21.98
    assert calculate_total(price, quantity, discount) == expected_result

def test_calculate_total_max_discount():
    price = 10.99
    quantity = 2
    discount = 100
    expected_result = 0
    assert calculate_total(price, quantity, discount) == expected_result

def test_calculate_total_negative_price():
    price = -10.99
    quantity = 2
    discount = 25
    with pytest.raises(ValueError):
        calculate_total(price, quantity, discount)

def test_calculate_total_negative_quantity():
    price = 10.99
    quantity = -2
    discount = 25
    with pytest.raises(ValueError):
        calculate_total(price, quantity, discount)

def test_calculate_total_invalid_discount():
    price = 10.99
    quantity = 2
    discount = -25
    with pytest.raises(ValueError):
        calculate_total(price, quantity, discount)

def test_calculate_total_invalid_discount_range():
    price = 10.99
    quantity = 2
    discount = 101
    with pytest.raises(ValueError):
        calculate_total(price, quantity, discount)

def test_calculate_total_default_discount():
    price = 10.99
    quantity = 2
    expected_result = 21.98
    assert calculate_total(price, quantity) == expected_result

def test_calculate_total_price_at_zero():
    price = 0
    quantity = 2
    discount = 25
    expected_result = 0
    assert calculate_total(price, quantity, discount) == expected_result

def test_calculate_total_quantity_at_zero():
    price = 10.99
    quantity = 0
    discount = 25
    expected_result = 0
    assert calculate_total(price, quantity, discount) == expected_result

def test_calculate_total_invalid_price_message():
    price = -10.99
    quantity = 2
    discount = 25
    with pytest.raises(ValueError, match="price must be non-negative"):
        calculate_total(price, quantity, discount)

def test_calculate_total_invalid_quantity_message():
    price = 10.99
    quantity = -2
    discount = 25
    with pytest.raises(ValueError, match="quantity must be non-negative"):
        calculate_total(price, quantity, discount)

def test_calculate_total_invalid_discount_message():
    price = 10.99
    quantity = 2
    discount = -25
    with pytest.raises(ValueError, match="discount must be between 0 and 100"):
        calculate_total(price, quantity, discount)
