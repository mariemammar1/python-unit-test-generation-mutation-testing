import pytest
from sample_python_project.app import checkout, register_user
from services.calculator import calculate_total
from services.user_service import create_user
from utils.validators import is_valid_email

def test_checkout_valid_inputs():
    price = 10.0
    quantity = 2
    discount = 5
    result = checkout(price, quantity, discount)
    assert result == {"total": calculate_total(price, quantity, discount), "currency": "TND"}

def test_checkout_invalid_discount():
    price = 10.0
    quantity = 2
    discount = -1
    with pytest.raises(ValueError):
        checkout(price, quantity, discount)

def test_checkout_negative_total():
    price = -10.0
    quantity = 2
    discount = 5
    with pytest.raises(ValueError):
        checkout(price, quantity, discount)

def test_register_user_valid_inputs():
    name = "John Doe"
    email = "john.doe@example.com"
    result = register_user(name, email)
    assert result == create_user(name, email)

def test_register_user_invalid_email():
    name = "John Doe"
    email = "invalid_email"
    with pytest.raises(ValueError):
        register_user(name, email)

def test_register_user_empty_name():
    name = ""  # replaced with empty string as per source code
    email = "john.doe@example.com"
    with pytest.raises(ValueError):
        register_user(name, email)

def test_register_user_empty_email():
    name = "John Doe"
    email = ""  # replaced with empty string as per source code
    with pytest.raises(ValueError):
        register_user(name, email)

def test_checkout_zero_quantity():
    price = 10.0
    quantity = 0
    discount = 5
    with pytest.raises(ValueError):
        checkout(price, quantity, discount)

def test_register_user_empty_name_and_email():
    name = ""
    email = ""
    with pytest.raises(ValueError):
        register_user(name, email)