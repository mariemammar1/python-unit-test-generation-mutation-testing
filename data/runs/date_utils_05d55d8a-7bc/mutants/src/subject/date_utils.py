"""Date and time helpers."""

from datetime import date
from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_x_is_leap_year__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_is_leap_year__mutmut)
def is_leap_year(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_orig(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_1(year):
    if year <= 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_2(year):
    if year < 2:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_3(year):
    if year < 1:
        raise ValueError(None)
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_4(year):
    if year < 1:
        raise ValueError("XXyear must be positiveXX")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_5(year):
    if year < 1:
        raise ValueError("YEAR MUST BE POSITIVE")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_6(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 and (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_7(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year / 400 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_8(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 401 == 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_9(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 != 0 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_10(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 1 or (year % 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_11(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 or year % 100 != 0)

def x_is_leap_year__mutmut_12(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year / 4 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_13(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 5 == 0 and year % 100 != 0)

def x_is_leap_year__mutmut_14(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 != 0 and year % 100 != 0)

def x_is_leap_year__mutmut_15(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 1 and year % 100 != 0)

def x_is_leap_year__mutmut_16(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year / 100 != 0)

def x_is_leap_year__mutmut_17(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 101 != 0)

def x_is_leap_year__mutmut_18(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 == 0)

def x_is_leap_year__mutmut_19(year):
    if year < 1:
        raise ValueError("year must be positive")
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 1)

mutants_x_is_leap_year__mutmut['_mutmut_orig'] = x_is_leap_year__mutmut_orig # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_1'] = x_is_leap_year__mutmut_1 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_2'] = x_is_leap_year__mutmut_2 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_3'] = x_is_leap_year__mutmut_3 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_4'] = x_is_leap_year__mutmut_4 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_5'] = x_is_leap_year__mutmut_5 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_6'] = x_is_leap_year__mutmut_6 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_7'] = x_is_leap_year__mutmut_7 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_8'] = x_is_leap_year__mutmut_8 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_9'] = x_is_leap_year__mutmut_9 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_10'] = x_is_leap_year__mutmut_10 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_11'] = x_is_leap_year__mutmut_11 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_12'] = x_is_leap_year__mutmut_12 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_13'] = x_is_leap_year__mutmut_13 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_14'] = x_is_leap_year__mutmut_14 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_15'] = x_is_leap_year__mutmut_15 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_16'] = x_is_leap_year__mutmut_16 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_17'] = x_is_leap_year__mutmut_17 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_18'] = x_is_leap_year__mutmut_18 # type: ignore # mutmut generated
mutants_x_is_leap_year__mutmut['x_is_leap_year__mutmut_19'] = x_is_leap_year__mutmut_19 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_days_in_month__mutmut)
def days_in_month(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_orig(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_1(year, month):
    if year <= 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_2(year, month):
    if year < 2:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_3(year, month):
    if year < 1:
        raise ValueError(None)
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_4(year, month):
    if year < 1:
        raise ValueError("XXyear must be positiveXX")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_5(year, month):
    if year < 1:
        raise ValueError("YEAR MUST BE POSITIVE")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_6(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 and month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_7(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month <= 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_8(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 2 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_9(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month >= 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_10(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 13:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_11(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError(None)
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_12(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("XXmonth must be between 1 and 12XX")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_13(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("MONTH MUST BE BETWEEN 1 AND 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_14(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = None
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_15(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [32, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_16(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_17(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 32, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_18(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 31, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_19(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 32, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_20(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 31, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_21(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 32, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_22(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 32, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_23(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 31, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_24(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 32, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_25(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 31, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_26(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 32]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_27(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 or is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_28(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month != 2 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_29(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 3 and is_leap_year(year):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_30(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(None):
        return 29
    return lengths[month - 1]

def x_days_in_month__mutmut_31(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 30
    return lengths[month - 1]

def x_days_in_month__mutmut_32(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month + 1]

def x_days_in_month__mutmut_33(year, month):
    if year < 1:
        raise ValueError("year must be positive")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and is_leap_year(year):
        return 29
    return lengths[month - 2]

mutants_x_days_in_month__mutmut['_mutmut_orig'] = x_days_in_month__mutmut_orig # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_1'] = x_days_in_month__mutmut_1 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_2'] = x_days_in_month__mutmut_2 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_3'] = x_days_in_month__mutmut_3 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_4'] = x_days_in_month__mutmut_4 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_5'] = x_days_in_month__mutmut_5 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_6'] = x_days_in_month__mutmut_6 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_7'] = x_days_in_month__mutmut_7 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_8'] = x_days_in_month__mutmut_8 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_9'] = x_days_in_month__mutmut_9 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_10'] = x_days_in_month__mutmut_10 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_11'] = x_days_in_month__mutmut_11 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_12'] = x_days_in_month__mutmut_12 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_13'] = x_days_in_month__mutmut_13 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_14'] = x_days_in_month__mutmut_14 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_15'] = x_days_in_month__mutmut_15 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_16'] = x_days_in_month__mutmut_16 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_17'] = x_days_in_month__mutmut_17 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_18'] = x_days_in_month__mutmut_18 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_19'] = x_days_in_month__mutmut_19 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_20'] = x_days_in_month__mutmut_20 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_21'] = x_days_in_month__mutmut_21 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_22'] = x_days_in_month__mutmut_22 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_23'] = x_days_in_month__mutmut_23 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_24'] = x_days_in_month__mutmut_24 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_25'] = x_days_in_month__mutmut_25 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_26'] = x_days_in_month__mutmut_26 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_27'] = x_days_in_month__mutmut_27 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_28'] = x_days_in_month__mutmut_28 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_29'] = x_days_in_month__mutmut_29 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_30'] = x_days_in_month__mutmut_30 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_31'] = x_days_in_month__mutmut_31 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_32'] = x_days_in_month__mutmut_32 # type: ignore # mutmut generated
mutants_x_days_in_month__mutmut['x_days_in_month__mutmut_33'] = x_days_in_month__mutmut_33 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut: MutantDict = {}  # type: ignore # mutmut generated

@_mutmut_mutated(mutants_x_age_on_date__mutmut)
def age_on_date(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_orig(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_1(birth_date, today=None):
    today = None
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_2(birth_date, today=None):
    today = today and date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_3(birth_date, today=None):
    today = today or date.today()
    if birth_date >= today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_4(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError(None)
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_5(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("XXbirth date cannot be in the futureXX")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_6(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("BIRTH DATE CANNOT BE IN THE FUTURE")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_7(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = None
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_8(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year + birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_9(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) <= (birth_date.month, birth_date.day):
        years -= 1
    return years

def x_age_on_date__mutmut_10(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years = 1
    return years

def x_age_on_date__mutmut_11(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years += 1
    return years

def x_age_on_date__mutmut_12(birth_date, today=None):
    today = today or date.today()
    if birth_date > today:
        raise ValueError("birth date cannot be in the future")
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 2
    return years

mutants_x_age_on_date__mutmut['_mutmut_orig'] = x_age_on_date__mutmut_orig # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_1'] = x_age_on_date__mutmut_1 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_2'] = x_age_on_date__mutmut_2 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_3'] = x_age_on_date__mutmut_3 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_4'] = x_age_on_date__mutmut_4 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_5'] = x_age_on_date__mutmut_5 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_6'] = x_age_on_date__mutmut_6 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_7'] = x_age_on_date__mutmut_7 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_8'] = x_age_on_date__mutmut_8 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_9'] = x_age_on_date__mutmut_9 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_10'] = x_age_on_date__mutmut_10 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_11'] = x_age_on_date__mutmut_11 # type: ignore # mutmut generated
mutants_x_age_on_date__mutmut['x_age_on_date__mutmut_12'] = x_age_on_date__mutmut_12 # type: ignore # mutmut generated
