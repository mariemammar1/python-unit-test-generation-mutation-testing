from orchestrator.workflow import WorkflowOrchestrator


def test_workflow_executes_stages_in_order():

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

    result = workflow.run()

    assert execution_order == WorkflowOrchestrator.REQUIRED_STAGES

    assert len(result) == len(WorkflowOrchestrator.REQUIRED_STAGES)

    print("Workflow execution order verified!")