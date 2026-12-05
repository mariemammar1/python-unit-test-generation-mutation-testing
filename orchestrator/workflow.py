from typing import Any, Callable


class WorkflowOrchestrator:
    """
    Controls the deterministic testing pipeline.

    The orchestrator guarantees that mandatory stages
    are executed in the predefined order.
    """

    REQUIRED_STAGES = [
        "code_analysis",
        "initial_test_generation",
        "test_validation",
        "pytest_execution",
        "coverage_measurement",
        "mutation_testing",
        "final_report",
    ]

    def __init__(
        self,
        stage_handlers: dict[str, Callable[[dict[str, Any]], Any]],
    ):
        self.stage_handlers = stage_handlers

    def run(self, initial_context: dict[str, Any] | None = None):
        """
        Executes every mandatory stage in the predefined order.
        """

        context = initial_context or {}

        for stage in self.REQUIRED_STAGES:

            if stage not in self.stage_handlers:
                raise ValueError(
                    f"No handler registered for stage: {stage}"
                )

            print(f"\n[WORKFLOW] Starting stage: {stage}")

            handler = self.stage_handlers[stage]

            result = handler(context)

            context[stage] = result

            print(f"[WORKFLOW] Completed stage: {stage}")

        return context