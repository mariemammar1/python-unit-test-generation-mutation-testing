
import os
import re
import subprocess
import sys
from pathlib import Path


class CoverageTool:
    """
    Measures source code coverage using coverage.py
    and pytest.
    """

    @staticmethod
    def _build_env(source_path: Path, cwd: str | None) -> dict[str, str]:
        env = os.environ.copy()
        extra_paths: list[str] = []
        src_root = source_path.parent.parent
        if src_root.name == "src" and src_root.is_dir():
            extra_paths.append(str(src_root))
        if cwd:
            cwd_src = Path(cwd) / "src"
            if cwd_src.is_dir() and str(cwd_src) not in extra_paths:
                extra_paths.append(str(cwd_src))
            extra_paths.append(str(Path(cwd)))
        existing = env.get("PYTHONPATH", "")
        if existing:
            extra_paths.append(existing)
        if extra_paths:
            env["PYTHONPATH"] = os.pathsep.join(extra_paths)
        return env

    def measure_coverage(
        self,
        source_file: str,
        test_file: str,
        cwd: str | None = None,
    ) -> dict:

        source_path = Path(source_file).resolve()
        source_directory = source_path.parent
        env = self._build_env(source_path, cwd)

        command = [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--source",
            str(source_directory),
            "-m",
            "pytest",
            test_file,
            "-v",
        ]

        process = subprocess.run(
            command,
            cwd=cwd,
            check=False,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        output = (process.stdout or "") + (process.stderr or "")

        coverage_result = subprocess.run(
            [
                sys.executable,
                "-m",
                "coverage",
                "report",
                "-m",
                str(source_path),
            ],
            cwd=cwd,
            check=False,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        coverage_output = (
            (coverage_result.stdout or "")
            + (coverage_result.stderr or "")
        )

        coverage_percentage = self._extract_coverage(
            coverage_output
        )
        coverage_counts = self._extract_coverage_counts(coverage_output)

        return {
            "success": (
                process.returncode == 0
                and coverage_result.returncode == 0
                and coverage_counts is not None
            ),
            "coverage": coverage_percentage,
            "covered_statements": (
                coverage_counts[0] if coverage_counts is not None else 0
            ),
            "total_statements": (
                coverage_counts[1] if coverage_counts is not None else 0
            ),
            "output": output + "\n" + coverage_output,
        }

    def _extract_coverage(self, output: str) -> float:
        """
        Extract the total coverage percentage
        from the coverage report.
        """

        match = re.search(
            r"TOTAL\s+.*?(\d+)%\s*$",
            output,
            re.MULTILINE,
        )

        if match:
            return float(match.group(1))

        return 0.0

    @staticmethod
    def _extract_coverage_counts(output: str) -> tuple[int, int] | None:
        match = re.search(
            r"^TOTAL\s+(\d+)\s+(\d+)\s+\d+%\s*$",
            output,
            re.MULTILINE,
        )
        if not match:
            return None

        total_statements, missing_statements = map(int, match.groups())
        covered_statements = total_statements - missing_statements
        if covered_statements < 0:
            return None
        return covered_statements, total_statements
