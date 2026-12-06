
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
            encoding="utf-8",
            errors="replace",
        )

        output = (process.stdout or "") + "\n" + (process.stderr or "")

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
            encoding="utf-8",
            errors="replace",
        )

        results_output = (
            (results_process.stdout or "")
            + "\n"
            + (results_process.stderr or "")
        )

        statistics = self._extract_statistics(output)

        surviving_mutant_ids = self._extract_surviving_mutants(
            results_output
        )

        surviving_mutants = []

        for mutant_id in surviving_mutant_ids:
            mutant_details = self.get_mutant_details(
                project_dir,
                mutant_id,
            )

            surviving_mutants.append(mutant_details)

        statistics["survived"] = len(surviving_mutants)
        
        statistics["killed"] =         (
            statistics["total"] - statistics["survived"]
        )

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
        Extract the total number of mutants from mutmut output.
        """

        matches = re.findall(
            r"(\d+)/(\d+)",
            output,
        )

        if not matches:
            return {
                "killed": 0,
                "survived": 0,
                "total": 0,
            }

        # Use the last progress result
        _, total = matches[-1]

        return {
            "killed": 0,
            "survived": 0,
            "total": int(total),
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
    def get_mutant_details(self, project_dir: str, mutant_id: str) -> dict:
        """
        Retrieve the source code difference of a surviving mutant.
        """

        process = subprocess.run(
            ["mutmut", "show", mutant_id],
            cwd=project_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        output = ((process.stdout or "") + "\n" + (process.stderr or "")).strip()

        original_lines = []
        mutated_lines = []

        for line in output.splitlines():
            if line.startswith("---") or line.startswith("+++"):
                continue

            if line.startswith("-"):
                original_lines.append(line[1:].strip())

            elif line.startswith("+"):
                mutated_lines.append(line[1:].strip())

        return {
            "id": mutant_id,
            "original": "\n".join(original_lines),
            "mutated": "\n".join(mutated_lines),
            "diff": output,
            "success": process.returncode == 0,
        }