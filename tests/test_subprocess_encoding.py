import subprocess
import sys
from unittest.mock import MagicMock, patch

from tools.coverage_tool import CoverageTool
from tools.mutation_tool import MutationTool
from tools.pytest_tool import PytestTool
from tools.test_validator import TestValidator


def test_pytest_tool_handles_unicode_and_raw_0x81_output(tmp_path):
    tool = PytestTool()
    test_file = tmp_path / "test_unicode_sample.py"
    test_file.write_text(
        "import sys\n\n"
        "def test_unicode_stdout(capsys):\n"
        "    with capsys.disabled():\n"
        "        sys.stdout.buffer.write('OK 🎉 🙁 café\\n'.encode('utf-8'))\n"
        "        sys.stdout.buffer.write(b'raw_byte:\\x81\\n')\n"
        "        sys.stdout.buffer.flush()\n"
        "    assert 1 + 1 == 2\n",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert result["success"] is True
    assert result["passed"] == 1
    assert result["failed"] == 0
    assert "OK 🎉 🙁 café" in result["output"]
    assert "raw_byte:" in result["output"]


def test_pytest_tool_handles_failing_unicode_output(tmp_path):
    tool = PytestTool()
    test_file = tmp_path / "test_unicode_fail.py"
    test_file.write_text(
        "import sys\n\n"
        "def test_fail_unicode():\n"
        "    sys.stdout.buffer.write('Echec 🙁\\n'.encode('utf-8'))\n"
        "    assert 1 == 2\n",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert result["success"] is False
    assert result["failed"] == 1
    assert "Echec 🙁" in result["output"]
    assert "assert 1 == 2" in result["output"]


def test_pytest_tool_handles_none_stdout_and_stderr():
    tool = PytestTool()
    mock_proc = MagicMock(returncode=1, stdout=None, stderr=None)

    with patch("tools.pytest_tool.subprocess.run", return_value=mock_proc) as mock_run:
        result = tool.run_tests("test_dummy.py")

    assert result["success"] is False
    assert result["output"] == ""
    assert mock_run.call_args.kwargs["encoding"] == "utf-8"
    assert mock_run.call_args.kwargs["errors"] == "replace"


def test_coverage_tool_handles_none_stdout_and_stderr():
    tool = CoverageTool()
    run_proc = MagicMock(returncode=0, stdout=None, stderr="warning")
    report_proc = MagicMock(returncode=0, stdout="TOTAL   2   0   100%\n", stderr=None)

    with patch(
        "tools.coverage_tool.subprocess.run",
        side_effect=[run_proc, report_proc],
    ) as mock_run:
        result = tool.measure_coverage("src/subject/calculator.py", "tests/subject/test_calculator.py")

    assert result["success"] is True
    assert result["coverage"] == 100.0
    assert "warning" in result["output"]
    for call in mock_run.call_args_list:
        assert call.kwargs["encoding"] == "utf-8"
        assert call.kwargs["errors"] == "replace"


def test_mutation_tool_handles_none_stdout_stderr_and_uses_utf8():
    tool = MutationTool()
    run_proc = MagicMock(returncode=0, stdout="4/4 🎉 3 🫥 0 ⏰ 0 🤔 0 🙁 1\n", stderr=None)
    results_proc = MagicMock(returncode=0, stdout=None, stderr=None)
    show_proc = MagicMock(returncode=0, stdout=None, stderr="missing diff")

    with patch(
        "tools.mutation_tool.subprocess.run",
        side_effect=[run_proc, results_proc],
    ) as mock_run:
        result = tool.run_mutation_testing("D:/projet_test")

    assert result["success"] is True
    assert result["total"] == 0
    assert result["killed"] == 0
    assert result["analysis_complete"] is False
    for call in mock_run.call_args_list:
        assert call.kwargs["encoding"] == "utf-8"
        assert call.kwargs["errors"] == "replace"

    with patch("tools.mutation_tool.subprocess.run", return_value=show_proc) as mock_show:
        detail = tool.get_mutant_details("D:/projet_test", "m1")

    assert detail["diff"] == "missing diff"
    assert mock_show.call_args.kwargs["encoding"] == "utf-8"
    assert mock_show.call_args.kwargs["errors"] == "replace"


def test_validator_handles_none_stdout_and_stderr():
    validator = TestValidator()
    mock_proc = MagicMock(returncode=1, stdout=None, stderr=None)

    with patch("tools.test_validator.subprocess.run", return_value=mock_proc) as mock_run:
        res = validator.validate_static_analysis("x = 1\n")

    assert res["valid"] is False
    assert res["error"] == ""
    assert mock_run.call_args.kwargs["encoding"] == "utf-8"
    assert mock_run.call_args.kwargs["errors"] == "replace"
