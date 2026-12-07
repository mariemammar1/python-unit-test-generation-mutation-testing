
import os
from pathlib import Path
import subprocess
import sys
import re


class PytestTool:
    """
    Executes generated Python tests using pytest
    and collects the execution results.
    """

    @staticmethod
    def _build_env(cwd: str | None) -> dict[str, str]:
        env = os.environ.copy()
        extra_paths: list[str] = []
        if cwd:
            cwd_path = Path(cwd)
            cwd_src = cwd_path / "src"
            if cwd_src.is_dir():
                extra_paths.append(str(cwd_src))
            extra_paths.append(str(cwd_path))
        existing = env.get("PYTHONPATH", "")
        if existing:
            extra_paths.append(existing)
        if extra_paths:
            env["PYTHONPATH"] = os.pathsep.join(extra_paths)
        return env

    def run_tests(self, test_file: str, cwd: str | None = None) -> dict:
        """
        Run pytest on the specified test file
        and return structured execution results.
        """

        command = [
            sys.executable,
            "-m",
            "pytest",
            test_file,
            "-v",
            "--tb=short",
        ]

        process = subprocess.run(
            command,
            cwd=cwd,
            env=self._build_env(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        output = (process.stdout or "") + (process.stderr or "")

        passed = self._extract_count(output, "passed")
        failed = self._extract_count(output, "failed")
        errors = self._extract_count(output, "error")
        failed_tests = self._extract_failed_tests(output)

        success = process.returncode == 0

        return {
            "success": success,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "failed_tests": failed_tests,
            "output": output,
        }

    def _extract_failed_tests(self, output: str) -> list[str]:
        """Extract unique failed or errored test names from pytest output."""
        matches = re.findall(
            r"^(?:FAILED|ERROR)\s+\S+::(\S+)",
            output,
            re.MULTILINE,
        )
        seen: list[str] = []
        for name in matches:
            if name not in seen:
                seen.append(name)
        return seen

    def _extract_count(self, output: str, status: str) -> int:
        """
        Extract the number of tests for a given pytest status.
        """

        match = re.search(
            rf"(\d+)\s+{status}",
            output,
        )

        if match:
            return int(match.group(1))

        return 0
