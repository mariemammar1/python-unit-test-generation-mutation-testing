class TestImprovementAgent:
    STRATEGY_INSTRUCTIONS = {
        "boundary_value_test": (
            "Add tests using values just below, at, "
            "and just above the boundary (e.g., negative, zero, exact limit, limit + 1)."
        ),
        "arithmetic_test": (
            "Add tests with different non-zero, non-canceling operand values "
            "and verify the exact arithmetic result."
        ),
        "division_test": (
            "Add tests for normal division, zero denominator, "
            "and boundary values."
        ),
        "equality_test": (
            "Add tests for equal, unequal, empty, and None values "
            "to distinguish equality behavior."
        ),
        "boolean_logic_test": (
            "Add tests covering true/false and false/true branch combinations "
            "to distinguish logical operators or negations."
        ),
        "precision_rounding_test": (
            "Add tests with inputs producing more than 2 decimal places "
            "and assert the exact rounded output."
        ),
        "default_value_test": (
            "Add a test calling the function or constructor without optional parameter(s) "
            "and assert the default value or initial state."
        ),
        "exception_message_test": (
            "Verify raised exceptions AND assert a specific substring of the original error message "
            "with pytest.raises(..., match=...) so empty/None/mutated messages fail."
        ),
        "string_literal_test": (
            "Assert exact returned string values, keys, or error substrings affected by the literal."
        ),
        "general_test": (
            "Analyze the mutant and propose a test that "
            "distinguishes original and mutated behavior."
        ),
    }

    def generate_improvement_instructions(
        self, analyses: list[dict]
    ) -> list[dict]:

        instructions = []

        for analysis in analyses:
            strategy = analysis.get(
                "suggested_strategy", "general_test"
            )

            instruction = self.STRATEGY_INSTRUCTIONS.get(
                strategy,
                self.STRATEGY_INSTRUCTIONS["general_test"]
            )

            item = {
                "mutant_id": analysis.get("mutant_id", "unknown"),
                "strategy": strategy,
                "instruction": instruction,
            }
            if analysis.get("original"):
                item["original"] = analysis["original"]
            if analysis.get("mutated"):
                item["mutated"] = analysis["mutated"]
            if analysis.get("diff"):
                item["diff"] = analysis["diff"]
            if analysis.get("location"):
                item["location"] = analysis["location"]
            if "priority" in analysis:
                item["priority"] = analysis["priority"]

            instructions.append(item)

        return instructions
