from __future__ import annotations

import json
import re
import shutil
import stat
import zlib
from collections.abc import Iterable
from io import BytesIO
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import BinaryIO
from zipfile import BadZipFile, ZipFile, is_zipfile

MAX_ZIP_UPLOAD_BYTES = 50 * 1024 * 1024
MAX_ZIP_EXPANDED_BYTES = 250 * 1024 * 1024
MAX_ZIP_ENTRIES = 5000

IGNORED_ARCHIVE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__MACOSX",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    "mutants",
    "site-packages",
    "dist",
    "build",
    ".tox",
    ".mypy_cache",
}

IGNORED_ARCHIVE_FILES = {
    ".coveragerc",
    "conftest.py",
    "pyproject.toml",
    "pytest.ini",
    "setup.cfg",
    "setup.py",
    "sitecustomize.py",
    "tox.ini",
    "usercustomize.py",
}
WINDOWS_RESERVED_NAME = re.compile(
    r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)",
    re.IGNORECASE,
)

SAFE_PYTEST_CONFIG = (
    "[tool.pytest.ini_options]\n"
    'pythonpath = ["."]\n'
    'norecursedirs = [".git", ".venv", "venv", "__pycache__", "mutants"]\n'
)


class ZipProjectError(ValueError):
    """Raised when an uploaded archive is invalid or exceeds import limits."""


def _validate_member(info, destination: Path) -> tuple[Path, tuple[str, ...]]:
    name = info.filename
    if not name or "\x00" in name or "\\" in name:
        raise ZipProjectError("The ZIP contains an invalid entry path.")

    windows_path = PureWindowsPath(name)
    if windows_path.drive or windows_path.root:
        raise ZipProjectError("The ZIP contains an absolute or drive-qualified path.")

    if name.startswith("/") or any(part == ".." for part in name.split("/")):
        raise ZipProjectError("The ZIP contains a path that escapes the project folder.")

    relative = PurePosixPath(name)
    parts = tuple(part for part in relative.parts if part not in ("", "."))
    if not parts:
        return destination, parts
    if any(
        part.endswith((" ", "."))
        or any(character in '<>:"|?*' for character in part)
        or WINDOWS_RESERVED_NAME.match(part)
        for part in parts
    ):
        raise ZipProjectError("The ZIP contains a path that is invalid on Windows.")

    mode = (info.external_attr >> 16) & 0xFFFF
    file_type = stat.S_IFMT(mode)
    is_directory = info.is_dir()
    if stat.S_ISLNK(mode) or (
        file_type not in (0, stat.S_IFREG, stat.S_IFDIR)
        or (file_type == stat.S_IFDIR and not is_directory)
        or (file_type == stat.S_IFREG and is_directory)
    ):
        raise ZipProjectError("The ZIP contains a symbolic link or special file.")
    if info.flag_bits & 0x1:
        raise ZipProjectError("Encrypted ZIP entries are not supported.")

    target = destination.joinpath(*parts)
    try:
        target.resolve().relative_to(destination.resolve())
    except ValueError as exc:
        raise ZipProjectError("The ZIP contains a path outside the project folder.") from exc

    return target, parts


def _is_ignored(parts: tuple[str, ...], is_directory: bool) -> bool:
    if any(part in IGNORED_ARCHIVE_DIRS for part in parts):
        return True
    if is_directory:
        return False
    filename = parts[-1]
    return (
        filename in IGNORED_ARCHIVE_FILES
        or filename.lower().endswith(".pth")
        or filename.lower().endswith((".pyc", ".pyo"))
    )


def _copy_member(source: BinaryIO, target: Path, remaining_bytes: int) -> int:
    written = 0
    with target.open("xb") as destination:
        while True:
            chunk = source.read(64 * 1024)
            if not chunk:
                break
            written += len(chunk)
            if written > remaining_bytes:
                raise ZipProjectError(
                    "The ZIP expands beyond the configured size limit."
                )
            destination.write(chunk)
    return written


def _validate_archive_contents(archive: ZipFile) -> None:
    expanded_bytes = 0
    for info in archive.infolist():
        if info.is_dir():
            continue
        try:
            with archive.open(info) as source:
                while True:
                    chunk = source.read(64 * 1024)
                    if not chunk:
                        break
                    expanded_bytes += len(chunk)
                    if expanded_bytes > MAX_ZIP_EXPANDED_BYTES:
                        raise ZipProjectError(
                            "The ZIP expands beyond the configured 250 MiB limit."
                        )
        except ZipProjectError:
            raise
        except (BadZipFile, zlib.error) as exc:
            raise ZipProjectError(
                f"The ZIP contains a corrupted file: {info.filename}"
            ) from exc


def validate_python_project_zip(
    archive_bytes: bytes,
    *,
    verify_crc: bool = True,
) -> None:
    """Validate archive structure, paths, entry count, size, and CRCs."""
    if len(archive_bytes) > MAX_ZIP_UPLOAD_BYTES:
        raise ZipProjectError("The ZIP archive exceeds the 50 MiB upload limit.")
    if not is_zipfile(BytesIO(archive_bytes)):
        raise ZipProjectError("The uploaded file is not a valid ZIP archive.")

    try:
        with ZipFile(BytesIO(archive_bytes)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ZIP_ENTRIES:
                raise ZipProjectError("The ZIP contains too many files.")

            total_declared_bytes = 0
            seen_paths: set[str] = set()
            for info in entries:
                _, parts = _validate_member(info, Path("."))
                if not parts:
                    continue
                normalized = "/".join(parts).casefold()
                if normalized in seen_paths:
                    raise ZipProjectError("The ZIP contains duplicate file paths.")
                seen_paths.add(normalized)
                if not info.is_dir():
                    if info.file_size < 0:
                        raise ZipProjectError("The ZIP contains an invalid file size.")
                    total_declared_bytes += info.file_size

            if total_declared_bytes > MAX_ZIP_EXPANDED_BYTES:
                raise ZipProjectError(
                    "The ZIP expands beyond the configured 250 MiB limit."
                )
            if verify_crc:
                _validate_archive_contents(archive)
    except ZipProjectError:
        raise
    except (BadZipFile, OSError, RuntimeError, EOFError, zlib.error) as exc:
        raise ZipProjectError(f"The uploaded ZIP archive is invalid: {exc}") from exc


def extract_python_project_zip(
    archive_bytes: bytes,
    destination: str | Path,
    archive_filename: str,
) -> tuple[Path, str]:
    """Safely extract a Python project and return its root and display name."""
    validate_python_project_zip(archive_bytes, verify_crc=False)

    extraction_root = Path(destination).resolve()
    extraction_root.mkdir(parents=True, exist_ok=False)

    try:
        with ZipFile(BytesIO(archive_bytes)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ZIP_ENTRIES:
                raise ZipProjectError("The ZIP contains too many files.")

            validated_entries = []
            total_declared_bytes = 0
            seen_paths: set[str] = set()
            for info in entries:
                target, parts = _validate_member(info, extraction_root)
                if not parts:
                    continue
                normalized = "/".join(parts).casefold()
                if normalized in seen_paths:
                    raise ZipProjectError("The ZIP contains duplicate file paths.")
                seen_paths.add(normalized)
                if not info.is_dir():
                    if info.file_size < 0:
                        raise ZipProjectError("The ZIP contains an invalid file size.")
                    total_declared_bytes += info.file_size
                validated_entries.append((info, target, parts))

            if total_declared_bytes > MAX_ZIP_EXPANDED_BYTES:
                raise ZipProjectError(
                    "The ZIP expands beyond the configured 250 MiB limit."
                )

            written_total = 0
            for info, target, parts in validated_entries:
                if _is_ignored(parts, info.is_dir()):
                    continue
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue

                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as source:
                    written_total += _copy_member(
                        source,
                        target,
                        MAX_ZIP_EXPANDED_BYTES - written_total,
                    )

            top_level = sorted(
                path.name
                for path in extraction_root.iterdir()
                if path.name not in IGNORED_ARCHIVE_DIRS
            )
            if len(top_level) == 1 and (extraction_root / top_level[0]).is_dir():
                project_root = extraction_root / top_level[0]
                project_name = top_level[0]
            else:
                project_root = extraction_root
                project_name = Path(archive_filename).stem

            if not project_name:
                project_name = "python-project"
            project_name = re.sub(r"[^0-9A-Za-z._ -]", "_", project_name).strip(" .")
            if not project_name:
                project_name = "python-project"

            (project_root / "pyproject.toml").write_text(
                SAFE_PYTEST_CONFIG,
                encoding="utf-8",
            )
            return project_root, project_name
    except ZipProjectError:
        shutil.rmtree(extraction_root, ignore_errors=True)
        raise
    except (BadZipFile, OSError, RuntimeError, EOFError, zlib.error) as exc:
        shutil.rmtree(extraction_root, ignore_errors=True)
        raise ZipProjectError(f"Unable to safely extract ZIP archive: {exc}") from exc


def configure_project_import_paths(
    project_root: str | Path,
    module_paths: Iterable[str | Path],
) -> None:
    """Add detected package roots to the controlled pytest configuration."""
    roots = {"."}
    for module_path in module_paths:
        relative_path = Path(module_path)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError(f"Invalid project module path: {module_path}")
        if len(relative_path.parts) > 1:
            roots.add(relative_path.parts[0])

    ordered_roots = [".", *sorted(roots - {"."})]
    config = SAFE_PYTEST_CONFIG.replace(
        'pythonpath = ["."]',
        f"pythonpath = {json.dumps(ordered_roots)}",
    )
    (Path(project_root) / "pyproject.toml").write_text(
        config,
        encoding="utf-8",
    )
