
from tools.mutant_analyzer import MutantAnalyzer


def test_analyzer_detects_boundary_mutation():

    analyzer = MutantAnalyzer()

    mutant = {
        "id": "mutant_1",
        "original": "x > 0",
        "mutated": "x >= 0",
    }

    result = analyzer.analyze(mutant)

    assert result["mutant_id"] == "mutant_1"
    assert result["suggested_strategy"] == "boundary_value_test"


def test_analyzer_detects_arithmetic_mutation():

    analyzer = MutantAnalyzer()

    mutant = {
        "id": "mutant_2",
        "original": "a + b",
        "mutated": "a - b",
    }

    result = analyzer.analyze(mutant)

    assert result["suggested_strategy"] == "arithmetic_test"


def test_analyzer_detects_division_mutation():

    analyzer = MutantAnalyzer()

    mutant = {
        "id": "mutant_3",
        "original": "a / b",
        "mutated": "a * b",
    }

    result = analyzer.analyze(mutant)

    assert result["suggested_strategy"] == "division_test"


def test_analyzer_uses_general_strategy_for_unknown_mutation():

    analyzer = MutantAnalyzer()

    mutant = {
        "id": "mutant_4",
        "original": "x",
        "mutated": "y",
    }

    result = analyzer.analyze(mutant)

    assert result["suggested_strategy"] == "general_test"
