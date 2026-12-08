from services.calculator import calculate_total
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
