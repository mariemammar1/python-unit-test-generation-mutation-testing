import pytest

from subject.text_parser import normalize_whitespace, extract_numbers, mask_email

def test_normalize_whitespace():
    assert normalize_whitespace("abc def") == "abc def"
    assert normalize_whitespace("abc  def") == "abc def"
    assert normalize_whitespace("abc   def") == "abc def"
    assert normalize_whitespace("abc  def  ") == "abc def"
    assert normalize_whitespace("") == ""
    assert normalize_whitespace(" ") == " "

def test_extract_numbers():
    assert extract_numbers("abc123def456") == [123, 456]
    assert extract_numbers("abcdef") == []
    assert extract_numbers("123abc456def") == [123, 456]
    assert extract_numbers("123abc456.789def") == [123, 456]
    assert extract_numbers("") == []
    assert extract_numbers("123.456") == [123, 456]

def test_mask_email():
    assert mask_email("john.doe@example.com") == "j***@example.com"
    assert mask_email("johndoe@example.com") == "joh***@example.com"
    assert mask_email("johndoe123@example.com") == "joh***@example.com"
    assert mask_email("johndoe@.com") == "ValueError: invalid email"
    assert mask_email("johndoe") == "ValueError: invalid email"
    assert mask_email("") == "ValueError: invalid email"
    assert mask_email("johndoe@example") == "ValueError: invalid email"

def test_mask_email_edge_cases():
    assert mask_email("a@b.com") == "a@b.com"
    assert mask_email("@b.com") == "ValueError: invalid email"
    assert mask_email("a@") == "ValueError: invalid email"
    assert mask_email("@") == "ValueError: invalid email"

def test_mask_email_empty_name():
    assert mask_email("  @example.com") == "  @example.com"
    assert mask_email("@example.com") == "ValueError: invalid email"

def test_mask_email_empty_domain():
    assert mask_email("john.doe@") == "ValueError: invalid email"
    assert mask_email("john.doe") == "ValueError: invalid email"