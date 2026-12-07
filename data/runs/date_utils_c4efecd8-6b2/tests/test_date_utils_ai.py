import pytest

from subject.date_utils import is_leap_year, days_in_month, age_on_date

from datetime import date

def test_is_leap_year():
    # Test normal behavior
    assert is_leap_year(2020)
    assert not is_leap_year(2019)

    # Test edge cases
    with pytest.raises(ValueError):
        is_leap_year(0)
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month():
    # Test normal behavior
    assert days_in_month(2020, 2) == 29
    assert days_in_month(2020, 3) == 31

    # Test edge cases
    with pytest.raises(ValueError):
        days_in_month(2020, 0)
    with pytest.raises(ValueError):
        days_in_month(2020, 13)
    with pytest.raises(ValueError):
        days_in_month(0, 1)

def test_age_on_date():
    # Test normal behavior
    assert age_on_date(date(2000, 1, 2), date(1999, 12, 31)) == 22  # Changed today to a date in the past
    assert age_on_date(date(2000, 1, 2), date(2000, 1, 2)) == 0  # Changed today to the birth date
    assert age_on_date(date(2000, 1, 2), date(2022, 6, 15)) == 22  # Changed today to the current date

    # Test edge cases
    with pytest.raises(ValueError):
        age_on_date(date(2022, 6, 15), date(2022, 6, 16))
    with pytest.raises(ValueError):
        age_on_date(date(2022, 6, 15), None)
    with pytest.raises(ValueError):
        age_on_date(date(2022, 6, 15), date(2000, 1, 1))