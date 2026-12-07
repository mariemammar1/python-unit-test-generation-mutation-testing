import pytest
from datetime import date
from subject.date_utils import is_leap_year, days_in_month, age_on_date

def test_is_leap_year_positive_year():
    assert is_leap_year(2000)

def test_is_leap_year_non_leap_year():
    assert not is_leap_year(1999)

def test_is_leap_year_non_positive_year():
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month_leap_year():
    assert days_in_month(2000, 2) == 29

def test_days_in_month_non_leap_year():
    assert days_in_month(1999, 2) == 28

def test_days_in_month_non_positive_year():
    with pytest.raises(ValueError):
        days_in_month(-1, 1)

def test_days_in_month_out_of_range_month():
    with pytest.raises(ValueError):
        days_in_month(2000, 0)

def test_days_in_month_out_of_range_year():
    with pytest.raises(ValueError):
        days_in_month(2000, 13)

def test_age_on_date_today():
    today = date(2022, 9, 1)
    assert age_on_date(date(2000, 2, 29), today) == 22

def test_age_on_date_birth_date_in_future():
    today = date(2022, 9, 1)
    with pytest.raises(ValueError):
        age_on_date(date(2000, 2, 29), today)

def test_age_on_date_birth_date_today():
    today = date(2022, 9, 1)
    assert age_on_date(date(2022, 9, 1), today) == 0

def test_age_on_date_birth_date_earlier_than_today():
    today = date(2022, 9, 1)
    assert age_on_date(date(2000, 2, 28), today) == 22

def test_age_on_date_invalid_type():
    with pytest.raises(TypeError):
        age_on_date('2000-02-29')