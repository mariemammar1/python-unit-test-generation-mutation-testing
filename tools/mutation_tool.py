
import configparser
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


class MutationTool:
    """
    Runs mutmut mutation testing and extracts
    mutation statistics and surviving mutant IDs.
    """

    MUTANT_STATUSES = {
        "killed": "killed",
        "survived": "survived",
        "no tests": "no_tests",
        "check was interrupted by user": "interrupted",
        "not checked": "not_checked",
        "skipped": "skipped",
        "suspicious": "suspicious",
        "timeout": "timeout",
        "caught by type check": "caught_by_type_check",
        "segfault": "segfault",
    }

    INCONCLUSIVE_STATUSES = {
        "no_tests",
        "interrupted",
        "not_checked",
        "skipped",
        "suspicious",
        "timeout",
        "caught_by_type_check",
        "segfault",
        "unknown",
    }

    def __init__(self):
        self._module_workspace: tempfile.TemporaryDirectory | None = None
        self._module_workspace_key: tuple[Path, Path, Path] | None = None

    def run_mutation_testing(
        self,
        project_dir: str | Path,
        *,
        source_file: str | Path | None = None,
        test_file: str | Path | None = None,
    ) -> dict:
        """
        Run mutmut and retrieve mutation statistics
        and surviving mutant identifiers.
        """

        if (source_file is None) != (test_file is None):
            raise ValueError("source_file and test_file must be provided together")

        mutation_cwd = project_dir
        if source_file is not None and test_file is not None:
            mutation_cwd = str(
                self._prepare_module_workspace(
                    Path(project_dir),
                    Path(source_file),
                    Path(test_file),
                )
            )

        try:
            process = subprocess.run(
                ["mutmut", "run"],
                cwd=mutation_cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except OSError as exc:
            return self._failed_result(str(exc))

        output = (process.stdout or "") + "\n" + (process.stderr or "")

        if process.returncode != 0:
            return self._failed_result(
                f"mutmut run exited with status {process.returncode}",
                output,
            )

        try:
            results_process = subprocess.run(
                ["mutmut", "results", "--all", "true"],
                cwd=mutation_cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except OSError as exc:
            return self._failed_result(str(exc), output)

        results_output = (
            (results_process.stdout or "")
            + "\n"
            + (results_process.stderr or "")
        )

        if results_process.returncode != 0:
            return self._failed_result(
                f"mutmut results exited with status {results_process.returncode}",
                output + "\n" + results_output,
            )

        mutant_statuses = self._extract_mutant_statuses(results_output)
        statistics = {
            status: 0
            for status in (*self.MUTANT_STATUSES.values(), "unknown")
        }
        for _, status in mutant_statuses:
            statistics[status] += 1

        surviving_mutants = []

        for mutant_id in self._extract_surviving_mutants(results_output):
            mutant_details = self.get_mutant_details(
                str(mutation_cwd),
                mutant_id,
            )
            if not mutant_details["success"]:
                return self._failed_result(
                    f"Could not retrieve details for surviving mutant {mutant_id}",
                    output + "\n" + results_output + "\n" + mutant_details["diff"],
                    statistics,
                    surviving_mutants,
                )
            surviving_mutants.append(mutant_details)

        total = sum(statistics.values())
        analysis_complete = total > 0 and not any(
            statistics[status]
            for status in self.INCONCLUSIVE_STATUSES
        )

        return {
            "success": True,
            "analysis_complete": analysis_complete,
            "killed": statistics["killed"],
            "survived": statistics["survived"],
            "total": total,
            "status_counts": statistics,
            **statistics,
            "mutant_statuses": [
                {"id": mutant_id, "status": status}
                for mutant_id, status in mutant_statuses
            ],
            "surviving_mutants": surviving_mutants,
            "output": output + "\n" + results_output,
        }

    def close(self) -> None:
        if self._module_workspace is not None:
            self._module_workspace.cleanup()
            self._module_workspace = None
            self._module_workspace_key = None

    def _prepare_module_workspace(
        self,
        project_dir: Path,
        source_file: Path,
        test_file: Path,
    ) -> Path:
        project_root = project_dir.resolve()
        source_path = source_file.resolve()
        test_path = test_file.resolve()

        try:
            source_relative = source_path.relative_to(project_root)
            test_relative = test_path.relative_to(project_root)
        except ValueError as exc:
            raise ValueError(
                "Module mutation source and test files must be inside project_dir"
            ) from exc

        workspace_key = (project_root, source_relative, test_relative)
        if self._module_workspace_key is not None:
            if self._module_workspace_key != workspace_key:
                raise RuntimeError(
                    "A MutationTool instance cannot be reused for a different module"
                )
            workspace = Path(self._module_workspace.name)
        else:
            self._module_workspace = tempfile.TemporaryDirectory(
                prefix="mutmut-module-"
            )
            workspace = Path(self._module_workspace.name)

            def ignore_project_artifacts(directory: str, names: list[str]) -> set[str]:
                ignored = set(names).intersection(
                    {
                        ".git",
                        ".venv",
                        "venv",
                        "__pycache__",
                        "node_modules",
                        ".pytest_cache",
                        "mutants",
                    }
                )
                if Path(directory).resolve() == project_root / "data":
                    if "runs" in names:
                        ignored.add("runs")
                return ignored

            shutil.copytree(
                project_root,
                workspace,
                dirs_exist_ok=True,
                ignore=ignore_project_artifacts,
            )
            self._module_workspace_key = workspace_key
            self._write_module_mutmut_config(
                workspace,
                source_relative,
                test_relative,
            )

        for original, relative in (
            (source_path, source_relative),
            (test_path, test_relative),
        ):
            destination = workspace / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(original, destination)

        return workspace

    @staticmethod
    def _write_module_mutmut_config(
        workspace: Path,
        source_relative: Path,
        test_relative: Path,
    ) -> None:
        pyproject = workspace / "pyproject.toml"
        only_mutate = json.dumps(str(source_relative))
        test_selection = json.dumps(test_relative.as_posix())
        settings = [
            f"source_paths = [\".\"]",
            f"only_mutate = [{only_mutate}]",
            f"pytest_add_cli_args_test_selection = [{test_selection}]",
        ]

        if pyproject.exists():
            lines = pyproject.read_text(encoding="utf-8").splitlines()
            start = next(
                (
                    index
                    for index, line in enumerate(lines)
                    if line.strip() == "[tool.mutmut]"
                ),
                None,
            )
            if start is not None:
                end = next(
                    (
                        index
                        for index in range(start + 1, len(lines))
                        if lines[index].lstrip().startswith("[")
                        and lines[index].rstrip().endswith("]")
                    ),
                    len(lines),
                )
                lines = lines[:start] + lines[end:]
            lines.extend(["", "[tool.mutmut]", *settings])
            pyproject.write_text("\n".join(lines).lstrip("\n") + "\n", encoding="utf-8")
            return

        setup_cfg = workspace / "setup.cfg"
        parser = configparser.ConfigParser()
        if setup_cfg.exists():
            parser.read(setup_cfg, encoding="utf-8")
        if not parser.has_section("mutmut"):
            parser.add_section("mutmut")
        parser.set("mutmut", "source_paths", ".")
        parser.set("mutmut", "only_mutate", str(source_relative))
        parser.set(
            "mutmut",
            "pytest_add_cli_args_test_selection",
            test_relative.as_posix(),
        )
        with setup_cfg.open("w", encoding="utf-8") as file:
            parser.write(file)

    @staticmethod
    def _failed_result(
        error: str,
        output: str = "",
        status_counts: dict | None = None,
        surviving_mutants: list[dict] | None = None,
        mutant_statuses: list[dict] | None = None,
    ) -> dict:
        counts = status_counts or {
            status: 0
            for status in (*MutationTool.MUTANT_STATUSES.values(), "unknown")
        }
        return {
            "success": False,
            "analysis_complete": False,
            "error": error,
            "killed": counts["killed"],
            "survived": counts["survived"],
            "total": sum(counts.values()),
            "status_counts": counts,
            **counts,
            "mutant_statuses": mutant_statuses or [],
            "surviving_mutants": surviving_mutants or [],
            "output": output,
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

    def _extract_mutant_statuses(self, output: str) -> list[tuple[str, str]]:
        statuses = []
        for line in output.splitlines():
            match = re.match(r"^\s*(.+):\s*(.+?)\s*$", line)
            if not match:
                continue
            mutant_id, status_label = match.groups()
            status = self.MUTANT_STATUSES.get(status_label)
            if status is None and "__mutmut_" in mutant_id:
                status = "unknown"
            if status is not None:
                statuses.append((mutant_id, status))
        return statuses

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