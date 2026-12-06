import pytest
from subject.calculator import add, subtract, is_positive

def test_add():
    assert add(5, 3) == 8
    assert add(0, 7) == 7
    assert add(-5, 7) == 2
    assert add(5, 0) == 5
    assert add(-5, 0) == -5
    assert add(5, 5) == 10
    assert add(-5, -5) == -10
    assert add(5.5, 3.3) == 8.8
    assert add(-5.5, 7.7) == 2.2

def test_subtract():
    assert subtract(5, 3) == 2
    assert subtract(0, 7) == -7
    assert subtract(-5, 7) == -12
    assert subtract(5, 0) == 5
    assert subtract(-5, 0) == -5
    assert subtract(5, 5) == 0
    assert subtract(-5, -5) == 0
    assert subtract(5.5, 3.3) == 2.2
    assert subtract(-5.5, 7.7) == -13.2

def test_is_positive():
    assert is_positive(5)
    assert is_positive(-5)
    assert not is_positive(0)
    assert is_positive(5.5)
    assert is_positive(-5.5)
    assert not is_positive(0.0)