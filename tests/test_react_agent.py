
from agent.react_agent import ReactAgent
from agent.state import AgentState


def test_agent_stops_when_no_mutants_survive():

    agent = ReactAgent()

    state = AgentState(
        surviving_mutants=[],
        current_iteration=0,
        max_iterations=3,
    )

    assert agent.decide_action(state) == "stop"


def test_agent_analyzes_mutants_when_improvement_is_allowed():

    agent = ReactAgent()

    state = AgentState(
        surviving_mutants=[
            {"id": "mutant_1"},
            {"id": "mutant_2"},
        ],
        current_iteration=1,
        max_iterations=3,
    )

    assert agent.decide_action(state) == "analyze_mutants"


def test_agent_stops_when_iteration_limit_is_reached():

    agent = ReactAgent()

    state = AgentState(
        surviving_mutants=[
            {"id": "mutant_1"},
        ],
        current_iteration=3,
        max_iterations=3,
    )

    assert agent.decide_action(state) == "stop"

def test_agent_analyzes_surviving_mutants():
    from agent.react_agent import ReactAgent
    from agent.state import AgentState

    state = AgentState(
        surviving_mutants=[
            {
                "id": "mutant_1",
                "original": "x > 0",
                "mutated": "x >= 0",
            },
            {
                "id": "mutant_2",
                "original": "a + b",
                "mutated": "a - b",
            },
        ]
    )

    agent = ReactAgent()
    results = agent.analyze_surviving_mutants(state)

    assert len(results) == 2
    assert results[0]["suggested_strategy"] == "boundary_value_test"
    assert results[1]["suggested_strategy"] == "arithmetic_test"
    assert state.action_history == ["analyze_mutants"]


def test_agent_returns_empty_analysis_without_mutants():
    from agent.react_agent import ReactAgent
    from agent.state import AgentState

    state = AgentState()
    agent = ReactAgent()

    results = agent.analyze_surviving_mutants(state)

    assert results == []
    assert state.action_history == ["analyze_mutants"]
def test_agent_analyzes_mutants_and_prepares_improvements():
    from agent.react_agent import ReactAgent
    from agent.state import AgentState

    state = AgentState(
        surviving_mutants=[
            {
                "id": "mutant_1",
                "original": "x > 0",
                "mutated": "x >= 0",
            },
            {
                "id": "mutant_2",
                "original": "a + b",
                "mutated": "a - b",
            },
        ]
    )

    agent = ReactAgent()

    instructions = agent.analyze_and_prepare_improvements(state)

    assert len(instructions) == 2

    assert instructions[0]["mutant_id"] == "mutant_1"
    assert instructions[0]["strategy"] == "boundary_value_test"
    assert "boundary" in instructions[0]["instruction"]

    assert instructions[1]["mutant_id"] == "mutant_2"
    assert instructions[1]["strategy"] == "arithmetic_test"

    assert state.action_history == [
        "analyze_mutants",
        "prepare_test_improvements",
    ]