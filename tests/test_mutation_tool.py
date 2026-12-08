
from pathlib import Path
from unittest.mock import patch, MagicMock
import json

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
            "subject.calculator.x_is_positive__mutmut_0: killed\n"
            "subject.calculator.x_is_positive__mutmut_1: survived\n"
            "subject.calculator.x_is_positive__mutmut_2: survived\n"
            "subject.calculator.x_is_positive__mutmut_3: killed"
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
    assert result["analysis_complete"] is True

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
        stdout=(
            "subject.calculator.x_is_positive__mutmut_1: killed\n"
            "subject.calculator.x_is_positive__mutmut_2: killed\n"
            "subject.calculator.x_is_positive__mutmut_3: killed\n"
            "subject.calculator.x_is_positive__mutmut_4: killed"
        )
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
    assert result["total"] == 4
    assert result["analysis_complete"] is True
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


def test_mutation_tool_counts_non_killed_mutmut_statuses_separately():
    tool = MutationTool()
    run_process = create_mock_process(stdout="10/10")
    statuses = [
        "module.fn__mutmut_1: killed",
        "module.fn__mutmut_2: survived",
        "module.fn__mutmut_3: no tests",
        "module.fn__mutmut_4: skipped",
        "module.fn__mutmut_5: timeout",
        "module.fn__mutmut_6: suspicious",
        "module.fn__mutmut_7: not checked",
        "module.fn__mutmut_8: check was interrupted by user",
        "module.fn__mutmut_9: caught by type check",
        "module.fn__mutmut_10: segfault",
    ]
    results_process = create_mock_process(stdout="\n".join(statuses))
    show_process = create_mock_process(stdout="- old\n+ new")

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_process, results_process, show_process],
    ) as mock_run:
        result = tool.run_mutation_testing("D:/project")

    assert mock_run.call_args_list[1].args[0] == [
        "mutmut",
        "results",
        "--all",
        "true",
    ]
    assert result["killed"] == 1
    assert result["survived"] == 1
    assert result["total"] == 10
    assert result["no_tests"] == 1
    assert result["skipped"] == 1
    assert result["timeout"] == 1
    assert result["suspicious"] == 1
    assert result["not_checked"] == 1
    assert result["interrupted"] == 1
    assert result["caught_by_type_check"] == 1
    assert result["segfault"] == 1
    assert result["analysis_complete"] is False
    assert result["success"] is True


def test_module_mutation_uses_private_config_and_preserves_project_data(tmp_path):
    source = tmp_path / "pkg" / "calculator.py"
    test_file = tmp_path / "tests" / "generated" / "test_calculator_ai.py"
    source.parent.mkdir(parents=True)
    test_file.parent.mkdir(parents=True)
    source.write_text("def add(a, b): return a + b\n", encoding="utf-8")
    test_file.write_text(
        "from pkg.calculator import add\n",
        encoding="utf-8",
    )
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\npythonpath = ["."]\n\n'
        '[tool.mutmut]\nsource_paths = ["src/subject"]\n'
        'pytest_add_cli_args_test_selection = ["tests/old_test.py"]\n',
        encoding="utf-8",
    )
    original_config = (tmp_path / "pyproject.toml").read_text(encoding="utf-8")
    history_file = tmp_path / "data" / "runs" / "old-run" / "report.json"
    history_file.parent.mkdir(parents=True)
    history_file.write_text("preserve", encoding="utf-8")
    mutant_source = tmp_path / "mutants" / "pkg" / "calculator.py"
    mutant_source.parent.mkdir(parents=True)
    mutant_source.write_text("old mutant", encoding="utf-8")

    tool = MutationTool()
    run_process = create_mock_process(stdout="1/1")
    results_process = create_mock_process(
        stdout="pkg.calculator.add__mutmut_1: killed"
    )

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_process, results_process],
    ) as mock_run:
        result = tool.run_mutation_testing(
            tmp_path,
            source_file=source,
            test_file=test_file,
        )

    mutation_cwd = Path(mock_run.call_args_list[0].kwargs["cwd"])
    isolated_config = (mutation_cwd / "pyproject.toml").read_text(
        encoding="utf-8"
    )
    assert mutation_cwd != tmp_path
    assert f"only_mutate = [{json.dumps(str(Path('pkg') / 'calculator.py'))}]" in isolated_config
    assert (
        'pytest_add_cli_args_test_selection = '
        '["tests/generated/test_calculator_ai.py"]'
    ) in isolated_config
    assert "tests/old_test.py" not in isolated_config
    assert (tmp_path / "pyproject.toml").read_text(encoding="utf-8") == original_config
    assert not (mutation_cwd / "data" / "runs").exists()
    assert not (mutation_cwd / "mutants" / "pkg" / "calculator.py").exists()
    assert history_file.read_text(encoding="utf-8") == "preserve"
    assert result["success"] is True
    tool.close()
    assert not mutation_cwd.exists()


def test_module_mutation_workspaces_do_not_share_targets(tmp_path):
    source_one = tmp_path / "one.py"
    source_two = tmp_path / "two.py"
    test_one = tmp_path / "tests" / "test_one.py"
    test_two = tmp_path / "tests" / "test_two.py"
    (tmp_path / "tests").mkdir()
    for path in (source_one, source_two, test_one, test_two):
        path.write_text("def placeholder(): pass\n", encoding="utf-8")

    processes = [
        create_mock_process(stdout="1/1"),
        create_mock_process(stdout="one.f__mutmut_1: killed"),
        create_mock_process(stdout="1/1"),
        create_mock_process(stdout="two.f__mutmut_1: killed"),
    ]
    tools = [MutationTool(), MutationTool()]

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=processes,
    ) as mock_run:
        for tool, source, test_file in (
            (tools[0], source_one, test_one),
            (tools[1], source_two, test_two),
        ):
            result = tool.run_mutation_testing(
                tmp_path,
                source_file=source,
                test_file=test_file,
            )
            assert result["success"] is True

    workspaces = [
        Path(call.kwargs["cwd"])
        for call in mock_run.call_args_list[::2]
    ]
    assert workspaces[0] != workspaces[1]
    assert "only_mutate = one.py" in (
        workspaces[0] / "setup.cfg"
    ).read_text(encoding="utf-8")
    assert "only_mutate = two.py" in (
        workspaces[1] / "setup.cfg"
    ).read_text(encoding="utf-8")

    for tool in tools:
        tool.close()


