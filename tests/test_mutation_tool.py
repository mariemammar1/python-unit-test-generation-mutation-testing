
from unittest.mock import patch, MagicMock

from tools.mutation_tool import MutationTool


def create_mock_process(returncode=0, stdout="", stderr=""):
    process = MagicMock()
    process.returncode = returncode
    process.stdout = stdout
    process.stderr = stderr
    return process


def test_mutation_tool_runs_mutmut():
    tool = MutationTool()

    run_process = create_mock_process(
        stdout="Mutation testing completed"
    )

    results_process = create_mock_process(
        stdout=""
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_process, results_process],
    ) as mock_run:

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert mock_run.call_count == 2
    assert result["success"] is True
    assert "Mutation testing completed" in result["output"]


def test_mutation_tool_returns_mutation_statistics():
    tool = MutationTool()

    run_process = create_mock_process(
        stdout=(
            "Running mutation testing\n"
            "4/4 🎉 2 🫥 0 ⏰ 0 🤔 0 🙁 2 🔇 0 🧙 0"
        )
    )

    results_process = create_mock_process(
        stdout=(
            "subject.calculator.x_is_positive__mutmut_1: survived\n"
            "subject.calculator.x_is_positive__mutmut_2: survived"
        )
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_process, results_process],
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["killed"] == 2
    assert result["survived"] == 2
    assert result["total"] == 4

    assert len(result["surviving_mutants"]) == 2

    assert (
        "subject.calculator.x_is_positive__mutmut_1"
        in result["surviving_mutants"]
    )


def test_mutation_tool_handles_mutmut_failure():
    tool = MutationTool()

    run_process = create_mock_process(
        returncode=1,
        stderr="mutmut execution failed",
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=run_process,
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["success"] is False
    assert result["survived"] == 0
    assert result["surviving_mutants"] == []
    assert "mutmut execution failed" in result["output"]


def test_mutation_tool_returns_empty_survivors_when_all_killed():
    tool = MutationTool()

    run_process = create_mock_process(
        stdout="Running mutation testing\n4/4 🎉 4 🫥 0 ⏰ 0 🤔 0 🙁 0"
    )

    results_process = create_mock_process(
        stdout=""
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_process, results_process],
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["killed"] == 4
    assert result["survived"] == 0
    assert result["surviving_mutants"] == []
