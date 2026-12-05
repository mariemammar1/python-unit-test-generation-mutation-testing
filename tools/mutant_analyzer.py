
class MutantAnalyzer:
    """
    Analyzes surviving mutants and suggests testing strategies.
    """

    def analyze(self, mutant: dict) -> dict:
        original = mutant.get("original", "")
        mutated = mutant.get("mutated", "")

        strategy = "general_test"

        if ">" in original and ">=" in mutated:
            strategy = "boundary_value_test"

        elif "+" in original and "-" in mutated:
            strategy = "arithmetic_test"

        elif "/" in original and "*" in mutated:
            strategy = "division_test"

        elif "==" in original and "!=" in mutated:
            strategy = "equality_test"

        return {
            "mutant_id": mutant.get("id", "unknown"),
            "original": original,
            "mutated": mutated,
            "suggested_strategy": strategy,
        }
