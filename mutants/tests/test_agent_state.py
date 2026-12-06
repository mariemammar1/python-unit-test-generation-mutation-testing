
from agent.state import AgentState


def test_agent_state_initializes_with_default_values():

    state = AgentState()

    assert state.source_code == ""
    assert state.generated_tests == []
    assert state.surviving_mutants == []
    assert state.mutation_score == 0.0
    assert state.current_iteration == 0
    assert state.max_iterations == 3
    assert state.action_history == []


def test_agent_state_stores_mutation_results():

    state = AgentState(
        surviving_mutants=[
            {"id": "mutant_1", "description": "Changed > to >="},
            {"id": "mutant_2", "description": "Removed division"},
        ],
        mutation_score=75.0,
        current_iteration=1,
    )

    assert len(state.surviving_mutants) == 2
    assert state.mutation_score == 75.0
    assert state.current_iteration == 1


def test_agent_states_have_independent_lists():

    state1 = AgentState()
    state2 = AgentState()

    state1.action_history.append("analyze_mutants")

    assert state1.action_history == ["analyze_mutants"]
    assert state2.action_history == []
