import pytest

from subject.date_utils import is_leap_year, days_in_month, age_on_date
from datetime import date

def test_is_leap_year_normal():
    assert is_leap_year(2000) == True
    assert is_leap_year(1999) == False

def test_is_leap_year_boundary_cases():
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month_normal():
    assert days_in_month(2022, 2) == 28
    assert days_in_month(2020, 2) == 29
    assert days_in_month(2022, 12) == 31

def test_days_in_month_boundary_cases():
    with pytest.raises(ValueError):
        days_in_month(-1, 2)
    with pytest.raises(ValueError):
        days_in_month(2022, 0)
    with pytest.raises(ValueError):
        days_in_month(2022, 13)

def test_age_on_date_normal():
    assert age_on_date(date(1990, 1, 1)) == 32
    assert age_on_date(date(2000, 2, 2)) == 22
    assert age_on_date(date(2010, 3, 3)) == 12

def test_age_on_date_boundary_cases():
    today = date.today()
    with pytest.raises(ValueError):
        age_on_date(date(today.year + 1, 1, 1))
    assert age_on_date(date(1990, 1, 1), date(2010, 1, 1)) == 20
    assert age_on_date(date(1990, 1, 1), date(1990, 1, 1)) == 0