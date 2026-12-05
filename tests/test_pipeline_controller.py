import pytest

from orchestrator.pipeline_controller import PipelineController


def test_controller_allows_iterations_until_limit():

    controller = PipelineController(max_iterations=2)

    assert controller.can_improve() is True

    assert controller.start_iteration() == 1

    assert controller.can_improve() is True

    assert controller.start_iteration() == 2

    assert controller.can_improve() is False


def test_controller_rejects_iteration_after_limit():

    controller = PipelineController(max_iterations=1)

    controller.start_iteration()

    with pytest.raises(RuntimeError):
        controller.start_iteration()


def test_controller_rejects_negative_max_iterations():

    with pytest.raises(ValueError):
        PipelineController(max_iterations=-1)