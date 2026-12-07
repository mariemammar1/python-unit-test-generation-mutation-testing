
import re


class MutantAnalyzer:
    """
    Analyzes surviving mutants and suggests testing strategies.
    """

    @staticmethod
    def _extract_location(mutant: dict) -> str:
        """Extract concise file/line context from a mutant diff header when present."""
        diff = mutant.get("diff", "") or ""
        for line in diff.splitlines():
            if line.startswith("@@"):
                return line.strip()
        return ""

    def analyze(self, mutant: dict) -> dict:
        original = mutant.get("original", "") or ""
        mutated = mutant.get("mutated", "") or ""
        diff = mutant.get("diff", "") or ""

        strategy = "general_test"
        priority = 2

        if (
            (">" in original and ">=" in mutated)
            or (">=" in original and ">" in mutated and "==" not in original)
            or ("<" in original and "<=" in mutated)
            or ("<=" in original and "<" in mutated)
        ):
            strategy = "boundary_value_test"
            priority = 1

        elif re.search(r"\bdef\s+\w+\s*\(.*=", original) and "=" in mutated and original != mutated:
            strategy = "default_value_test"
            priority = 1

        elif (
            ("-=" in original and "=" in mutated and "-=" not in mutated)
            or ("+=" in original and "=" in mutated and "+=" not in mutated)
            or ("*=" in original and "=" in mutated and "*=" not in mutated)
            or ("/=" in original and "=" in mutated and "/=" not in mutated)
            or ("+" in original and "-" in mutated)
            or (re.search(r"(?<![-=<>\w])-(?![>\w])", original) and "+" in mutated)
        ):
            strategy = "arithmetic_test"
            priority = 1

        elif ("/" in original and "*" in mutated) or ("*" in original and "/" in mutated):
            strategy = "division_test"
            priority = 1

        elif (
            ("==" in original and "!=" in mutated)
            or ("!=" in original and "==" in mutated)
            or ("is None" in original and "is not None" in mutated)
            or ("is not None" in original and "is None" in mutated)
        ):
            strategy = "equality_test"
            priority = 1

        elif (
            (" and " in original and " or " in mutated)
            or (" or " in original and " and " in mutated)
            or (" not " in original) ^ (" not " in mutated)
            or ("True" in original and "False" in mutated)
            or ("False" in original and "True" in mutated)
        ):
            strategy = "boolean_logic_test"
            priority = 1

        elif "round(" in original and "round(" in mutated:
            strategy = "precision_rounding_test"
            priority = 1

        elif re.search(r"\braise\s+", original) and (
            "XX" in mutated
            or "(None)" in mutated
            or (original.lower() == mutated.lower() and original != mutated)
        ):
            strategy = "exception_message_test"
            priority = 3

        elif "XX" in mutated and "XX" not in original:
            strategy = "string_literal_test"
            priority = 3

        return {
            "mutant_id": mutant.get("id", "unknown"),
            "original": original,
            "mutated": mutated,
            "diff": diff,
            "location": self._extract_location(mutant),
            "priority": priority,
            "suggested_strategy": strategy,
        }
