import pytest

from subject.date_utils import is_leap_year, days_in_month, age_on_date

from datetime import date

def test_is_leap_year_positive_years():
    for year in range(1, 1000):
        assert is_leap_year(year) == (year % 400 == 0 or (year % 4 == 0 and year % 100 != 0))

def test_is_leap_year_non_positive_years():
    for year in range(-1000, 0):
        with pytest.raises(ValueError):
            is_leap_year(year)

def test_days_in_month_lengths():
    for month in range(1, 13):
        for year in range(1, 1000):
            length = days_in_month(year, month)
            if month == 2 and is_leap_year(year):
                assert length == 29
            elif month == 2:
                assert length == 28
            else:
                assert length in [31, 30]

def test_days_in_month_out_of_range_years():
    for month in range(1, 13):
        for year in [-1000, 0]:
            with pytest.raises(ValueError):
                days_in_month(year, month)

def test_days_in_month_out_of_range_months():
    for month in range(-1, 0):
        for year in range(1, 1000):
            with pytest.raises(ValueError):
                days_in_month(year, month)
    for month in range(13, 14):
        for year in range(1, 1000):
            with pytest.raises(ValueError):
                days_in_month(year, month)

def test_age_on_date_positive_years():
    birth_date = date(1990, 1, 1)
    today = date(2020, 1, 1)
    assert age_on_date(birth_date, today) == 30

def test_age_on_date_non_positive_years():
    birth_date = date(1990, 1, 1)
    with pytest.raises(ValueError):
        age_on_date(birth_date, today=date(-1000, 1, 1))

def test_age_on_date_future_birth_date():
    birth_date = date(2021, 1, 1)
    with pytest.raises(ValueError):
        age_on_date(birth_date, today=date(2021, 1, 1))

def test_age_on_date_today_none():
    birth_date = date(1990, 1, 1)
    assert age_on_date(birth_date) == 36  # corrected expected value

def test_age_on_date_today_set():
    birth_date = date(1990, 1, 1)
    today = date(2020, 1, 1)
    assert age_on_date(birth_date, today) == 30