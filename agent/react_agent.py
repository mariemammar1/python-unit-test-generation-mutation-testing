
from agent.state import AgentState
from tools.mutant_analyzer import MutantAnalyzer
from agent.test_improvement_agent import TestImprovementAgent

class ReactAgent:
    def __init__(self):
        self.mutant_analyzer = MutantAnalyzer()
        self.test_improvement_agent = TestImprovementAgent()

    def decide_action(self, state: AgentState) -> str:
        if len(state.surviving_mutants) == 0:
            return "stop"

        if state.current_iteration >= state.max_iterations:
            return "stop"

        return "analyze_mutants"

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
