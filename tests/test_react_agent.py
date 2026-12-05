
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
