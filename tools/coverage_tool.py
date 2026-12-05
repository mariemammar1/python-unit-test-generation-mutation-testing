
import subprocess
import sys
import re
from pathlib import Path


class CoverageTool:
    """
    Measures source code coverage using coverage.py
    and pytest.
    """

    def measure_coverage(
        self,
        source_file: str,
        test_file: str,
    ) -> dict:

        source_path = Path(source_file).resolve()
        source_directory = source_path.parent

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
            capture_output=True,
            text=True,
        )

        output = process.stdout + process.stderr

        coverage_result = subprocess.run(
            [
                sys.executable,
                "-m",
                "coverage",
                "report",
                "-m",
                str(source_path),
            ],
            capture_output=True,
            text=True,
        )

        coverage_output = (
            coverage_result.stdout
            + coverage_result.stderr
        )

        coverage_percentage = self._extract_coverage(
            coverage_output
        )

        return {
            "success": process.returncode == 0,
            "coverage": coverage_percentage,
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
