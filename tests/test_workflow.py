from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from orchestrator.workflow import WorkflowOrchestrator

import pytest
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


def test_workflow_shares_context_between_stages():

    def code_analysis_handler(context):
        return {
            "functions": ["add", "divide"]
        }

    def test_generation_handler(context):

        analysis = context["code_analysis"]

        return {
            "generated_tests": len(analysis["functions"])
        }

    handlers = {
        "code_analysis": code_analysis_handler,
        "initial_test_generation": test_generation_handler,
    }

    # Les autres étapes obligatoires reçoivent des handlers simples.
    for stage in WorkflowOrchestrator.REQUIRED_STAGES:
        if stage not in handlers:
            handlers[stage] = lambda context: {"status": "success"}

    workflow = WorkflowOrchestrator(handlers)

    result = workflow.run()

    assert result["code_analysis"]["functions"] == ["add", "divide"]

    assert result["initial_test_generation"]["generated_tests"] == 2


def test_workflow_fails_if_a_required_handler_is_missing():

    handlers = {
        stage: lambda context: {"status": "success"}
        for stage in WorkflowOrchestrator.REQUIRED_STAGES
    }

    del handlers["mutation_testing"]

    workflow = WorkflowOrchestrator(handlers)

    with pytest.raises(ValueError, match="No handler registered"):
        workflow.run()
