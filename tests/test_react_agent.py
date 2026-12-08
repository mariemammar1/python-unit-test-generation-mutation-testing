
import pytest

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

def test_update_state_from_mutation_results():
    agent = ReactAgent()
    state = AgentState()

    mutation_results = {
        "success": True,
        "killed": 2,
        "survived": 2,
        "total": 4,
        "surviving_mutants": [
            {
                "id": "subject.calculator.x_is_positive__mutmut_1",
                "original": "return x > 0",
                "mutated": "return x >= 0",
                "diff": "- return x > 0\n+ return x >= 0",
                "success": True,
            },
            {
                "id": "subject.calculator.x_is_positive__mutmut_2",
                "original": "return x > 0",
                "mutated": "return x > 1",
                "diff": "- return x > 0\n+ return x > 1",
                "success": True,
            },
        ],
        "output": "Mutation testing completed",
    }

    updated_state = agent.update_state_from_mutation_results(
        state,
        mutation_results,
    )

    assert len(updated_state.surviving_mutants) == 2
    assert updated_state.surviving_mutants[0]["id"] == (
        "subject.calculator.x_is_positive__mutmut_1"
    )
    assert updated_state.mutation_score == 50.0
    assert "load_mutation_results" in updated_state.action_history


def test_update_state_with_zero_mutants():
    agent = ReactAgent()
    state = AgentState()

    mutation_results = {
        "success": True,
        "killed": 0,
        "survived": 0,
        "total": 0,
        "surviving_mutants": [],
        "output": "No mutants generated",
    }

    updated_state = agent.update_state_from_mutation_results(
        state,
        mutation_results,
    )

    assert updated_state.surviving_mutants == []
    assert updated_state.mutation_score == 0.0


def test_failed_mutation_results_do_not_clear_react_state():
    agent = ReactAgent()
    existing_mutants = [{"id": "module.fn__mutmut_1"}]
    state = AgentState(surviving_mutants=existing_mutants, mutation_score=50.0)

    with pytest.raises(RuntimeError, match="Mutation testing failed"):
        agent.update_state_from_mutation_results(
            state,
            {
                "success": False,
                "error": "mutmut process failed",
                "killed": 0,
                "survived": 0,
                "total": 0,
                "surviving_mutants": [],
            },
        )

    assert state.surviving_mutants == existing_mutants
    assert state.mutation_score == 50.0

def test_integration_mutation_results_to_improvement_instructions():
    agent = ReactAgent()
    state = AgentState(
        current_iteration=1,
        max_iterations=3,
    )

    # Simulation des résultats réels retournés par MutationTool
    mutation_results = {
        "success": True,
        "killed": 2,
        "survived": 2,
        "total": 4,
        "surviving_mutants": [
            {
                "id": "subject.calculator.x_is_positive__mutmut_1",
                "original": "return x > 0",
                "mutated": "return x >= 0",
                "diff": "- return x > 0\n+ return x >= 0",
                "success": True,
            },
            {
                "id": "subject.calculator.x_is_positive__mutmut_2",
                "original": "return x > 0",
                "mutated": "return x > 1",
                "diff": "- return x > 0\n+ return x > 1",
                "success": True,
            },
        ],
        "output": "Mutation testing completed",
    }

    # Étape 1 : charger les résultats dans l'état de l'agent
    agent.update_state_from_mutation_results(
        state,
        mutation_results,
    )

    # Étape 2 : décider si une amélioration est nécessaire
    action = agent.decide_action(state)

    assert action == "analyze_mutants"
    assert state.mutation_score == 50.0

    # Étape 3 : analyser les mutants et préparer les instructions
    instructions = agent.analyze_and_prepare_improvements(state)

    # Vérifier que les deux mutants ont été analysés
    assert len(instructions) == 2

    # Premier mutant : x > 0 devient x >= 0
    assert instructions[0]["mutant_id"] == (
        "subject.calculator.x_is_positive__mutmut_1"
    )
    assert instructions[0]["strategy"] == "boundary_value_test"
    assert "boundary" in instructions[0]["instruction"]

    # Deuxième mutant : x > 0 devient x > 1
    assert instructions[1]["mutant_id"] == (
        "subject.calculator.x_is_positive__mutmut_2"
    )
    assert instructions[1]["strategy"] == "general_test"

    # Vérifier l'historique des actions de l'agent
    assert state.action_history == [
        "load_mutation_results",
        "analyze_mutants",
        "prepare_test_improvements",
    ]
