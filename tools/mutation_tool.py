
import subprocess
import re


class MutationTool:
    """
    Runs mutmut mutation testing and extracts
    mutation statistics.
    """

    def run_mutation_testing(self, project_dir: str) -> dict:
        """
        Run mutmut in the specified project directory
        and return its execution status and statistics.
        """

        command = ["mutmut", "run"]

        process = subprocess.run(
            command,
            cwd=project_dir,
            capture_output=True,
            text=True,
        )

        output = process.stdout + "\n" + process.stderr

        statistics = self._extract_statistics(output)

        return {
            "success": process.returncode == 0,
            "killed": statistics["killed"],
            "survived": statistics["survived"],
            "total": statistics["total"],
            "output": output,
        }

    def _extract_statistics(self, output: str) -> dict:
        """
        Extract killed, survived and total mutant counts
        from a mutation testing summary.
        """

        killed_match = re.search(
            r"Killed:\s*(\d+)",
            output,
            re.IGNORECASE,
        )

        survived_match = re.search(
            r"Survived:\s*(\d+)",
            output,
            re.IGNORECASE,
        )

        total_match = re.search(
            r"Total:\s*(\d+)",
            output,
            re.IGNORECASE,
        )

        killed = (
            int(killed_match.group(1))
            if killed_match
            else 0
        )

        survived = (
            int(survived_match.group(1))
            if survived_match
            else 0
        )

        total = (
            int(total_match.group(1))
            if total_match
            else killed + survived
        )

        return {
            "killed": killed,
            "survived": survived,
            "total": total,
        }
