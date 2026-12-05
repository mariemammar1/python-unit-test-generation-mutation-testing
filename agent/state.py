
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentState:
    source_code: str = ""

    generated_tests: list[str] = field(default_factory=list)

    surviving_mutants: list[dict[str, Any]] = field(default_factory=list)

    mutation_score: float = 0.0

    current_iteration: int = 0

    max_iterations: int = 3

    action_history: list[str] = field(default_factory=list)
