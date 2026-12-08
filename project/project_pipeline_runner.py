import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from orchestrator.pipeline_runner import PipelineRunner
from project.project_analyzer import ProjectAnalyzer

ModuleCallback = Callable[..., None]


class ProjectPipelineRunner:
    """
    Runs the existing testing pipeline on every Python module
    detected inside a project.
    """

    def __init__(
        self,
        project_dir: str | Path,
        runner_factory: Callable = PipelineRunner,
    ):
        self.project_dir = Path(project_dir).resolve()
        self.runner_factory = runner_factory

    def run(
        self,
        *,
        on_modules_detected: ModuleCallback | None = None,
        on_module_start: ModuleCallback | None = None,
        on_module_complete: ModuleCallback | None = None,
    ) -> dict[str, Any]:
        """
        Analyze the project, then execute the existing pipeline
        for each detected Python module.
        """

        if not self.project_dir.exists():
            raise FileNotFoundError(self.project_dir)

        analyzer = ProjectAnalyzer()
        modules = analyzer.analyze(self.project_dir)
        if on_modules_detected is not None:
            on_modules_detected(modules)

        results = []

        for index, module in enumerate(modules, start=1):
            source_file = Path(module.file_path)

            relative_path = module.relative_path
            module_name = module.module_name

            module_path = Path(module.relative_path)

            generated_test_file = (
                self.project_dir
                / "tests"
                / "generated"
                / module_path.parent
                / f"test_{module_path.stem}_ai.py"
            )

            report_file = (
                self.project_dir
                / "reports"
                / "modules"
                / module_path.parent
                / f"{module_path.stem}_report.json"
            )

            if on_module_start is not None:
                on_module_start(module, index, len(modules))

            try:
                runner = self.runner_factory(
                    source_file=source_file,
                    generated_test_file=generated_test_file,
                    report_file=report_file,
                    project_dir=self.project_dir,
                    module_name=module_name,
                    isolate_mutation_testing=True,
                )
                pipeline_result = runner.run()

                verification = runner.pytest_tool.run_tests(
                    str(generated_test_file),
                    cwd=str(self.project_dir),
                )
                final_coverage = runner.coverage_tool.measure_coverage(
                    str(source_file),
                    str(generated_test_file),
                    cwd=str(self.project_dir),
                )
                final_report = pipeline_result.get("final_report", {})
                final_report = final_report if isinstance(final_report, dict) else {}
                final_metrics = final_report.get("final", {})
                errors = []

                if not verification.get("success", False):
                    errors.append("Final generated test suite failed.")
                if not final_coverage.get("success", False):
                    errors.append("Final coverage measurement failed.")
                if final_metrics.get("mutation_analysis_complete") is False:
                    errors.append("Mutation testing analysis was incomplete.")

                verification_summary = {
                    "success": bool(verification.get("success")),
                    "passed": int(verification.get("passed", 0)),
                    "failed": int(verification.get("failed", 0)),
                    "errors": int(verification.get("errors", 0)),
                }
                coverage_summary = {
                    "success": bool(final_coverage.get("success")),
                    "coverage": final_coverage.get("coverage"),
                    "covered_statements": int(
                        final_coverage.get("covered_statements", 0)
                    ),
                    "total_statements": int(
                        final_coverage.get("total_statements", 0)
                    ),
                }
                if final_report:
                    final_metrics["coverage"] = coverage_summary["coverage"]
                    final_metrics["covered_statements"] = coverage_summary[
                        "covered_statements"
                    ]
                    final_metrics["total_statements"] = coverage_summary[
                        "total_statements"
                    ]
                    final_report["project_verification"] = verification_summary
                    final_report["project_coverage_verification"] = coverage_summary
                    if errors:
                        report_summary = final_report.setdefault("summary", {})
                        report_summary["status"] = "failed"
                        report_summary["error"] = " ".join(errors)
                    report_file.parent.mkdir(parents=True, exist_ok=True)
                    report_file.write_text(
                        json.dumps(final_report, indent=4),
                        encoding="utf-8",
                    )

                module_result = {
                    "module": module_name,
                    "source_file": Path(relative_path).as_posix(),
                    "generated_test_file": str(generated_test_file),
                    "report_file": str(report_file),
                    "status": "failed" if errors else "success",
                    "result": pipeline_result,
                    "pytest_verification": verification_summary,
                    "coverage_verification": coverage_summary,
                }
                if errors:
                    module_result["error"] = " ".join(errors)

            except Exception as exc:
                failure_report = {
                    "run_type": "project_module",
                    "module": module_name,
                    "source_file": str(source_file),
                    "generated_test_file": str(generated_test_file),
                    "summary": {
                        "status": "failed",
                        "error": str(exc),
                    },
                }
                report_file.parent.mkdir(parents=True, exist_ok=True)
                report_file.write_text(
                    json.dumps(failure_report, indent=4),
                    encoding="utf-8",
                )
                module_result = {
                    "module": module_name,
                    "source_file": Path(relative_path).as_posix(),
                    "generated_test_file": str(generated_test_file),
                    "report_file": str(report_file),
                    "status": "failed",
                    "error": str(exc),
                    "result": {"final_report": failure_report},
                }

            results.append(module_result)
            if on_module_complete is not None:
                on_module_complete(module_result)

        return {
            "project_dir": str(self.project_dir),
            "total_modules": len(modules),
            "successful_modules": sum(
                result["status"] == "success"
                for result in results
            ),
            "failed_modules": sum(
                result["status"] == "failed"
                for result in results
            ),
            "module_results": results,
        }