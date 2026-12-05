
import subprocess
import sys
import re


class PytestTool:
    """
    Executes generated Python tests using pytest
    and collects the execution results.
    """

    def run_tests(self, test_file: str) -> dict:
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
            capture_output=True,
            text=True,
        )

        output = process.stdout + process.stderr

        passed = self._extract_count(output, "passed")
        failed = self._extract_count(output, "failed")
        errors = self._extract_count(output, "error")

        success = process.returncode == 0

        return {
            "success": success,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "output": output,
        }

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
