
from tools.test_validator import TestValidator


def test_clean_generated_code_removes_markdown():
    validator = TestValidator()

    generated_code = """
    Voici les tests générés :

    ```python
    def test_add():
        assert add(2, 3) == 5
    ```
    """

    cleaned_code = validator.clean_generated_code(generated_code)

    assert "```python" not in cleaned_code
    assert "```" not in cleaned_code
    assert "def test_add():" in cleaned_code


def test_validate_syntax_accepts_valid_python():
    validator = TestValidator()

    code = """
def test_add():
    assert add(2, 3) == 5
"""

    result = validator.validate_syntax(code)

    assert result["valid"] is True
    assert result["error"] is None


def test_validate_syntax_rejects_invalid_python():
    validator = TestValidator()

    code = """
def test_add(
    assert add(2, 3) == 5
"""

    result = validator.validate_syntax(code)

    assert result["valid"] is False
    assert result["error"] is not None


def test_validate_static_analysis_detects_undefined_name():
    validator = TestValidator()

    code = """
def test_add():
    assert add(2, 3) == 5
"""

    result = validator.validate_static_analysis(code)

    assert result["valid"] is False
    assert "F821" in result["error"]
    assert "add" in result["error"]


def test_validate_static_analysis_accepts_imported_name():
    validator = TestValidator()

    code = """
from subject.calculator import add

def test_add():
    assert add(2, 3) == 5
"""

    result = validator.validate_static_analysis(code)

    assert result["valid"] is True
    assert result["error"] is None


def test_validate_rejects_redefining_an_imported_source_function():
    validator = TestValidator()
    generated_code = """
from sample_python_project.app import checkout

def checkout(price, quantity):
    return price * quantity

def test_checkout():
    assert checkout(2, 3) == 6
"""

    result = validator.validate(generated_code)

    assert result["valid"] is False
    assert "redefine imported symbol(s): checkout" in result["error"]


def test_validate_returns_cleaned_valid_code():
    validator = TestValidator()

    generated_code = """
```python
from subject.calculator import add

def test_add():
    assert add(2, 3) == 5
```
"""

    result = validator.validate(generated_code)

    assert result["valid"] is True
    assert "```python" not in result["code"]
    assert "def test_add():" in result["code"]


def test_validate_rejects_undefined_name():
    validator = TestValidator()

    generated_code = """
```python
def test_add():
    assert add(2, 3) == 5
```
"""

    result = validator.validate(generated_code)

    assert result["valid"] is False
    assert "F821" in result["error"]


def test_validate_returns_error_for_invalid_syntax():
    validator = TestValidator()

    generated_code = """
```python
def test_add(
```
"""

    result = validator.validate(generated_code)

    assert result["valid"] is False
    assert result["error"] is not None


def test_clean_generated_code_handles_unclosed_fence_and_surrounding_prose():
    validator = TestValidator()

    generated_code = (
        "Here are the generated pytest unit tests:\n"
        "```python\n"
        "from subject.calculator import add\n\n"
        "def test_add():\n"
        "    assert add(2, 3) == 5\n"
    )

    result = validator.validate(generated_code)
    assert result["valid"] is True
    assert "def test_add():" in result["code"]
    assert "Here are the generated" not in result["code"]


def test_clean_generated_code_handles_multiple_blocks_and_prose_without_fences():
    validator = TestValidator()

    raw_no_fences = (
        "Sure! Below is the test suite you requested:\n\n"
        "import pytest\n"
        "from subject.calculator import add\n\n"
        "def test_add():\n"
        "    assert add(1, 2) == 3\n\n"
        "Note: These tests cover the addition helper.\n"
    )

    result = validator.validate(raw_no_fences)
    assert result["valid"] is True
    assert "import pytest" in result["code"]
    assert "assert add(1, 2) == 3" in result["code"]

    multi_fence = (
        "Part 1:\n```python3\nimport pytest\n```\n"
        "Part 2:\n```py\nfrom subject.calculator import add\n\ndef test_a():\n    assert add(1, 1) == 2\n```"
    )
    multi_res = validator.validate(multi_fence)
    assert multi_res["valid"] is True
    assert "def test_a():" in multi_res["code"]


def test_validate_syntax_reports_line_number_and_error_detail():
    validator = TestValidator()
    bad_code = "from subject.calculator import add\n\ndef test_broken():\n    assert add(1, 2 == 3\n"
    res = validator.validate_syntax(bad_code)
    assert res["valid"] is False
    assert res["lineno"] == 4
    assert "line 4" in res["error"]
