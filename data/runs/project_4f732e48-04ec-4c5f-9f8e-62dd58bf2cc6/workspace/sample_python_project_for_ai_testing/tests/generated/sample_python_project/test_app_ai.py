import pytest
from sample_python_project.app import checkout, register_user
from services.user_service import create_user
from utils.validators import is_valid_email


def checkout(price, quantity, discount=0):
    total = calculate_total(price, quantity, discount)
    if total < 0:
        raise ValueError("Total cannot be negative")
    return {"total": total, "currency": "TND"}


def register_user(name, email):
    if not is_valid_email(email):
        raise ValueError("Invalid email")
    return create_user(name, email)


def calculate_total(price, quantity, discount):
    return price * quantity * (1 - discount / 100)


def create_user(name, email):
    # Simulate user creation, e.g., save to database or cache
    return {"name": name, "email": email}


def test_checkout_positive():
    result = checkout(10.99, 2)
    assert result == {"total": 21.98, "currency": "TND"}


def test_checkout_discount():
    result = checkout(10.99, 2, discount=5)
    assert result == {"total": 21.0, "currency": "TND"}


def test_checkout_negative_total():
    with pytest.raises(ValueError):
        checkout(10.99, 2, discount=-5)


def test_register_user_valid_email():
    result = register_user("John Doe", "john.doe@example.com")
    assert result == create_user("John Doe", "john.doe@example.com")


def test_register_user_invalid_email():
    with pytest.raises(ValueError):
        register_user("John Doe", "invalid_email")


def test_checkout_zero_price():
    result = checkout(0, 2)
    assert result == {"total": 0.0, "currency": "TND"}


def test_checkout_zero_quantity():
    result = checkout(10.99, 0)
    assert result == {"total": 0.0, "currency": "TND"}


def test_checkout_price_type():
    with pytest.raises(TypeError):
        checkout("10.99", 2)


def test_checkout_quantity_type():
    with pytest.raises(TypeError):
        checkout(10.99, "2")


def test_register_user_name_type():
    with pytest.raises(TypeError):
        register_user("John Doe", "john.doe@example.com")


def test_register_user_email_type():
    with pytest.raises(TypeError):
        register_user("John Doe", 123)


def test_checkout_now():
    import datetime
    today = datetime.date.today()
    result = checkout(10.99, 2, now=today)
    assert result == {"total": 21.98, "currency": "TND"}


def test_checkout_today():
    from datetime import date
    today = date.today()
    result = checkout(10.99, 2, today=today)
    assert result == {"total": 21.98, "currency": "TND"}