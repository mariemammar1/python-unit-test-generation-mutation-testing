import pytest

from subject.text_parser import normalize_whitespace, extract_numbers, mask_email

def test_normalize_whitespace_empty_string():
    assert normalize_whitespace("") == ""

def test_normalize_whitespace_no_whitespace():
    assert normalize_whitespace("hello world") == "hello world"

def test_normalize_whitespace_whitespace_only():
    assert normalize_whitespace("   ") == "   "

def test_normalize_whitespace_multiple_whitespace():
    assert normalize_whitespace("   hello   world  ") == "hello world"

def test_normalize_whitespace_newline_whitespace():
    assert normalize_whitespace("hello\n   world") == "hello world"

def test_extract_numbers_empty_string():
    assert extract_numbers("") == []

def test_extract_numbers_no_numbers():
    assert extract_numbers("hello world") == []

def test_extract_numbers_one_number():
    assert extract_numbers("123") == [123]

def test_extract_numbers_multiple_numbers():
    assert extract_numbers("123 456 789") == [123, 456, 789]

def test_extract_numbers_numbers_with_text():
    assert extract_numbers("hello 123 world 456") == [123, 456]

def test_mask_email_valid_email():
    assert mask_email("john.doe@example.com") == "j******e@example.com"

def test_mask_email_invalid_email_no_at_symbol():
    with pytest.raises(ValueError):
        mask_email("invalid_email")

def test_mask_email_invalid_email_empty_name_or_domain():
    with pytest.raises(ValueError):
        mask_email("@example.com")

def test_mask_email_invalid_email_name_too_short():
    with pytest.raises(ValueError):
        mask_email("a@example.com")

def test_mask_email_valid_email_name_too_long():
    email = "a" * 10 + "@example.com"
    assert mask_email(email) == "a" * 8 + "*" * (len(email) - 10 - 2) + "a" + "@" + "example.com"