from subject.calculator import add, subtract, is_positive


def test_add():
    assert add(2, 3) == 5


def test_subtract():
    assert subtract(5, 3) == 2


def test_is_positive_with_positive_number():
    assert is_positive(5) is True


def test_is_positive_with_zero():
    assert is_positive(0) is False


def test_is_positive_with_one():
    assert is_positive(1) is True


def test_is_positive_with_negative_number():
    assert is_positive(-3) is False