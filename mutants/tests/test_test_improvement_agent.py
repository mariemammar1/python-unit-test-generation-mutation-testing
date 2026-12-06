from agent.test_improvement_agent import TestImprovementAgent


def test_generates_boundary_improvement_instruction():
    agent = TestImprovementAgent()

    analyses = [
        {
            "mutant_id": "mutant_1",
            "suggested_strategy": "boundary_value_test",
        }
    ]

    result = agent.generate_improvement_instructions(analyses)

    assert len(result) == 1
    assert result[0]["mutant_id"] == "mutant_1"
    assert result[0]["strategy"] == "boundary_value_test"
    assert "boundary" in result[0]["instruction"]


def test_generates_multiple_improvement_instructions():
    agent = TestImprovementAgent()

    analyses = [
        {
            "mutant_id": "mutant_1",
            "suggested_strategy": "boundary_value_test",
        },
        {
            "mutant_id": "mutant_2",
            "suggested_strategy": "arithmetic_test",
        },
    ]

    result = agent.generate_improvement_instructions(analyses)

    assert len(result) == 2
    assert result[0]["strategy"] == "boundary_value_test"
    assert result[1]["strategy"] == "arithmetic_test"


def test_unknown_strategy_uses_general_instruction():
    agent = TestImprovementAgent()

    analyses = [
        {
            "mutant_id": "mutant_3",
            "suggested_strategy": "unknown_strategy",
        }
    ]

    result = agent.generate_improvement_instructions(analyses)

    assert result[0]["strategy"] == "unknown_strategy"
    assert "distinguishes" in result[0]["instruction"]


def test_empty_analyses_returns_empty_list():
    agent = TestImprovementAgent()

    result = agent.generate_improvement_instructions([])

    assert result == []