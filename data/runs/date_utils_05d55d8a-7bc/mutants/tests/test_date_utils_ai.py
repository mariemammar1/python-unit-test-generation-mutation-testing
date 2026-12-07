from subject.date_utils import is_leap_year, days_in_month

import pytest

from subject.date_utils import is_leap_year, days_in_month, age_on_date

from datetime import date

def test_is_leap_year_normal():
    assert is_leap_year(2024) == True

def test_is_leap_year_edge_case():
    assert is_leap_year(2025) == False

def test_is_leap_year_invalid_input():
    with pytest.raises(ValueError):
        is_leap_year(-1)

def test_days_in_month_normal():
    assert days_in_month(2024, 2) == 29

def test_days_in_month_edge_case():
    assert days_in_month(2024, 1) == 31

def test_days_in_month_invalid_month():
    with pytest.raises(ValueError):
        days_in_month(2024, 13)

def test_days_in_month_invalid_year():
    with pytest.raises(ValueError):
        days_in_month(-1, 2)

def test_age_on_date_normal():
    birth_date = date(1990, 1, 1)
    today = date(2026, 12, 7)
    assert age_on_date(birth_date, today) == 36

def test_age_on_date_future_birth_date():
    birth_date = date(2030, 1, 1)
    today = date(2026, 12, 7)
    with pytest.raises(ValueError):
        age_on_date(birth_date, today)

def test_age_on_date_today_none():
    birth_date = date(1990, 1, 1)
    assert age_on_date(birth_date) == 36

def test_age_on_date_today_invalid_input():
    birth_date = date(1990, 1, 1)
    with pytest.raises(TypeError):
        age_on_date(birth_date, -1)

def test_is_leap_year_division_by_400():
    assert is_leap_year(400)
    assert not is_leap_year(401)

def test_is_leap_year_division_by_400_iter2_1():
    assert is_leap_year(400) == True

def test_days_in_month_leq_1():
    assert days_in_month(1, 2) == 28

def test_days_in_month_boundary():
    assert days_in_month(1, 1) == 31
    assert days_in_month(1, 2) == 28
    assert days_in_month(1, 3) == 31

def test_x_is_leap_year__mutmut_17():
    assert is_leap_year(2000) == True
