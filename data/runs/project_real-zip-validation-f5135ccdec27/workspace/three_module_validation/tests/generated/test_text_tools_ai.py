import pytest

from text_tools import normalize_whitespace, is_palindrome

def test_normalize_whitespace_simple():
    original = "Hello World"
    expected = "Hello World"
    assert normalize_whitespace(original) == expected

def test_normalize_whitespace_multiple_spaces():
    original = "Hello  World  "
    expected = "Hello World"
    assert normalize_whitespace(original) == expected

def test_normalize_whitespace_leading_trailing_spaces():
    original = "   Hello World   "
    expected = "Hello World"
    assert normalize_whitespace(original) == expected

def test_normalize_whitespace_newlines_tabs():
    original = "Hello\nWorld\t!"
    expected = "Hello World !"
    assert normalize_whitespace(original) == expected

def test_normalize_whitespace_empty_string():
    original = ""
    expected = ""
    assert normalize_whitespace(original) == expected

def test_normalize_whitespace_non_string_input():
    original = 123
    with pytest.raises(AttributeError):
        normalize_whitespace(original)

def test_is_palindrome_simple_palindrome():
    original = "madam"
    expected = True
    assert is_palindrome(original) == expected

def test_is_palindrome_simple_non_palindrome():
    original = "hello"
    expected = False
    assert is_palindrome(original) == expected

def test_is_palindrome_empty_string():
    original = ""
    expected = True
    assert is_palindrome(original) == expected

def test_is_palindrome_non_string_input():
    original = 123
    with pytest.raises(TypeError):
        is_palindrome(original)