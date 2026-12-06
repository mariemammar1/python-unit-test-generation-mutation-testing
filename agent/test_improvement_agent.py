class TestImprovementAgent:
    STRATEGY_INSTRUCTIONS = {
        "boundary_value_test": (
            "Add tests using values just below, at, "
            "and just above the boundary."
        ),
        "arithmetic_test": (
            "Add tests with different operand values "
            "and verify the arithmetic result."
        ),
        "division_test": (
            "Add tests for normal division, zero denominator, "
            "and boundary values."
        ),
        "equality_test": (
            "Add tests for equal and different values "
            "to distinguish equality behavior."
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

            instructions.append(item)

        return instructions