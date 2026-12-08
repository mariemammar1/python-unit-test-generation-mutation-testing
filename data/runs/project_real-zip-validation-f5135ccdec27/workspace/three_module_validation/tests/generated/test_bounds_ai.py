import pytest

from bounds import clamp

def test_clamp_valid():
    result = clamp(5, 0, 10)
    assert result == 5

def test_clamp_lower_bound_exceeds_upper_bound():
    with pytest.raises(ValueError):
        clamp(5, 10, 0)

def test_clamp_out_of_bounds_min():
    result = clamp(-5, 0, 10)
    assert result == 0

def test_clamp_out_of_bounds_max():
    result = clamp(15, 0, 10)
    assert result == 10

def test_clamp_equal_to_lower_bound():
    result = clamp(0, 0, 10)
    assert result == 0

def test_clamp_equal_to_upper_bound():
    result = clamp(10, 0, 10)
    assert result == 10

def test_clamp__mutmut_1_lower_bound_exceeds_upper_bound():
    with pytest.raises(ValueError, match="lower bound exceeds upper bound"):
        clamp(5, 11, 0)

def test_clamp__mutmut_1_value_below_lower_bound():
    result = clamp(-1, 0, 10)
    assert result == 0

def test_clamp__mutmut_1_value_above_upper_bound():
    result = clamp(11, 0, 10)
    assert result == 10

def test_clamp__mutmut_2_empty_value_error():
    with pytest.raises(ValueError, match="lower bound exceeds upper bound"):
        clamp(5, 10, 0)

def test_clamp__mutmut_1_lower_bound_equals_upper_bound():
    result = clamp(5, 0, 0)
    assert result == 0
