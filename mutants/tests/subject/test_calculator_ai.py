import pytest
from subject.calculator import add, subtract, is_positive

def test_add_positive_positive():
    assert add(5, 3) == 8

def test_add_positive_negative():
    assert add(5, -3) == 2

def test_add_negative_positive():
    assert add(-5, 3) == -2

def test_add_negative_negative():
    assert add(-5, -3) == -8

def test_add_zero_positive():
    assert add(0, 3) == 3

def test_add_zero_negative():
    assert add(0, -3) == -3

def test_add_zero_zero():
    assert add(0, 0) == 0

def test_subtract_positive_positive():
    assert subtract(5, 3) == 2

def test_subtract_positive_negative():
    assert subtract(5, -3) == 8

def test_subtract_negative_positive():
    assert subtract(-5, 3) == -8

def test_subtract_negative_negative():
    assert subtract(-5, -3) == -2

def test_subtract_zero_positive():
    assert subtract(0, 3) == -3

def test_subtract_zero_negative():
    assert subtract(0, -3) == 3

def test_subtract_zero_zero():
    assert subtract(0, 0) == 0

def test_is_positive_positive():
    assert is_positive(5)

def test_is_positive_negative():
    assert not is_positive(-5)

def test_is_positive_zero():
    assert not is_positive(0)

def test_is_positive_float_positive():
    assert is_positive(3.5)

def test_is_positive_float_negative():
    assert not is_positive(-3.5)

def test_is_positive_float_zero():
    assert not is_positive(0.0)

# File: test_calculator.py

from subject.calculator import add, subtract, is_positive

def test_is_positive_with_zero():
    assert is_positive(0) is False

def test_is_positive_with_one():
    assert is_positive(1) is True

def test_is_positive_with_two():
    assert is_positive(2) is True

def test_is_positive_with_negative_one():
    assert is_positive(-1) is False