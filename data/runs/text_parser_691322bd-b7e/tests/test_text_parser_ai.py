import pytest

from subject.text_parser import normalize_whitespace, extract_numbers, mask_email

def test_normalize_whitespace():
    assert normalize_whitespace("   Hello, World!   ") == "Hello, World!"
    assert normalize_whitespace("Hello, World!") == "Hello, World!"
    assert normalize_whitespace("") == ""
    assert normalize_whitespace("   ") == ""

def test_extract_numbers():
    assert extract_numbers("abc123def456") == [123, 456]
    assert extract_numbers("abc123def") == [123]
    assert extract_numbers("123def456") == [123, 456]
    assert extract_numbers("123") == [123]
    assert extract_numbers("") == []
    assert extract_numbers("abc") == []

def test_mask_email():
    assert mask_email("test@example.com") == "t*e*@example.com"
    assert mask_email("t@example.com") == "t*e*@example.com"
    assert mask_email("tt@example.com") == "t*t*@example.com"  # Corrected expected value
    assert mask_email("test") == "invalid email"
    assert mask_email("test@") == "invalid email"
    assert mask_email("@example.com") == "invalid email"
    assert mask_email("") == "invalid email"
    with pytest.raises(ValueError):
        mask_email("invalid_email")