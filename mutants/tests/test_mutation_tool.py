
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

    mutant_1_process = create_mock_process(
        stdout=(
            "--- original.py\n"
            "+++ mutated.py\n"
            "-    return x > 0\n"
            "+    return x >= 0\n"
        )
    )

    mutant_2_process = create_mock_process(
        stdout=(
            "--- original.py\n"
            "+++ mutated.py\n"
            "-    return x > 0\n"
            "+    return x > 1\n"
        )
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[
            run_process,
            results_process,
            mutant_1_process,
            mutant_2_process,
        ],
    ):

        result = tool.run_mutation_testing(
            project_dir="D:/projet_test"
        )

    assert result["killed"] == 2
    assert result["survived"] == 2
    assert result["total"] == 4

    assert len(result["surviving_mutants"]) == 2

    mutant_ids = [
        mutant["id"]
        for mutant in result["surviving_mutants"]
    ]

    assert (
        "subject.calculator.x_is_positive__mutmut_1"
        in mutant_ids
    )

    assert result["surviving_mutants"][0]["original"] == "return x > 0"
    assert result["surviving_mutants"][0]["mutated"] == "return x >= 0"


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


def test_get_mutant_details_extracts_original_and_mutated_code():
    tool = MutationTool()

    mock_process = MagicMock()
    mock_process.returncode = 0
    mock_process.stdout = (
        "# subject.calculator.x_is_positive__mutmut_1: survived\n"
        "--- src/subject/calculator.py\n"
        "+++ src/subject/calculator.py\n"
        "@@ -1,2 +1,2 @@\n"
        " def is_positive(x):\n"
        "-    return x > 0\n"
        "+    return x >= 0\n"
    )
    mock_process.stderr = ""

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=mock_process,
    ):
        result = tool.get_mutant_details(
            project_dir="D:/projet_test",
            mutant_id="subject.calculator.x_is_positive__mutmut_1",
        )

    assert result["success"] is True
    assert result["original"] == "return x > 0"
    assert result["mutated"] == "return x >= 0"


def test_get_mutant_details_handles_failure():
    tool = MutationTool()

    mock_process = MagicMock()
    mock_process.returncode = 1
    mock_process.stdout = ""
    mock_process.stderr = "mutmut show failed"

    with patch(
        "tools.mutation_tool.subprocess.run",
        return_value=mock_process,
    ):
        result = tool.get_mutant_details(
            project_dir="D:/projet_test",
            mutant_id="unknown_mutant",
        )

    assert result["success"] is False


    assert result["diff"] == "mutmut show failed"


