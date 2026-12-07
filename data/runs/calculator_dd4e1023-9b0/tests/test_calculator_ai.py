import pytest

from subject.calculator import add, subtract, is_positive

def test_add_positive_integers():
    assert add(3, 5) == 8

def test_add_negative_integers():
    assert add(-3, -5) == -8

def test_add_mixed_integers():
    assert add(3, -5) == -2

def test_add_integers_zero():
    assert add(0, 5) == 5
    assert add(3, 0) == 3

def test_add_integers_with_zero():
    assert add(0, 0) == 0

def test_add_floats():
    assert add(3.5, 5.7) == pytest.approx(9.2)

def test_subtract_positive_integers():
    assert subtract(8, 5) == 3

def test_subtract_negative_integers():
    assert subtract(-3, 5) == -8

def test_subtract_mixed_integers():
    assert subtract(3, -5) == 8

def test_subtract_integers_zero():
    assert subtract(0, 5) == -5
    assert subtract(3, 0) == 3

def test_subtract_integers_with_zero():
    assert subtract(0, 0) == 0

def test_is_positive_positive():
    assert is_positive(3)

def test_is_positive_negative():
    assert not is_positive(-3)

def test_is_positive_zero():
    assert not is_positive(0)

def test_is_positive_zero_edge():
    assert not is_positive(-0)

def test_is_positive_non_numeric():
    with pytest.raises(TypeError):
        is_positive("a")

def test_is_positive_invalid_input():
    # Added an additional test to catch the second invalid input
    with pytest.raises(TypeError):
        is_positive([1, 2])

def test_is_positive_mutmut_2_negative():
    assert is_positive(-1) == False

def test_is_positive_mutmut_2_positive():
    assert is_positive(0) == False

def test_is_positive_mutmut_2_edge():
    assert is_positive(1) == True
