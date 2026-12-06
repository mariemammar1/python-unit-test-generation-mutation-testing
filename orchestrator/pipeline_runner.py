
from pathlib import Path
import json

from llm.llm_client import LLMClient, OllamaTimeoutError
from tools.test_generator import TestGenerator
from tools.test_validator import TestValidator
from tools.pytest_tool import PytestTool
from tools.coverage_tool import CoverageTool
from tools.mutation_tool import MutationTool

from agent.state import AgentState
from agent.react_agent import ReactAgent
from agent.test_repair_agent import TestRepairAgent, extract_test_function_names
from orchestrator.pipeline_controller import PipelineController
from orchestrator.workflow import WorkflowOrchestrator


class PipelineRunner:
    def __init__(
        self,
        max_iterations: int = 3,
        source_file: str | Path | None = None,
        generated_test_file: str | Path | None = None,
        report_file: str | Path | None = None,
        project_dir: str | Path | None = None,
        module_name: str | None = None,
        llm_timeout: float | None = None,
        max_repair_attempts: int = 2,
    ):
        if max_repair_attempts < 0:
            raise ValueError("max_repair_attempts cannot be negative")
        self.project_dir = (
            Path(project_dir).resolve()
            if project_dir is not None
            else Path(__file__).resolve().parent.parent
        )

        self.source_file = (
            Path(source_file).resolve()
            if source_file is not None
            else self.project_dir / "src" / "subject" / "calculator.py"
        )

        self.generated_test_file = (
            Path(generated_test_file).resolve()
            if generated_test_file is not None
            else self.project_dir / "tests" / "subject" / "test_calculator_ai.py"
        )

        self.report_file = (
            Path(report_file).resolve()
            if report_file is not None
            else self.project_dir / "reports" / "final_report.json"
        )

        if module_name is not None:
            self.module_name = module_name
        else:
            src_root = self.project_dir / "src"
            try:
                rel = self.source_file.relative_to(src_root)
                self.module_name = ".".join(rel.with_suffix("").parts)
            except ValueError:
                self.module_name = self.source_file.stem

        self.llm_client = LLMClient(timeout=llm_timeout)
        self.test_generator = TestGenerator(self.llm_client)
        self.test_validator = TestValidator()
        self.test_repair_agent = TestRepairAgent(
            self.llm_client,
            self.test_validator,
        )
        self.pytest_tool = PytestTool()
        self.coverage_tool = CoverageTool()
        self.mutation_tool = MutationTool()

        self.react_agent = ReactAgent()
        self.controller = PipelineController(max_iterations)
        self.max_repair_attempts = max_repair_attempts

        self.state = AgentState(max_iterations=max_iterations)

        self.source_code = self.source_file.read_text(
            encoding="utf-8"
        )

        self.initial_results = {}
        self.final_results = {}
        self.improvement_failure: dict | None = None
        self.test_repair_report: dict = {
            "initially_generated_tests": [],
            "initially_failed_tests": [],
            "repaired_tests": [],
            "unresolved_failures": [],
            "repair_attempts": 0,
            "max_repair_attempts": max_repair_attempts,
            "final_pytest": None,
            "diagnosis": None,
        }

    def code_analysis(self, context):
        if not self.source_file.exists():
            raise FileNotFoundError(self.source_file)

        return {
            "source_file": str(self.source_file),
            "source_code": self.source_code,
            "status": "success",
        }

    def initial_test_generation(self, context):
         # Remove tests generated during a previous pipeline execution
        if self.generated_test_file.exists():
            self.generated_test_file.unlink()

        # Generate initial tests using Ollama
        try:
            generated_code = self.test_generator.generate_initial_tests(
                self.source_code,
                module_name=self.module_name,
            )
        except TimeoutError as exc:
            raise OllamaTimeoutError(
                f"Initial Test Generation stage failed due to Ollama timeout: {exc}"
            ) from exc

        validation = self.test_validator.validate(generated_code)

        if not validation["valid"]:
            raise ValueError(
                "Generated tests contain invalid Python syntax: "
                + str(validation["error"])
            )

        self.generated_test_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.generated_test_file.write_text(
            validation["code"],
            encoding="utf-8",
        )

        self.state.generated_tests = [validation["code"]]
        self.test_repair_report["initially_generated_tests"] = (
            extract_test_function_names(validation["code"])
        )

        return {
            "test_file": str(self.generated_test_file),
            "valid": True,
            "generated_code": validation["code"],
        }

    def test_validation(self, context):
        generated_code = context["initial_test_generation"]["generated_code"]
        return self.test_validator.validate(generated_code)

    def pytest_execution(self, context):
        result = self.pytest_tool.run_tests(
            str(self.generated_test_file),
            cwd=str(self.project_dir),
        )

        initially_failed = list(result.get("failed_tests", []))
        self.test_repair_report["initially_failed_tests"] = initially_failed

        if result["success"]:
            self.test_repair_report["final_pytest"] = {
                "success": True,
                "passed": result["passed"],
                "failed": result["failed"],
                "errors": result["errors"],
            }
            return result

        self.test_repair_report["unresolved_failures"] = list(initially_failed)

        for attempt in range(1, self.max_repair_attempts + 1):
            print(
                f"\n[REPAIR] Pytest failed; repair attempt "
                f"{attempt}/{self.max_repair_attempts}"
            )
            current_test_code = self.generated_test_file.read_text(encoding="utf-8")

            try:
                repair = self.test_repair_agent.analyze_and_repair(
                    source_code=self.source_code,
                    test_code=current_test_code,
                    pytest_output=result["output"],
                    failed_tests=result.get("failed_tests", []),
                    module_name=self.module_name,
                )
            except TimeoutError as exc:
                self.test_repair_report["repair_attempts"] = attempt
                self.test_repair_report["diagnosis"] = {
                    "classification": "ambiguous_behavior",
                    "reason": f"Test repair timed out: {exc}",
                }
                break

            self.test_repair_report["repair_attempts"] = attempt
            self.test_repair_report["diagnosis"] = {
                "classification": repair["classification"],
                "reason": repair["reason"],
            }

            print(
                f"[REPAIR] Diagnosis: {repair['classification']} "
                f"(can_repair={repair['can_repair']}): {repair['reason']}"
            )

            if not repair["can_repair"] or not repair["valid"]:
                if repair.get("validation_error"):
                    print(f"[REPAIR] Rejected repair: {repair['validation_error']}")
                break

            self.generated_test_file.write_text(
                repair["repaired_code"],
                encoding="utf-8",
            )
            self.state.generated_tests = [repair["repaired_code"]]

            result = self.pytest_tool.run_tests(
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            remaining_failed = list(result.get("failed_tests", []))
            self.test_repair_report["repaired_tests"] = [
                name for name in initially_failed if name not in remaining_failed
            ]
            self.test_repair_report["unresolved_failures"] = remaining_failed

            if result["success"]:
                self.test_repair_report["final_pytest"] = {
                    "success": True,
                    "passed": result["passed"],
                    "failed": result["failed"],
                    "errors": result["errors"],
                }
                return result

        self.test_repair_report["final_pytest"] = {
            "success": False,
            "passed": result["passed"],
            "failed": result["failed"],
            "errors": result["errors"],
        }
        diagnosis = self.test_repair_report["diagnosis"] or {
            "classification": "unknown",
            "reason": "Generated tests failed in pytest.",
        }
        error_summary = (
            f"Generated tests failed in pytest "
            f"({diagnosis['classification']}: {diagnosis['reason']})"
        )
        self.improvement_failure = {
            "stage": "pytest_execution",
            "iteration": self.test_repair_report["repair_attempts"],
            "error": error_summary,
        }
        self.final_report(context)

        raise RuntimeError(
            f"{error_summary}\n" + result["output"]
        )

    def coverage_measurement(self, context):
        return self.coverage_tool.measure_coverage(
            str(self.source_file),
            str(self.generated_test_file),
            cwd=str(self.project_dir),
        )

    def mutation_testing(self, context):
        initial_mutation_results = (
            self.mutation_tool.run_mutation_testing(
                str(self.project_dir)
            )
        )

        self.state = self.react_agent.update_state_from_mutation_results(
            self.state,
            initial_mutation_results,
        )

        initial_results = {
            "coverage": context["coverage_measurement"]["coverage"],
            "mutation_score": self.state.mutation_score,
            "mutation_results": initial_mutation_results,
        }

        self.initial_results = initial_results
        current_results = initial_results

        while self.controller.should_continue(
            len(self.state.surviving_mutants)
        ):
            iteration = self.controller.start_iteration()

            print(
                f"\n[REACT] Improvement iteration {iteration}"
            )

            improvement_instructions = (
                self.react_agent.analyze_and_prepare_improvements(
                    self.state
                )
            )

            try:
                improved_code = (
                    self.test_generator.generate_improved_tests(
                        self.source_code,
                        improvement_instructions,
                        module_name=self.module_name,
                    )
                )
            except TimeoutError as exc:
                error_msg = (
                    f"ReAct Test Improvement timed out at iteration "
                    f"{iteration}: {exc}"
                )
                print(f"[REACT] {error_msg}")
                self.improvement_failure = {
                    "stage": "test_improvement",
                    "iteration": iteration,
                    "error": error_msg,
                }
                self.final_results = current_results
                self.final_report(context)
                raise OllamaTimeoutError(error_msg) from exc

            validation = self.test_validator.validate(
                improved_code
            )

            if not validation["valid"]:
                print("[REACT] Invalid generated code; stopping loop.")
                break

            with self.generated_test_file.open(
                "a",
                encoding="utf-8",
            ) as file:
                file.write("\n\n")
                file.write(validation["code"])

            pytest_result = self.pytest_tool.run_tests(
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            if not pytest_result["success"]:
                print("[REACT] Improved tests failed; stopping loop.")
                break

            coverage_result = self.coverage_tool.measure_coverage(
                str(self.source_file),
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            mutation_results = (
                self.mutation_tool.run_mutation_testing(
                    str(self.project_dir)
                )
            )

            self.state.current_iteration = iteration

            self.state = (
                self.react_agent.update_state_from_mutation_results(
                    self.state,
                    mutation_results,
                )
            )

            current_results = {
                "coverage": coverage_result["coverage"],
                "mutation_score": self.state.mutation_score,
                "mutation_results": mutation_results,
                "iteration": iteration,
            }

        self.final_results = current_results

        return {
            "initial": self.initial_results,
            "final": self.final_results,
            "iterations": self.controller.current_iteration,
        }

    
    def final_report(self, context):

        def summarize_results(results):
            mutation = results.get("mutation_results", {})

            return {
                "coverage": results.get("coverage", 0.0),
                "mutation_score": results.get("mutation_score", 0.0),
                "total_mutants": mutation.get("total", 0),
                "killed_mutants": mutation.get("killed", 0),
                "surviving_mutants_count": mutation.get("survived", 0),
                "surviving_mutants": mutation.get("surviving_mutants", []),
                "iteration": results.get("iteration", 0),
            }

        initial = summarize_results(self.initial_results)
        final = summarize_results(self.final_results)

        report = {
            "source_file": str(self.source_file),
            "generated_test_file": str(self.generated_test_file),

            "summary": {
                "coverage_improvement": round(
                    final["coverage"] - initial["coverage"], 2
                ),
                "mutation_score_improvement": round(
                    final["mutation_score"] - initial["mutation_score"], 2
                ),
                "iterations": self.controller.current_iteration,
                "all_mutants_killed": final["surviving_mutants_count"] == 0,
                **(
                    {
                        "status": "failed",
                        "failed_stage": self.improvement_failure["stage"],
                        "failed_iteration": self.improvement_failure["iteration"],
                        "error": self.improvement_failure["error"],
                    }
                    if self.improvement_failure is not None
                    else {}
                ),
            },

            "initial": initial,
            "final": final,
            "test_repair": self.test_repair_report,
        }

        self.report_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.report_file.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8",
        )

        print("\n===== FINAL REPORT =====")
        print("Initial coverage:", initial["coverage"])
        print("Final coverage:", final["coverage"])
        print("Coverage improvement:", report["summary"]["coverage_improvement"])

        print("Initial mutation score:", initial["mutation_score"])
        print("Final mutation score:", final["mutation_score"])
        print(
            "Mutation score improvement:",
            report["summary"]["mutation_score_improvement"],
        )

        print("Iterations:", self.controller.current_iteration)
        print("All mutants killed:", report["summary"]["all_mutants_killed"])
        print("Report saved to:", self.report_file)

        return report


    def run(self):
        handlers = {
            "code_analysis": self.code_analysis,
            "initial_test_generation": self.initial_test_generation,
            "test_validation": self.test_validation,
            "pytest_execution": self.pytest_execution,
            "coverage_measurement": self.coverage_measurement,
            "mutation_testing": self.mutation_testing,
            "final_report": self.final_report,
        }

        workflow = WorkflowOrchestrator(handlers)

        return workflow.run()


if __name__ == "__main__":
    runner = PipelineRunner(max_iterations=3)
    runner.run()
