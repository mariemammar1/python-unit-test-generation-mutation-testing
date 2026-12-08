import pytest

from sample_python_project.app import checkout, register_user

from services.calculator import calculate_total

from services.user_service import create_user

from utils.validators import is_valid_email

def checkout(price, quantity, discount=0):
    """Calculate total cost of an item."""
    total = calculate_total(price, quantity, discount)
    if total < 0:
        raise ValueError("Total cannot be negative")
    return {"total": total, "currency": "TND"}

def register_user(name, email):
    """Register a new user."""
    if not is_valid_email(email):
        raise ValueError("Invalid email")
    return create_user(name, email)

def test_checkout_valid_input():
    price = 10.99
    quantity = 2
    discount = 5
    result = checkout(price, quantity, discount)
    assert result == {"total": 20.881, "currency": "TND"}

def test_checkout_zero_quantity():
    price = 10.99
    quantity = 0
    discount = 5
    result = checkout(price, quantity, discount)
    assert result == {"total": 0, "currency": "TND"}

def test_checkout_negative_quantity():
    price = 10.99
    quantity = -1
    discount = 5
    with pytest.raises(ValueError):
        checkout(price, quantity, discount)

def test_checkout_total_is_zero():
    price = 10.99
    quantity = 0
    discount = 10.99
    result = checkout(price, quantity, discount)
    assert result == {"total": 0, "currency": "TND"}

def test_checkout_total_is_negative():
    price = 10.99
    quantity = 2
    discount = 15.99
    result = checkout(price, quantity, discount)
    assert result == {"total": -5.0, "currency": "TND"}

def test_register_user_valid_input():
    name = "John Doe"
    email = "john@example.com"
    result = register_user(name, email)
    assert result == create_user(name, email)

def test_register_user_invalid_email():
    name = "John Doe"
    email = "invalid_email"
    with pytest.raises(ValueError):
        register_user(name, email)

def test_register_user_empty_name():
    name = ""
    email = "john@example.com"
    with pytest.raises(ValueError):  # Assuming name is a string
        register_user(name, email)

def test_register_user_empty_email():
    name = "John Doe"
    email = ""
    with pytest.raises(ValueError):  # Assuming email is a string
        register_user(name, email)