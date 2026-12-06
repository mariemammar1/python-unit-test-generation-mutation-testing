
import subprocess
import re


class MutationTool:
    """
    Runs mutmut mutation testing and extracts
    mutation statistics and surviving mutant IDs.
    """

    def run_mutation_testing(self, project_dir: str) -> dict:
        """
        Run mutmut and retrieve mutation statistics
        and surviving mutant identifiers.
        """

        process = subprocess.run(
            ["mutmut", "run"],
            cwd=project_dir,
            capture_output=True,
            text=True,
        )

        output = process.stdout + "\n" + process.stderr

        if process.returncode != 0:
            return {
                "success": False,
                "killed": 0,
                "survived": 0,
                "total": 0,
                "surviving_mutants": [],
                "output": output,
            }

        results_process = subprocess.run(
            ["mutmut", "results"],
            cwd=project_dir,
            capture_output=True,
            text=True,
        )

        results_output = (
            results_process.stdout
            + "\n"
            + results_process.stderr
        )

        statistics = self._extract_statistics(output)

        surviving_mutants = self._extract_surviving_mutants(
            results_output
        )

        statistics["survived"] = len(surviving_mutants)

        return {
            "success": results_process.returncode == 0,
            "killed": statistics["killed"],
            "survived": statistics["survived"],
            "total": statistics["total"],
            "surviving_mutants": surviving_mutants,
            "output": output + "\n" + results_output,
        }

    def _extract_statistics(self, output: str) -> dict:
        """
        Extract mutation statistics from mutmut 3.x output.
        """

        total_match = re.search(
            r"(\d+)/(\d+)",
            output,
        )

        killed_match = re.search(
            r"🎉\s*(\d+)",
            output,
        )

        survived_match = re.search(
            r"🙁\s*(\d+)",
            output,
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
            int(total_match.group(2))
            if total_match
            else killed + survived
        )

        return {
            "killed": killed,
            "survived": survived,
            "total": total,
        }

    def _extract_surviving_mutants(self, output: str) -> list[str]:
        """
        Extract surviving mutant identifiers from mutmut results.
        """

        matches = re.findall(
            r"^\s*(.+):\s*survived\s*$",
            output,
            re.MULTILINE,
        )

        return matches
