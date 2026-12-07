

from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_x_add__mutmut: MutantDict = {}  # type: ignore # mutmut generated
@_mutmut_mutated(mutants_x_add__mutmut)
def add(a, b):

    return a + b
def x_add__mutmut_orig(a, b):

    return a + b
def x_add__mutmut_1(a, b):

    return a - b

mutants_x_add__mutmut['_mutmut_orig'] = x_add__mutmut_orig # type: ignore # mutmut generated
mutants_x_add__mutmut['x_add__mutmut_1'] = x_add__mutmut_1 # type: ignore # mutmut generated
mutants_x_subtract__mutmut: MutantDict = {}  # type: ignore # mutmut generated





@_mutmut_mutated(mutants_x_subtract__mutmut)
def subtract(a, b):

    return a - b





def x_subtract__mutmut_orig(a, b):

    return a - b





def x_subtract__mutmut_1(a, b):

    return a + b

mutants_x_subtract__mutmut['_mutmut_orig'] = x_subtract__mutmut_orig # type: ignore # mutmut generated
mutants_x_subtract__mutmut['x_subtract__mutmut_1'] = x_subtract__mutmut_1 # type: ignore # mutmut generated
mutants_x_is_positive__mutmut: MutantDict = {}  # type: ignore # mutmut generated





@_mutmut_mutated(mutants_x_is_positive__mutmut)
def is_positive(x):

    return x > 0





def x_is_positive__mutmut_orig(x):

    return x > 0





def x_is_positive__mutmut_1(x):

    return x >= 0





def x_is_positive__mutmut_2(x):

    return x > 1

mutants_x_is_positive__mutmut['_mutmut_orig'] = x_is_positive__mutmut_orig # type: ignore # mutmut generated
mutants_x_is_positive__mutmut['x_is_positive__mutmut_1'] = x_is_positive__mutmut_1 # type: ignore # mutmut generated
mutants_x_is_positive__mutmut['x_is_positive__mutmut_2'] = x_is_positive__mutmut_2 # type: ignore # mutmut generated

