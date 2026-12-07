import pytest

from subject.text_parser import normalize_whitespace, extract_numbers, mask_email

def test_normalize_whitespace_empty_string():
    assert normalize_whitespace("") == ""

def test_normalize_whitespace_single_space():
    assert normalize_whitespace(" ") == ""

def test_normalize_whitespace_multiple_spaces():
    assert normalize_whitespace("   ") == ""

def test_normalize_whitespace_non_space_chars():
    assert normalize_whitespace("hello") == "hello"

def test_normalize_whitespace_multiple_whitespace():
    assert normalize_whitespace("   hello   ") == "hello"

def test_extract_numbers_empty_string():
    assert extract_numbers("") == []

def test_extract_numbers_no_numbers():
    assert extract_numbers("hello") == []

def test_extract_numbers_single_number():
    assert extract_numbers("123") == [123]

def test_extract_numbers_multiple_numbers():
    assert extract_numbers("123 456") == [123, 456]

def test_extract_numbers_non_number_chars():
    assert extract_numbers("hello123 world456") == [123, 456]

def test_mask_email_valid_email():
    assert mask_email("john.doe@example.com") == "j******e@example.com"

def test_mask_email_invalid_email_no_at():
    with pytest.raises(ValueError):
        mask_email("john.doe")

def test_mask_email_invalid_email_no_name():
    with pytest.raises(ValueError):
        mask_email("@example.com")

def test_mask_email_invalid_email_no_domain():
    with pytest.raises(ValueError):
        mask_email("john.")

def test_mask_email_valid_email_short_name():
    assert mask_email("a@example.com") == "a*@example.com"  # Corrected expected value

def test_mask_email_valid_email_long_name():
    assert mask_email("abcdefghij@example.com") == "a********j@example.com"  # Corrected expected value

def test_mask_email_malformed_at():
    with pytest.raises(ValueError):
        mask_email("johndoeexample.com")

def test_mask_email_malformed_domain():
    with pytest.raises(ValueError):
        mask_email("john.doe@")

def test_extract_numbers_malformed_input():
    with pytest.raises(TypeError):
        extract_numbers(123)

def test_extract_numbers_malformed_at():
    with pytest.raises(TypeError):
        extract_numbers(None)
