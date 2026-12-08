from io import BytesIO
from zipfile import ZIP_STORED, ZipFile

import pytest

from project.project_analyzer import ProjectAnalyzer
from project import zip_import
from tools.pytest_tool import PytestTool


def _build_zip(entries):
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_STORED) as archive:
        for name, content in entries:
            archive.writestr(name, content)
    return buffer.getvalue()


def test_extracts_wrapped_project_and_replaces_untrusted_test_configuration(tmp_path):
    archive_bytes = _build_zip(
        [
            ("sample_project/calculator.py", "def add(a, b): return a + b\n"),
            ("sample_project/utils/helpers.py", "def helper(): return True\n"),
            ("sample_project/requirements.txt", "not-installed-package\n"),
            ("sample_project/pyproject.toml", "[tool.pytest.ini_options]\naddopts = '-p evil'\n"),
            ("sample_project/tests/conftest.py", "raise RuntimeError('must not run')\n"),
            ("sample_project/setup.py", "raise RuntimeError('must not run')\n"),
        ]
    )
    destination = tmp_path / "run" / "workspace"

    project_root, project_name = zip_import.extract_python_project_zip(
        archive_bytes,
        destination,
        "sample_project.zip",
    )

    assert project_root == destination / "sample_project"
    assert project_name == "sample_project"
    assert (project_root / "calculator.py").is_file()
    assert (project_root / "utils" / "helpers.py").is_file()
    assert (project_root / "requirements.txt").is_file()
    assert "evil" not in (project_root / "pyproject.toml").read_text(encoding="utf-8")
    assert not (project_root / "tests" / "conftest.py").exists()
    assert not (project_root / "setup.py").exists()


@pytest.mark.parametrize(
    "entry_name",
    ["../outside.py", "/absolute.py", "C:/outside.py", "..\\outside.py"],
)
def test_rejects_unsafe_archive_paths_without_writing_outside(tmp_path, entry_name):
    archive_bytes = _build_zip([(entry_name, "def unsafe(): pass\n")])
    destination = tmp_path / "isolated"

    with pytest.raises(zip_import.ZipProjectError):
        zip_import.extract_python_project_zip(
            archive_bytes,
            destination,
            "unsafe.zip",
        )

    assert not (tmp_path / "outside.py").exists()


@pytest.mark.parametrize("entry_name", ["folder/CON.txt", "folder/colon:name.py"])
def test_rejects_windows_reserved_or_special_path_components(tmp_path, entry_name):
    archive_bytes = _build_zip([(entry_name, "content")])

    with pytest.raises(zip_import.ZipProjectError, match="invalid on Windows"):
        zip_import.extract_python_project_zip(
            archive_bytes,
            tmp_path / "isolated",
            "unsafe.zip",
        )


def test_rejects_corrupted_zip_payload(tmp_path):
    archive_bytes = bytearray(_build_zip([("app.py", "known-payload")]))
    payload_offset = archive_bytes.index(b"known-payload")
    archive_bytes[payload_offset] ^= 0x01

    with pytest.raises(zip_import.ZipProjectError, match="corrupted"):
        zip_import.validate_python_project_zip(bytes(archive_bytes))


def test_rejects_archive_when_entry_count_exceeds_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(zip_import, "MAX_ZIP_ENTRIES", 1)
    archive_bytes = _build_zip(
        [("one.py", "def one(): pass\n"), ("two.py", "def two(): pass\n")]
    )

    with pytest.raises(zip_import.ZipProjectError, match="too many"):
        zip_import.validate_python_project_zip(archive_bytes)


def test_rejects_archive_when_expanded_size_exceeds_limit(monkeypatch):
    monkeypatch.setattr(zip_import, "MAX_ZIP_EXPANDED_BYTES", 4)
    archive_bytes = _build_zip([("app.py", "12345")])

    with pytest.raises(zip_import.ZipProjectError, match="250 MiB"):
        zip_import.validate_python_project_zip(archive_bytes, verify_crc=False)


def test_rejects_non_zip_input(tmp_path):
    with pytest.raises(zip_import.ZipProjectError, match="not a valid ZIP"):
        zip_import.extract_python_project_zip(
            b"not a zip",
            tmp_path / "isolated",
            "broken.zip",
        )


def test_nested_project_absolute_imports_are_available_to_pytest(tmp_path):
    archive_bytes = _build_zip(
        [
            (
                "sample_project/sample_python_project/app.py",
                "from services.calculator import add\n"
                "def total(left, right): return add(left, right)\n",
            ),
            (
                "sample_project/sample_python_project/services/calculator.py",
                "def add(left, right): return left + right\n",
            ),
        ]
    )
    project_root, _ = zip_import.extract_python_project_zip(
        archive_bytes,
        tmp_path / "run",
        "sample_project.zip",
    )
    modules = ProjectAnalyzer().analyze(project_root)
    zip_import.configure_project_import_paths(
        project_root,
        (module.relative_path for module in modules),
    )

    generated_tests = project_root / "tests" / "generated" / "test_app_ai.py"
    generated_tests.parent.mkdir(parents=True)
    generated_tests.write_text(
        "from sample_python_project.app import total\n"
        "def test_total():\n"
        "    assert total(2, 3) == 5\n",
        encoding="utf-8",
    )

    result = PytestTool().run_tests(
        str(generated_tests),
        cwd=str(project_root),
    )

    assert result["success"] is True
    assert result["passed"] == 1
    assert result["failed"] == 0
    assert result["errors"] == 0
