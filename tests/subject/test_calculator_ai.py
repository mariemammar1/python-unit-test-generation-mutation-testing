from subject.calculator import add, subtract, is_positive

def test_add_positive_positive():
    assert add(5, 3) == 8

def test_add_positive_zero():
    assert add(5, 0) == 5

def test_add_positive_negative():
    assert add(5, -3) == 2

def test_add_negative_negative():
    assert add(-5, -3) == -8

def test_subtract_positive_positive():
    assert subtract(5, 3) == 2

def test_subtract_positive_zero():
    assert subtract(5, 0) == 5

def test_subtract_positive_negative():
    assert subtract(5, -3) == 8

def test_subtract_negative_positive():
    assert subtract(-5, 3) == -8

def test_subtract_negative_negative():
    assert subtract(-5, -3) == -2

def test_is_positive_positive():
    assert is_positive(5)

def test_is_positive_zero():
    assert not is_positive(0)

def test_is_positive_negative():
    assert not is_positive(-5)

from subject.calculator import add, subtract, is_positive
import pytest

def test_is_positive_with_zero():
    assert is_positive(0) is False

def test_is_positive_with_positive_integer():
    assert is_positive(5) is True

def test_is_positive_with_negative_integer():
    assert is_positive(-5) is False

def test_is_positive_with_zero_point_five():
    assert is_positive(0.5) is True

def test_is_positive_with_negative_zero_point_five():
    assert is_positive(-0.5) is False

def test_is_positive_with_negative_integer_magnitude():
    assert is_positive(-5) is False

def test_is_positive_with_positive_integer_magnitude():
    assert is_positive(5) is True