import pytest
from datetime import date
from subject.date_utils import is_leap_year, days_in_month, age_on_date

def test_is_leap_year():
    assert is_leap_year(2000) == True
    assert is_leap_year(1999) == False
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month_leap():
    assert days_in_month(2000, 2) == 29

def test_days_in_month_non_leap():
    assert days_in_month(1999, 2) == 28

def test_days_in_month_invalid_year():
    with pytest.raises(ValueError):
        days_in_month(-1, 2)

def test_days_in_month_invalid_month():
    with pytest.raises(ValueError):
        days_in_month(2026, 13)

def test_age_on_date_today():
    birth_date = date(1990, 1, 1)
    assert age_on_date(birth_date, today=date(2026, 12, 7)) == 36

def test_age_on_date_in_future():
    birth_date = date(2026, 12, 8)
    with pytest.raises(ValueError):
        age_on_date(birth_date, today=date(2026, 12, 7))

def test_age_on_date_invalid_birth_date():
    with pytest.raises(ValueError):
        age_on_date(date(2026, 12, 8), today=date(2026, 12, 7))

def test_age_on_date_today_none():
    birth_date = date(1990, 1, 1)
    assert age_on_date(birth_date) == 36

def test_age_on_date_today_none_leap():
    birth_date = date(1996, 2, 29)
    assert age_on_date(birth_date) == 30