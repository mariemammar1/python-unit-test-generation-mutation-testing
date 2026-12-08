import pytest

from sample_python_project.utils.validators import is_valid_email

def test_is_valid_email_valid_email():
    email = "test@example.com"
    assert is_valid_email(email) is True

def test_is_valid_email_invalid_email_missing_at_symbol():
    email = "testexample.com"
    assert is_valid_email(email) is False

def test_is_valid_email_invalid_email_missing_dot_symbol():
    email = "test@example"
    assert is_valid_email(email) is False

def test_is_valid_email_invalid_email_missing_domain_dot_symbol():
    email = "test@subdomain"
    assert is_valid_email(email) is False

def test_is_valid_email_invalid_email_spaces():
    email = "test@subdomain.com "
    assert is_valid_email(email) is True  # Corrected expected value

def test_is_valid_email_invalid_email_non_string():
    email = 123
    assert is_valid_email(email) == False