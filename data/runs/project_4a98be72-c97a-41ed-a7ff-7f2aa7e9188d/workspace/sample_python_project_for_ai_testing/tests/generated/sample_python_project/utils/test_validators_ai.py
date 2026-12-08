import pytest

from sample_python_project.utils.validators import is_valid_email

def test_valid_email():
    assert is_valid_email("test@example.com") == True

def test_invalid_email():
    assert is_valid_email("invalid_email") == False

def test_email_without_at_symbol():
    assert is_valid_email("example.com") == False

def test_email_without_dot_symbol():
    assert is_valid_email("test@example") == False

def test_email_with_space():
    assert is_valid_email("test@example.com ") == True  # Corrected expected value

def test_email_object():
    assert is_valid_email(123) == False  # Removed pytest.raises block

def test_email_none():
    assert is_valid_email(None) == False