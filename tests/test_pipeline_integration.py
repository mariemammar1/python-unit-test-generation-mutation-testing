
from orchestrator.workflow import WorkflowOrchestrator
from orchestrator.pipeline_controller import PipelineController


def test_workflow_and_controller_work_together():

    execution_order = []

    def create_handler(stage_name):
        def handler(context):
            execution_order.append(stage_name)
            return {"status": "success"}

        return handler

    handlers = {
        stage: create_handler(stage)
        for stage in WorkflowOrchestrator.REQUIRED_STAGES
    }

    workflow = WorkflowOrchestrator(handlers)

    controller = PipelineController(max_iterations=2)

    # Exécution initiale du pipeline
    workflow.run()

    # Boucle d'amélioration contrôlée
    while controller.can_improve():

        iteration = controller.start_iteration()

        print(f"Starting improvement iteration {iteration}")

        workflow.run({
            "iteration": iteration
        })

    # Le pipeline initial et les 2 améliorations
    expected_runs = 1 + controller.max_iterations

    expected_stages = (
        WorkflowOrchestrator.REQUIRED_STAGES * expected_runs
    )

    assert execution_order == expected_stages

    assert controller.current_iteration == 2

    assert controller.can_improve() is False
