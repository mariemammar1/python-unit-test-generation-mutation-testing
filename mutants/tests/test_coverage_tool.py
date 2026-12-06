
from tools.coverage_tool import CoverageTool


def test_coverage_tool_measures_full_coverage(tmp_path):
    tool = CoverageTool()

    source_file = tmp_path / "calculator.py"
    test_file = tmp_path / "test_calculator.py"

    source_file.write_text(
        """
def add(a, b):
    return a + b
""",
        encoding="utf-8",
    )

    test_file.write_text(
        """
from calculator import add

def test_add():
    assert add(2, 3) == 5
""",
        encoding="utf-8",
    )

    result = tool.measure_coverage(
        source_file=str(source_file),
        test_file=str(test_file),
    )
    print(result["output"])
    assert result["coverage"] == 100.0
    assert result["success"] is True


def test_coverage_tool_detects_partial_coverage(tmp_path):
    tool = CoverageTool()

    source_file = tmp_path / "calculator.py"
    test_file = tmp_path / "test_calculator.py"

    source_file.write_text(
        """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
        encoding="utf-8",
    )

    test_file.write_text(
        """
from calculator import add

def test_add():
    assert add(2, 3) == 5
""",
        encoding="utf-8",
    )

    result = tool.measure_coverage(
        source_file=str(source_file),
        test_file=str(test_file),
    )

    assert result["coverage"] < 100.0
    assert result["success"] is True


def test_coverage_tool_returns_coverage_report(tmp_path):
    tool = CoverageTool()

    source_file = tmp_path / "calculator.py"
    test_file = tmp_path / "test_calculator.py"

    source_file.write_text(
        """
def add(a, b):
    return a + b
""",
        encoding="utf-8",
    )

    test_file.write_text(
        """
from calculator import add

def test_add():
    assert add(1, 2) == 3
""",
        encoding="utf-8",
    )

    result = tool.measure_coverage(
        source_file=str(source_file),
        test_file=str(test_file),
    )

    assert "coverage" in result
    assert "success" in result
    assert "output" in result
