from pathlib import Path
import sys
from unittest.mock import MagicMock

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import api_server
from orchestrator.pipeline_runner import PipelineRunner


def test_prepare_isolated_workspace_creates_distinct_module_and_mutmut_config(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))

    date_code = "def is_leap_year(year):\n    return year % 4 == 0\n"
    run_dir, source_path, test_path, report_path, module_name = api_server._prepare_isolated_workspace(
        "date_utils.py",
        date_code,
        "run1234567890",
    )

    assert module_name == "subject.date_utils"
    assert source_path == run_dir / "src" / "subject" / "date_utils.py"
    assert test_path == run_dir / "tests" / "test_date_utils_ai.py"
    assert report_path == run_dir / "reports" / "final_report.json"
    assert source_path.read_text(encoding="utf-8") == date_code

    pyproject_text = (run_dir / "pyproject.toml").read_text(encoding="utf-8")
    assert 'pytest_add_cli_args_test_selection = ["tests/test_date_utils_ai.py"]' in pyproject_text
    assert "test_calculator_ai.py" not in pyproject_text


def test_pipeline_runner_runs_only_isolated_module_tests_without_stale_interference(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))

    date_code = (
        "def is_leap_year(year):\n"
        "    if year < 1:\n"
        "        raise ValueError('year must be positive')\n"
        "    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)\n"
    )
    run_dir, source_path, test_path, report_path, module_name = api_server._prepare_isolated_workspace(
        "date_utils.py",
        date_code,
        "runabcdef1234",
    )

    # Create a stale unrelated test in the shared repo or another folder;
    # isolated runner must ignore it completely.
    other_run_dir, _, other_test_path, _, _ = api_server._prepare_isolated_workspace(
        "calculator.py",
        "def add(a, b):\n    return a + b\n",
        "run9999999999",
    )
    other_test_path.write_text("from subject.calculator import add\ndef test_add():\n    assert add(1, 2) == 3\n", encoding="utf-8")
    assert other_run_dir != run_dir

    runner = PipelineRunner(
        max_iterations=1,
        project_dir=run_dir,
        source_file=source_path,
        generated_test_file=test_path,
        report_file=report_path,
        module_name=module_name,
    )

    fake_llm = MagicMock()
    fake_llm.generate.return_value = (
        "import pytest\n"
        "from subject.date_utils import is_leap_year\n\n"
        "def test_is_leap_year():\n"
        "    assert is_leap_year(2000) is True\n"
        "    assert is_leap_year(1900) is False\n"
        "    assert is_leap_year(2024) is True\n"
        "    with pytest.raises(ValueError):\n"
        "        is_leap_year(0)\n"
    )
    runner.test_generator.llm_client = fake_llm
    runner.mutation_tool.run_mutation_testing = MagicMock(
        return_value={
            "success": True,
            "killed": 4,
            "survived": 0,
            "total": 4,
            "surviving_mutants": [],
            "output": "4/4",
        }
    )

    context = runner.run()
    report = context["final_report"]

    assert report["source_file"] == str(source_path)
    assert report["generated_test_file"] == str(test_path)
    assert report["final"]["coverage"] == 100.0
    assert report["final"]["mutation_score"] == 100.0
    assert "from subject.date_utils import is_leap_year" in fake_llm.generate.call_args[0][0]
    runner.mutation_tool.run_mutation_testing.assert_called_once_with(str(run_dir))
