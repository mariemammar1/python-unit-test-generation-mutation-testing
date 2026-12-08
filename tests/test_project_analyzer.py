
from pathlib import Path

from project.project_analyzer import ProjectAnalyzer


def test_analyzer_finds_python_modules(tmp_path):
    (tmp_path / "app.py").write_text(
        "def main(): pass",
        encoding="utf-8",
    )

    services = tmp_path / "services"
    services.mkdir()

    (services / "user.py").write_text(
        "def get_user(): pass",
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer()
    modules = analyzer.analyze(tmp_path)

    names = [module.module_name for module in modules]

    assert "app" in names
    assert "services.user" in names


def test_analyzer_ignores_tests_and_venv(tmp_path):
    (tmp_path / "app.py").write_text(
        "def main(): pass",
        encoding="utf-8",
    )

    (tmp_path / "test_app.py").write_text(
        "def test_main(): pass",
        encoding="utf-8",
    )

    venv = tmp_path / ".venv"
    venv.mkdir()

    (venv / "lib.py").write_text(
        "def helper(): pass",
        encoding="utf-8",
    )

    modules = ProjectAnalyzer().analyze(tmp_path)

    assert len(modules) == 1
    assert modules[0].module_name == "app"


def test_analyzer_excludes_artifact_dirs_but_keeps_other_data_code(tmp_path):
    files = [
        ("app.py", "def app(): pass"),
        ("data/runs/old_run/source.py", "def old(): pass"),
        ("data/business_rules.py", "def rule(): pass"),
        ("mutants/src/subject/calculator.py", "def mutated(): pass"),
        ("tests/helpers.py", "def helper(): pass"),
        ("generated_tests/initial/candidate.py", "def generated(): pass"),
        ("package/__init__.py", ""),
        ("package/conftest.py", ""),
        ("package/module.py", "def module(): pass"),
    ]
    for relative_path, content in files:
        path = tmp_path / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    modules = ProjectAnalyzer().analyze(tmp_path)
    names = {module.module_name for module in modules}

    assert names == {"app", "data.business_rules", "package.module"}


def test_analyzer_returns_no_modules_for_empty_project(tmp_path):
    assert ProjectAnalyzer().analyze(tmp_path) == []


def test_analyzer_rejects_missing_directory(tmp_path):
    missing = tmp_path / "missing"

    try:
        ProjectAnalyzer().analyze(missing)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected FileNotFoundError")


def test_analyzer_rejects_file_instead_of_directory(tmp_path):
    source_file = tmp_path / "module.py"
    source_file.write_text("def helper(): pass", encoding="utf-8")

    try:
        ProjectAnalyzer().analyze(source_file)
    except NotADirectoryError:
        pass
    else:
        raise AssertionError("Expected NotADirectoryError")
