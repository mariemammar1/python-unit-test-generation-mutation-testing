

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentState:
    source_code: str = ""

    generated_tests: list[str] = field(default_factory=list)

    surviving_mutants: list[dict[str, Any]] = field(default_factory=list)

    mutation_score: float = 0.0

    coverage: float = 0.0

    current_iteration: int = 0

    max_iterations: int = 3

    action_history: list[str] = field(default_factory=list)

    attempted_mutant_ids: list[str] = field(default_factory=list)

    strategy_index: int = 0

    no_improvement_streak: int = 0

    iteration_history: list[dict[str, Any]] = field(default_factory=list)

    stop_reason: str = ""

    exhausted: bool = False
