
from unittest.mock import patch, MagicMock

from tools.mutation_tool import MutationTool


def test_mutation_tool_runs_mutmut():
    tool = MutationTool()

    mock_process = MagicMock()
    mock_process.returncode = 0
    mock_process.stdout = "Mutation testing completed"
    mock_process.stderr = ""

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=mock_process,
    ) as mock_run:

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    mock_run.assert_called_once()

    assert result["success"] is True
    assert "Mutation testing completed" in result["output"]


def test_mutation_tool_returns_mutation_statistics():
    tool = MutationTool()

    mock_process = MagicMock()
    mock_process.returncode = 0
    mock_process.stdout = (
        "Killed: 8\n"
        "Survived: 2\n"
        "Total: 10\n"
    )
    mock_process.stderr = ""

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=mock_process,
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["killed"] == 8
    assert result["survived"] == 2
    assert result["total"] == 10


def test_mutation_tool_handles_mutmut_failure():
    tool = MutationTool()

    mock_process = MagicMock()
    mock_process.returncode = 1
    mock_process.stdout = ""
    mock_process.stderr = "mutmut execution failed"

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=mock_process,
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["success"] is False
    assert "mutmut execution failed" in result["output"]
