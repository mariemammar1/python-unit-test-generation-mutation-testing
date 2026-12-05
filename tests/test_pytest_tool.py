
from tools.pytest_tool import PytestTool


def test_pytest_tool_runs_passing_tests(tmp_path):
    tool = PytestTool()

    test_file = tmp_path / "test_sample.py"

    test_file.write_text(
        """
def test_add():
    assert 2 + 3 == 5

def test_multiply():
    assert 2 * 3 == 6
""",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert result["success"] is True
    assert result["passed"] == 2
    assert result["failed"] == 0


def test_pytest_tool_detects_failing_tests(tmp_path):
    tool = PytestTool()

    test_file = tmp_path / "test_sample.py"

    test_file.write_text(
        """
def test_add():
    assert 2 + 3 == 6
""",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert result["success"] is False
    assert result["passed"] == 0
    assert result["failed"] == 1


def test_pytest_tool_returns_execution_output(tmp_path):
    tool = PytestTool()

    test_file = tmp_path / "test_sample.py"

    test_file.write_text(
        """
def test_add():
    assert 2 + 3 == 5
""",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert "output" in result
    assert "passed" in result
    assert "failed" in result
    assert "success" in result


def test_pytest_tool_handles_invalid_test_file(tmp_path):
    tool = PytestTool()

    test_file = tmp_path / "test_sample.py"

    test_file.write_text(
        """
def test_add(
    assert 2 + 3 == 5
""",
        encoding="utf-8",
    )

    result = tool.run_tests(str(test_file))

    assert result["success"] is False
    assert result["errors"] >= 1
