import json
from pathlib import Path
import sys
from unittest.mock import MagicMock

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agent.test_repair_agent import TestRepairAgent
from orchestrator.pipeline_runner import PipelineRunner
from tools.pytest_tool import PytestTool


def test_pytest_tool_extracts_failed_test_names(tmp_path):
    tool = PytestTool()
    test_file = tmp_path / "test_sample.py"
    test_file.write_text(
        "def test_passes():\n    assert 1 == 1\n\n"
        "def test_fails_one():\n    assert 1 == 2\n\n"
        "def test_fails_two():\n    assert 2 == 3\n",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))
    assert result["success"] is False
    assert result["passed"] == 1
    assert result["failed"] == 2
    assert result["failed_tests"] == ["test_fails_one", "test_fails_two"]


def test_repair_agent_repairs_incorrect_test_and_preserves_passing_tests():
    fake_llm = MagicMock()
    fake_llm.generate.return_value = (
        "CLASSIFICATION: incorrect_test\n"
        "CAN_REPAIR: yes\n"
        "REASON: age_on_date omitted today parameter and assumed an outdated year.\n"
        "REPAIRED_CODE:\n"
        "```python\n"
        "from datetime import date\n"
        "from subject.date_utils import age_on_date, is_leap_year\n\n"
        "def test_is_leap_year():\n"
        "    assert is_leap_year(2024) is True\n\n"
        "def test_age_on_date_normal():\n"
        "    assert age_on_date(date(1990, 1, 1), date(2022, 12, 31)) == 32\n"
        "```\n"
    )
    agent = TestRepairAgent(fake_llm)

    source_code = (
        "from datetime import date\n"
        "def is_leap_year(year): return year % 4 == 0\n"
        "def age_on_date(birth_date, today=None):\n"
        "    today = today or date.today()\n"
        "    return today.year - birth_date.year\n"
    )
    original_test = (
        "from datetime import date\n"
        "from subject.date_utils import age_on_date, is_leap_year\n\n"
        "def test_is_leap_year():\n"
        "    assert is_leap_year(2024) is True\n\n"
        "def test_age_on_date_normal():\n"
        "    assert age_on_date(date(1990, 1, 1)) == 32\n"
    )

    res = agent.analyze_and_repair(
        source_code=source_code,
        test_code=original_test,
        pytest_output="FAILED test_date_utils.py::test_age_on_date_normal - assert 36 == 32",
        failed_tests=["test_age_on_date_normal"],
        module_name="subject.date_utils",
    )

    assert res["classification"] == "incorrect_test"
    assert res["can_repair"] is True
    assert res["valid"] is True
    assert "def test_is_leap_year():" in res["repaired_code"]
    assert "date(2022, 12, 31)" in res["repaired_code"]


def test_validate_repair_rejects_dropping_passing_tests():
    agent = TestRepairAgent(MagicMock())
    original_test = (
        "from subject.calculator import add\n\n"
        "def test_add_good():\n"
        "    assert add(2, 2) == 4\n\n"
        "def test_add_broken():\n"
        "    assert add(1, 2) == 99\n"
    )
    incomplete_repair = (
        "from subject.calculator import add\n\n"
        "def test_add_broken():\n"
        "    assert add(1, 2) == 3\n"
    )

    res = agent.validate_repair(
        original_test_code=original_test,
        repaired_code=incomplete_repair,
        failed_tests=["test_add_broken"],
    )

    assert res["valid"] is False
    assert "test_add_good" in res["error"]


def test_repair_agent_splices_partial_repair_and_preserves_imports_and_passing_tests():
    fake_llm = MagicMock()
    # Simulates LLM omitting top-level imports and passing test, returning only fixed function
    fake_llm.generate.return_value = (
        "CLASSIFICATION: incorrect_test\n"
        "CAN_REPAIR: no\n"
        "REASON: Fixed expected value in test_days_in_month.\n"
        "REPAIRED_CODE:\n"
        "```python\n"
        "def test_days_in_month():\n"
        "    with pytest.raises(ValueError):\n"
        "        days_in_month(2024, 13)\n"
        "```\n"
    )
    agent = TestRepairAgent(fake_llm)
    original_test = (
        "import pytest\n"
        "from subject.date_utils import is_leap_year, days_in_month\n\n"
        "def test_is_leap_year():\n"
        "    assert is_leap_year(2024) is True\n\n"
        "def test_days_in_month():\n"
        "    assert days_in_month(2024, 13) == 31\n"
    )

    res = agent.analyze_and_repair(
        source_code="def is_leap_year(y): return y % 4 == 0\ndef days_in_month(y, m): raise ValueError('bad')\n",
        test_code=original_test,
        pytest_output="FAILED test_date_utils_ai.py::test_days_in_month",
        failed_tests=["test_days_in_month"],
        module_name="subject.date_utils",
    )

    assert res["classification"] == "incorrect_test"
    assert res["can_repair"] is True
    assert res["valid"] is True
    assert "import pytest" in res["repaired_code"]
    assert "def test_is_leap_year():" in res["repaired_code"]
    assert "with pytest.raises(ValueError):" in res["repaired_code"]


def test_repair_agent_triggers_focused_fix_when_initial_diagnosis_omits_code():
    fake_llm = MagicMock()
    fake_llm.generate.side_effect = [
        (
            "CLASSIFICATION: incorrect_test\n"
            "CAN_REPAIR: no\n"
            "REASON: age_on_date omitted future reference today.\n"
            "REPAIRED_CODE:\n```python\n```\n"
        ),
        (
            "```python\n"
            "import pytest\n"
            "from datetime import date\n"
            "from subject.date_utils import age_on_date\n\n"
            "def test_age_future():\n"
            "    with pytest.raises(ValueError):\n"
            "        age_on_date(date(2025, 1, 2), date(2025, 1, 1))\n"
            "```\n"
        ),
    ]
    agent = TestRepairAgent(fake_llm)
    original_test = (
        "import pytest\n"
        "from datetime import date\n"
        "from subject.date_utils import age_on_date\n\n"
        "def test_age_future():\n"
        "    with pytest.raises(ValueError):\n"
        "        age_on_date(date(2025, 1, 2), date(2026, 1, 1))\n"
    )

    res = agent.analyze_and_repair(
        source_code="from datetime import date\ndef age_on_date(b, today=None):\n    if b > today: raise ValueError('future')\n    return 0\n",
        test_code=original_test,
        pytest_output="FAILED test_date_utils_ai.py::test_age_future - Failed: DID NOT RAISE ValueError",
        failed_tests=["test_age_future"],
        module_name="subject.date_utils",
    )

    assert fake_llm.generate.call_count == 2
    assert res["can_repair"] is True
    assert res["valid"] is True
    assert "age_on_date(date(2025, 1, 2), date(2025, 1, 1))" in res["repaired_code"]


def test_repair_agent_preserves_source_defect_without_hiding_bug():
    fake_llm = MagicMock()
    fake_llm.generate.return_value = (
        "CLASSIFICATION: source_defect\n"
        "CAN_REPAIR: no\n"
        "REASON: add() appears to subtract instead of adding.\n"
        "REPAIRED_CODE:\n```python\n```\n"
    )
    agent = TestRepairAgent(fake_llm)

    res = agent.analyze_and_repair(
        source_code="def add(a, b):\n    return a - b\n",
        test_code="from subject.calc import add\ndef test_add():\n    assert add(2, 3) == 5\n",
        pytest_output="FAILED test_calc.py::test_add - assert -1 == 5",
        failed_tests=["test_add"],
        module_name="subject.calc",
    )

    assert res["classification"] == "source_defect"
    assert res["can_repair"] is False


def _create_workspace(tmp_path: Path, filename: str, source_code: str) -> tuple[Path, Path, Path, Path]:
    src_dir = tmp_path / "src" / "subject"
    tests_dir = tmp_path / "tests"
    reports_dir = tmp_path / "reports"
    src_dir.mkdir(parents=True)
    tests_dir.mkdir(parents=True)
    reports_dir.mkdir(parents=True)

    (tmp_path / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\npythonpath = ["src"]\nnorecursedirs = ["mutants"]\n',
        encoding="utf-8",
    )

    source_file = src_dir / filename
    source_file.write_text(source_code, encoding="utf-8")
    test_file = tests_dir / f"test_{Path(filename).stem}_ai.py"
    report_file = reports_dir / "final_report.json"
    return tmp_path, source_file, test_file, report_file


def test_pipeline_runner_repairs_bad_assertion_and_continues_pipeline(tmp_path):
    source_code = (
        "from datetime import date\n\n"
        "def age_on_date(birth_date, today=None):\n"
        "    today = today or date.today()\n"
        "    years = today.year - birth_date.year\n"
        "    if (today.month, today.day) < (birth_date.month, birth_date.day):\n"
        "        years -= 1\n"
        "    return years\n"
    )
    run_dir, source_file, test_file, report_file = _create_workspace(
        tmp_path, "date_utils.py", source_code
    )

    runner = PipelineRunner(
        max_iterations=1,
        max_repair_attempts=2,
        project_dir=run_dir,
        source_file=source_file,
        generated_test_file=test_file,
        report_file=report_file,
        module_name="subject.date_utils",
    )

    bad_initial_test = (
        "from datetime import date\n"
        "from subject.date_utils import age_on_date\n\n"
        "def test_age_fixed_ref():\n"
        "    assert age_on_date(date(2000, 6, 15), date(2024, 6, 15)) == 24\n"
        "    assert age_on_date(date(2000, 6, 15), date(2024, 6, 14)) == 23\n\n"
        "def test_age_on_date_normal():\n"
        "    assert age_on_date(date(1990, 1, 1)) == 32\n"
    )
    repaired_response = (
        "CLASSIFICATION: incorrect_test\n"
        "CAN_REPAIR: yes\n"
        "REASON: Added deterministic reference date to match expected age 32.\n"
        "REPAIRED_CODE:\n"
        "```python\n"
        "from datetime import date\n"
        "from subject.date_utils import age_on_date\n\n"
        "def test_age_fixed_ref():\n"
        "    assert age_on_date(date(2000, 6, 15), date(2024, 6, 15)) == 24\n"
        "    assert age_on_date(date(2000, 6, 15), date(2024, 6, 14)) == 23\n\n"
        "def test_age_on_date_normal():\n"
        "    assert age_on_date(date(1990, 1, 1), date(2022, 12, 31)) == 32\n"
        "```\n"
    )
    runner.llm_client.generate = MagicMock(side_effect=[bad_initial_test, repaired_response])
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

    # Source file must remain untouched
    assert source_file.read_text(encoding="utf-8") == source_code
    assert report["final"]["coverage"] == 100.0
    assert report["test_repair"]["initially_generated_tests"] == [
        "test_age_fixed_ref",
        "test_age_on_date_normal",
    ]
    assert report["test_repair"]["initially_failed_tests"] == ["test_age_on_date_normal"]
    assert report["test_repair"]["repaired_tests"] == ["test_age_on_date_normal"]
    assert report["test_repair"]["unresolved_failures"] == []
    assert report["test_repair"]["repair_attempts"] == 1
    assert report["test_repair"]["final_pytest"]["success"] is True
    assert report["test_repair"]["diagnosis"]["classification"] == "incorrect_test"


def test_pipeline_runner_bounds_repair_attempts_and_reports_unresolved_failures(tmp_path):
    source_code = "def add(a, b):\n    return a - b  # intentional defect\n"
    run_dir, source_file, test_file, report_file = _create_workspace(
        tmp_path, "broken.py", source_code
    )

    runner = PipelineRunner(
        max_iterations=1,
        max_repair_attempts=2,
        project_dir=run_dir,
        source_file=source_file,
        generated_test_file=test_file,
        report_file=report_file,
        module_name="subject.broken",
    )

    initial_test = (
        "from subject.broken import add\n\n"
        "def test_add():\n"
        "    assert add(2, 3) == 5\n"
    )
    repair_reply = (
        "CLASSIFICATION: incorrect_test\n"
        "CAN_REPAIR: yes\n"
        "REASON: Retrying assertion.\n"
        "REPAIRED_CODE:\n"
        "```python\n"
        "from subject.broken import add\n\n"
        "def test_add():\n"
        "    assert add(2, 3) == 5\n"
        "```\n"
    )
    runner.llm_client.generate = MagicMock(side_effect=[initial_test, repair_reply, repair_reply])

    with pytest.raises(RuntimeError) as exc_info:
        runner.run()

    assert "Generated tests failed in pytest" in str(exc_info.value)
    # 1 initial generation + max 2 repair attempts = 3 total LLM calls
    assert runner.llm_client.generate.call_count == 3

    saved_report = json.loads(report_file.read_text(encoding="utf-8"))
    assert saved_report["summary"]["status"] == "failed"
    assert saved_report["summary"]["failed_stage"] == "pytest_execution"
    assert saved_report["test_repair"]["repair_attempts"] == 2
    assert saved_report["test_repair"]["unresolved_failures"] == ["test_add"]
    assert saved_report["test_repair"]["final_pytest"]["success"] is False
