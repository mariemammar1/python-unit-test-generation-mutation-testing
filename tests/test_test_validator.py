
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
