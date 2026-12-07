import pytest
from datetime import date
from subject.date_utils import is_leap_year, days_in_month, age_on_date

def test_is_leap_year_leap_year():
    assert is_leap_year(2020)

def test_is_leap_year_non_leap_year():
    assert not is_leap_year(2021)

def test_is_leap_year_negative_year():
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month_leap_year():
    assert days_in_month(2020, 2) == 29

def test_days_in_month_non_leap_year():
    assert days_in_month(2021, 2) == 28

def test_days_in_month_invalid_month():
    with pytest.raises(ValueError):
        days_in_month(2021, 13)

def test_days_in_month_negative_year():
    with pytest.raises(ValueError):
        days_in_month(-1, 1)

def test_age_on_date_today_today():
    assert age_on_date(date(1990, 1, 1)) == 36

def test_age_on_date_birthdate_in_future():
    with pytest.raises(ValueError):
        age_on_date(date(2030, 1, 1), date(2025, 1, 1))

def test_age_on_date_youth():
    assert age_on_date(date(2000, 1, 1)) == 26

def test_age_on_date_adulthood():
    assert age_on_date(date(1990, 1, 1)) == 36

def test_age_on_date_elderhood():
    assert age_on_date(date(1950, 1, 1)) == 76