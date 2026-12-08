
from typing import Any

from agent.state import AgentState
from tools.mutant_analyzer import MutantAnalyzer
from agent.test_improvement_agent import TestImprovementAgent


class ReactAgent:
    STRATEGY_MODES = (
        "targeted_mutants",
        "boundary_and_edge_cases",
        "state_and_exception_paths",
    )

    def __init__(self):
        self.mutant_analyzer = MutantAnalyzer()
        self.test_improvement_agent = TestImprovementAgent()

    def decide_action(self, state: AgentState) -> str:
        if len(state.surviving_mutants) == 0:
            return "stop"

        if state.current_iteration >= state.max_iterations:
            return "stop"

        if state.exhausted:
            return "stop"

        return "analyze_mutants"

    def current_strategy_mode(self, state: AgentState) -> str:
        return self.STRATEGY_MODES[state.strategy_index % len(self.STRATEGY_MODES)]

    def think(self, state: AgentState) -> dict[str, Any]:
        """Evaluate current state and produce an explicit Thought + next Action."""
        action = self.decide_action(state)
        surviving_count = len(state.surviving_mutants)
        attempted_set = set(state.attempted_mutant_ids)
        unattempted_count = sum(
            1
            for mutant in state.surviving_mutants
            if mutant.get("id", "unknown") not in attempted_set
        )
        strategy_mode = self.current_strategy_mode(state)

        if action == "stop":
            reason = self.determine_stop_reason(state)
            thought = (
                f"Stopping ReAct loop ({reason}): surviving_mutants={surviving_count}, "
                f"iteration={state.current_iteration}/{state.max_iterations}."
            )
        else:
            thought = (
                f"Iteration {state.current_iteration + 1}/{state.max_iterations}: "
                f"{surviving_count} surviving mutants ({unattempted_count} unattempted). "
                f"Using strategy '{strategy_mode}'."
            )

        state.action_history.append(f"thought:{action}:{strategy_mode}")
        return {
            "action": action,
            "strategy_mode": strategy_mode,
            "surviving_count": surviving_count,
            "unattempted_count": unattempted_count,
            "remaining_budget": max(0, state.max_iterations - state.current_iteration),
            "thought": thought,
        }

    def analyze_surviving_mutants(self, state: AgentState) -> list[dict]:
        analyses = []

        for mutant in state.surviving_mutants:
            analysis = self.mutant_analyzer.analyze(mutant)
            analyses.append(analysis)

        state.action_history.append("analyze_mutants")

        return analyses

    def analyze_and_prepare_improvements(
        self, state: AgentState
    ) -> list[dict]:

        analyses = self.analyze_surviving_mutants(state)

        instructions = (
            self.test_improvement_agent
            .generate_improvement_instructions(analyses)
        )

        state.action_history.append("prepare_test_improvements")

        return instructions

    def select_target_instructions(
        self,
        state: AgentState,
        max_targets: int = 3,
    ) -> tuple[list[dict], str]:
        """Select prioritized, diverse, unattempted surviving mutants aligned with current strategy."""
        all_instructions = self.analyze_and_prepare_improvements(state)
        strategy_mode = self.current_strategy_mode(state)
        attempted_set = set(state.attempted_mutant_ids)

        preferred_strategies_by_mode = {
            "targeted_mutants": {
                "boundary_value_test",
                "default_value_test",
                "arithmetic_test",
                "division_test",
                "equality_test",
                "boolean_logic_test",
                "precision_rounding_test",
                "general_test",
            },
            "boundary_and_edge_cases": {
                "boundary_value_test",
                "default_value_test",
                "precision_rounding_test",
                "division_test",
                "arithmetic_test",
            },
            "state_and_exception_paths": {
                "exception_message_test",
                "string_literal_test",
                "boolean_logic_test",
                "equality_test",
                "general_test",
            },
        }
        preferred = preferred_strategies_by_mode.get(strategy_mode, set())

        def sort_key(item: dict) -> tuple[int, int, int]:
            mutant_id = item.get("mutant_id", "unknown")
            already_tried = 1 if mutant_id in attempted_set else 0
            strategy_mismatch = 0 if item.get("strategy") in preferred else 1
            priority = int(item.get("priority", 2))
            return (already_tried, strategy_mismatch, priority)

        ordered = sorted(all_instructions, key=sort_key)

        # Diversify across distinct original lines first (e.g. avoid 3 variants of the exact same raise statement)
        selected: list[dict] = []
        seen_signatures: set[tuple[str, str]] = set()
        deferred: list[dict] = []
        for item in ordered:
            sig = ((item.get("original") or "").strip(), item.get("strategy", ""))
            if sig[0] and sig in seen_signatures:
                deferred.append(item)
                continue
            seen_signatures.add(sig)
            selected.append(item)
            if len(selected) >= max_targets:
                break

        for item in deferred:
            if len(selected) >= max_targets:
                break
            selected.append(item)

        return selected[:max_targets], strategy_mode

    def observe_iteration_result(
        self,
        state: AgentState,
        *,
        iteration: int,
        strategy_mode: str,
        targeted_mutant_ids: list[str],
        valid: bool,
        improved: bool,
        mutants_killed_delta: int,
        coverage_delta: float,
        mutation_score_delta: float,
        new_tests_generated: int,
        new_tests_kept: int,
        reason: str,
        tests_executed: bool = True,
        candidate_diagnostics: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Record Observation for an iteration and adapt strategy or stop condition."""
        if valid and tests_executed:
            for mutant_id in targeted_mutant_ids:
                if mutant_id and mutant_id not in state.attempted_mutant_ids:
                    state.attempted_mutant_ids.append(mutant_id)

        if improved:
            state.no_improvement_streak = 0
        else:
            state.no_improvement_streak += 1
            state.strategy_index = (state.strategy_index + 1) % len(self.STRATEGY_MODES)

        surviving_ids = {
            m.get("id", "unknown")
            for m in state.surviving_mutants
            if m.get("id")
        }
        all_attempted = bool(surviving_ids) and surviving_ids.issubset(
            set(state.attempted_mutant_ids)
        )
        if (
            not improved
            and state.no_improvement_streak >= len(self.STRATEGY_MODES)
            and (all_attempted or not surviving_ids)
        ):
            state.exhausted = True
            state.stop_reason = "no_improvement_possible"

        record = {
            "iteration": iteration,
            "strategy_mode": strategy_mode,
            "targeted_mutant_ids": list(targeted_mutant_ids),
            "valid": valid,
            "improved": improved,
            "mutants_killed_delta": mutants_killed_delta,
            "coverage_delta": round(coverage_delta, 2),
            "mutation_score_delta": round(mutation_score_delta, 2),
            "new_tests_generated": new_tests_generated,
            "new_tests_kept": new_tests_kept,
            "reason": reason,
            "candidate_diagnostics": candidate_diagnostics or {},
        }
        state.iteration_history.append(record)
        state.action_history.append(
            f"observe:iter={iteration}:improved={improved}:reason={reason}"
        )
        return record

    def determine_stop_reason(self, state: AgentState) -> str:
        if len(state.surviving_mutants) == 0:
            state.stop_reason = "no_surviving_mutants"
        elif state.exhausted or state.stop_reason == "no_improvement_possible":
            state.stop_reason = "no_improvement_possible"
        elif state.current_iteration >= state.max_iterations:
            state.stop_reason = "max_iterations_reached"
        elif not state.stop_reason:
            state.stop_reason = "completed"
        return state.stop_reason

    def update_state_from_mutation_results(
        self,
        state: AgentState,
        mutation_results: dict,
    ) -> AgentState:
        """
        Update the agent state using real mutation testing results.
        Preserve mutant details for analysis by the ReactAgent.
        """

        if mutation_results.get("success") is False:
            detail = (
                mutation_results.get("error")
                or mutation_results.get("output")
                or "unknown error"
            )
            raise RuntimeError(f"Mutation testing failed: {detail}")

        state.surviving_mutants = mutation_results["surviving_mutants"]

        total = mutation_results["total"]
        killed = mutation_results["killed"]

        if total > 0:
            state.mutation_score = (killed / total) * 100
        else:
            state.mutation_score = 0.0

        state.action_history.append("load_mutation_results")

        return state
