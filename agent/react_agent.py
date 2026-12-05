
from agent.state import AgentState


class ReactAgent:
    """
    Makes decisions based on the current testing state.
    """

    def decide_action(self, state: AgentState) -> str:
        """
        Decides whether mutant analysis or stopping is needed.
        """

        if len(state.surviving_mutants) == 0:
            return "stop"

        if state.current_iteration >= state.max_iterations:
            return "stop"

        return "analyze_mutants"
