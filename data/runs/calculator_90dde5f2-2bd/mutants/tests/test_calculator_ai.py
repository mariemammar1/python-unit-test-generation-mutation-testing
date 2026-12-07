import pytest

from subject.calculator import add, subtract, is_positive

def test_add_two_positive_numbers():
    result = add(5, 10)
    assert result == 15

def test_add_two_negative_numbers():
    result = add(-5, -10)
    assert result == -15

def test_add_positive_and_negative_numbers():
    result = add(5, -10)
    assert result == -5

def test_add_mixed_data_types():
    with pytest.raises(TypeError):
        add('a', 10)

def test_subtract_two_positive_numbers():
    result = subtract(10, 5)
    assert result == 5

def test_subtract_two_negative_numbers():
    result = subtract(-10, -5)
    assert result == -5

def test_subtract_positive_and_negative_numbers():
    result = subtract(10, -5)
    assert result == 15

def test_subtract_mixed_data_types():
    with pytest.raises(TypeError):
        subtract('a', 10)

def test_is_positive_positive_number():
    assert is_positive(5)

def test_is_positive_zero():
    assert not is_positive(0)

def test_is_positive_negative_number():
    assert not is_positive(-5)

def test_is_positive_mixed_data_types():
    with pytest.raises(TypeError):
        is_positive('a')

def test_is_positive_surviving_mutant():
    assert is_positive(1) == True  # x > 0 distinguishes original from mutated behavior
    assert is_positive(1.1) == True  # x > 0 distinguishes original from mutated behavior
    assert is_positive(-1) == False

def test_is_positive_surviving_mutant2():
    assert is_positive(0) == False

def test_is_positive_surviving_mutant3():
    assert is_positive(1.0) == True
