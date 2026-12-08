
from dataclasses import dataclass
from pathlib import Path


IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "tests",
    "generated_tests",
    "mutants",
    "node_modules",
    "site-packages",
    "dist",
    "build",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
}

IGNORED_PATH_PREFIXES = {
    ("data", "runs"),
}

IGNORED_FILES = {
    "__init__.py",
    "conftest.py",
}

@dataclass(frozen=True)
class ProjectModule:
    file_path: Path
    relative_path: Path
    module_name: str


class ProjectAnalyzer:

    def analyze(self, project_dir: str | Path) -> list[ProjectModule]:
        root = Path(project_dir).resolve()

        if not root.exists():
            raise FileNotFoundError(root)

        if not root.is_dir():
            raise NotADirectoryError(root)

        modules = []

        for file_path in sorted(root.rglob("*.py")):

            relative_path = file_path.relative_to(root)

            if any(
                part in IGNORED_DIRS
                for part in relative_path.parts[:-1]
            ):
                continue

            if any(
                relative_path.parts[:len(prefix)] == prefix
                for prefix in IGNORED_PATH_PREFIXES
            ):
                continue

            if file_path.name in IGNORED_FILES:
                continue

            if file_path.name.startswith("test_"):
                continue

            module_name = self._get_module_name(relative_path)

            modules.append(
                ProjectModule(
                    file_path=file_path,
                    relative_path=relative_path,
                    module_name=module_name,
                )
            )

        return modules

    @staticmethod
    def _get_module_name(relative_path: Path) -> str:
        return ".".join(
            relative_path.with_suffix("").parts
        )
