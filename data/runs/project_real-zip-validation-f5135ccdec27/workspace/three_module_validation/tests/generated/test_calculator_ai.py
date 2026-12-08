import pytest

from calculator import add, divide

def test_add():
    assert add(3, 5) == 8

def test_add_zero():
    assert add(0, 0) == 0

def test_divide():
    assert divide(10, 2) == 5.0

def test_divide_zero():
    with pytest.raises(ValueError):
        divide(10, 0)

def test_divide_by_zero():
    with pytest.raises(ValueError):
        divide(10, 0)

def test_divide_float():
    assert divide(10.5, 2) == pytest.approx(5.25)

def test_divide_mutmut_3():
    with pytest.raises(ValueError) as e:
        divide(10, 0)
    assert "division by zero" in str(e.value)

def test_divide_mutmut_4():
    with pytest.raises(ValueError) as e:
        divide(10, 0)
    assert "division by zero" in str(e.value)
    assert "XX" not in str(e.value)

def test_divide_mutmut_5():
    with pytest.raises(ValueError) as e:
        divide(10, 0)
    assert "division by zero" in str(e.value)
    assert "DIVISION BY ZERO" not in str(e.value)
