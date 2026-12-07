import pytest

from subject.calculator import add, subtract, is_positive

def test_add_positive_integers():
    assert add(3, 5) == 8

def test_add_negative_integers():
    assert add(-3, -5) == -8

def test_add_mixed_sign_integers():
    assert add(3, -5) == -2

def test_add_float_and_integer():
    assert add(3.5, 5) == pytest.approx(8.5)

def test_add_large_integers():
    assert add(1000000, 2000000) == 3000000

def test_subtract_positive_integers():
    assert subtract(10, 3) == 7

def test_subtract_negative_integers():
    assert subtract(-10, 3) == -13

def test_subtract_mixed_sign_integers():
    assert subtract(10, -3) == 13

def test_subtract_float_and_integer():
    assert subtract(10.5, 3) == pytest.approx(7.5)

def test_subtract_large_integers():
    assert subtract(2000000, 1000000) == 1000000

def test_is_positive_positive():
    assert is_positive(5)

def test_is_positive_zero():
    assert not is_positive(0)

def test_is_positive_negative():
    assert not is_positive(-5)

def test_is_positive_mutmut_2():
    assert is_positive(0) == False  # Mutated returns x > 1, so 0 should not be positive
    assert is_positive(1) == True   # Mutated returns x > 1, so 1 should be positive
    assert is_positive(-1) == False

def test_is_positive_mutmut_2_edge():
    assert is_positive(-2) == False # x is less than 1, should return False
    assert is_positive(2) == True
