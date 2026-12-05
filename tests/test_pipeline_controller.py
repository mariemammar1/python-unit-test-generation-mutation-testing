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

def test_controller_stops_when_no_mutants_survive():

    controller = PipelineController(max_iterations=3)

    assert controller.should_continue(0) is False


def test_controller_continues_when_mutants_survive():

    controller = PipelineController(max_iterations=3)

    assert controller.should_continue(5) is True


def test_controller_stops_when_iteration_limit_is_reached():

    controller = PipelineController(max_iterations=1)

    controller.start_iteration()

    assert controller.should_continue(5) is False


def test_controller_rejects_negative_surviving_mutants():

    controller = PipelineController(max_iterations=3)

    with pytest.raises(ValueError):
        controller.should_continue(-1)
