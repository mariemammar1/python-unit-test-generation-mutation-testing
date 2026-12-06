"""Date and time helpers."""

from datetime import date

def is_leap_year(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def days_in_month(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def age_on_date(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years
