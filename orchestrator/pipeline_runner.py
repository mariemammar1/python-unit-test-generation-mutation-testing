
from pathlib import Path
import ast
import inspect
import json
import re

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
        max_repair_attempts: int = 3,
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
        self.react_stop_reason: str = ""
        self.react_summary: dict = {
            "new_tests_generated": 0,
            "new_tests_kept": 0,
        }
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
        previous_repair_error: str | None = None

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
                    previous_error=previous_repair_error,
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

            if repair["classification"] != "incorrect_test":
                break

            if not repair["can_repair"] or not repair["valid"]:
                previous_repair_error = repair.get("validation_error") or "No valid repair generated."
                print(f"[REPAIR] Rejected repair: {previous_repair_error}")
                continue

            previous_repair_error = None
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
        self._build_and_save_report(context, print_summary=False)

        raise RuntimeError(
            f"{error_summary}\n" + result["output"]
        )

    def coverage_measurement(self, context):
        return self.coverage_tool.measure_coverage(
            str(self.source_file),
            str(self.generated_test_file),
            cwd=str(self.project_dir),
        )

    @staticmethod
    def _extract_import_statements(code: str) -> list[str]:
        """Return top-level import lines extracted cleanly from Python test code."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return []
        imports: list[str] = []
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                segment = ast.get_source_segment(code, node)
                if segment:
                    imports.append(segment.strip())
        return imports

    def _ensure_candidate_has_imports(self, existing_code: str, candidate_code: str) -> str:
        """Prepend missing top-level imports from existing tests so validation has full context."""
        cleaned = self.test_validator.clean_generated_code(candidate_code)
        existing_imports = self._extract_import_statements(existing_code)
        candidate_imports = set(self._extract_import_statements(cleaned))
        missing_imports = [imp for imp in existing_imports if imp not in candidate_imports]
        if not missing_imports:
            return cleaned
        return "\n".join(missing_imports) + "\n\n" + cleaned

    def _merge_candidate_tests(
        self,
        existing_code: str,
        candidate_code: str,
        *,
        iteration: int,
    ) -> tuple[str, list[str]]:
        """Append new unique test functions from candidate_code onto existing_code."""
        try:
            existing_tree = ast.parse(existing_code)
            candidate_tree = ast.parse(candidate_code)
        except SyntaxError:
            return existing_code, []

        existing_imports = set(self._extract_import_statements(existing_code))
        existing_test_names = set(extract_test_function_names(existing_code))
        existing_bodies: set[str] = set()
        for node in existing_tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                body_copy = ast.FunctionDef(
                    name="_norm",
                    args=node.args,
                    body=node.body,
                    decorator_list=node.decorator_list,
                    returns=node.returns,
                )
                existing_bodies.add(ast.dump(body_copy))

        new_import_blocks: list[str] = []
        new_body_blocks: list[str] = []
        added_names: list[str] = []
        rename_counter = 1

        for node in candidate_tree.body:
            segment = ast.get_source_segment(candidate_code, node)
            if not segment:
                continue

            if isinstance(node, (ast.Import, ast.ImportFrom)):
                normalized_imp = segment.strip()
                if normalized_imp not in existing_imports:
                    new_import_blocks.append(normalized_imp)
                    existing_imports.add(normalized_imp)
                continue

            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("test_"):
                    continue
                body_copy = ast.FunctionDef(
                    name="_norm",
                    args=node.args,
                    body=node.body,
                    decorator_list=node.decorator_list,
                    returns=node.returns,
                )
                body_sig = ast.dump(body_copy)
                if body_sig in existing_bodies:
                    continue

                final_name = node.name
                if final_name in existing_test_names:
                    while True:
                        candidate_name = f"{node.name}_iter{iteration}_{rename_counter}"
                        rename_counter += 1
                        if candidate_name not in existing_test_names:
                            final_name = candidate_name
                            break
                    segment = re.sub(
                        rf"^((?:async\s+)?def\s+){re.escape(node.name)}(\s*\()",
                        rf"\1{final_name}\2",
                        segment,
                        count=1,
                    )

                existing_test_names.add(final_name)
                existing_bodies.add(body_sig)
                added_names.append(final_name)
                new_body_blocks.append(segment.strip())

        if not added_names:
            return existing_code, []

        parts = []
        if new_import_blocks:
            parts.append("\n".join(new_import_blocks))
        parts.append(existing_code.rstrip())
        parts.extend(new_body_blocks)
        merged = "\n\n".join(part for part in parts if part) + "\n"
        return merged, added_names

    @staticmethod
    def _is_better_result(candidate: dict, best: dict) -> bool:
        """Return True when candidate improves killed mutants or coverage without regression."""
        cand_mut = candidate.get("mutation_results", {})
        best_mut = best.get("mutation_results", {})
        cand_killed = int(cand_mut.get("killed", 0))
        best_killed = int(best_mut.get("killed", 0))
        cand_score = float(candidate.get("mutation_score", 0.0))
        best_score = float(best.get("mutation_score", 0.0))
        cand_cov = float(candidate.get("coverage", 0.0))
        best_cov = float(best.get("coverage", 0.0))

        if cand_killed < best_killed:
            return False
        if cand_killed > best_killed:
            return round(cand_score, 4) >= round(best_score, 4)
        if round(cand_score, 4) > round(best_score, 4):
            return True
        if cand_cov < best_cov:
            return False
        return round(cand_cov, 4) > round(best_cov, 4)

    @staticmethod
    def _call_generate_improved_tests(
        generator_fn,
        source_code: str,
        improvement_instructions: list[dict],
        *,
        module_name: str,
        existing_test_names: list[str],
        strategy_mode: str,
        previous_feedback: str,
    ) -> str:
        """Call generate_improved_tests while staying compatible with minimal test doubles."""
        kwargs: dict = {"module_name": module_name}
        try:
            params = inspect.signature(generator_fn).parameters
            accepts_var_kw = any(
                p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
            )
            if accepts_var_kw or "existing_test_names" in params:
                kwargs["existing_test_names"] = existing_test_names
            if accepts_var_kw or "strategy_mode" in params:
                kwargs["strategy_mode"] = strategy_mode
            if accepts_var_kw or "previous_feedback" in params:
                kwargs["previous_feedback"] = previous_feedback
        except (TypeError, ValueError):
            pass

        return generator_fn(source_code, improvement_instructions, **kwargs)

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
        self.state.coverage = float(context["coverage_measurement"]["coverage"])

        best_test_code = self.generated_test_file.read_text(encoding="utf-8")
        initial_test_names = extract_test_function_names(best_test_code)
        best_test_names = list(initial_test_names)

        initial_results = {
            "coverage": context["coverage_measurement"]["coverage"],
            "mutation_score": self.state.mutation_score,
            "mutation_results": initial_mutation_results,
            "test_count": len(initial_test_names),
        }

        self.initial_results = initial_results
        best_results = initial_results
        total_new_tests_generated = 0
        last_feedback = ""

        while (
            self.controller.should_continue(len(self.state.surviving_mutants))
            and self.react_agent.decide_action(self.state) != "stop"
        ):
            thought = self.react_agent.think(self.state)
            iteration = self.controller.start_iteration()
            self.state.current_iteration = iteration

            print(
                f"\n[REACT] Improvement iteration {iteration}/{self.controller.max_iterations} "
                f"| {thought['thought']}"
            )

            improvement_instructions, strategy_mode = (
                self.react_agent.select_target_instructions(self.state)
            )
            targeted_ids = [
                item.get("mutant_id", "unknown")
                for item in improvement_instructions
            ]

            try:
                improved_code = self._call_generate_improved_tests(
                    self.test_generator.generate_improved_tests,
                    self.source_code,
                    improvement_instructions,
                    module_name=self.module_name,
                    existing_test_names=best_test_names,
                    strategy_mode=strategy_mode,
                    previous_feedback=last_feedback,
                )
            except TimeoutError as exc:
                self.generated_test_file.write_text(best_test_code, encoding="utf-8")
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
                self.final_results = best_results
                self.react_stop_reason = "ollama_timeout"
                self._build_and_save_report(context, print_summary=False)
                raise OllamaTimeoutError(error_msg) from exc

            candidate_for_validation = self._ensure_candidate_has_imports(
                best_test_code,
                improved_code,
            )
            validation = self.test_validator.validate(candidate_for_validation)

            if not validation["valid"]:
                errors = "; ".join(validation.get("errors", [])) or "validation failed"
                print(
                    f"[REACT] Candidate validation failed ({errors}); "
                    "keeping previous tests and rotating strategy."
                )
                last_feedback = f"Candidate rejected by validator: {errors}"
                self.react_agent.observe_iteration_result(
                    self.state,
                    iteration=iteration,
                    strategy_mode=strategy_mode,
                    targeted_mutant_ids=targeted_ids,
                    valid=False,
                    improved=False,
                    mutants_killed_delta=0,
                    coverage_delta=0.0,
                    mutation_score_delta=0.0,
                    new_tests_generated=0,
                    new_tests_kept=0,
                    reason=f"invalid_generated_code: {errors}",
                )
                continue

            merged_code, added_names = self._merge_candidate_tests(
                best_test_code,
                validation["code"],
                iteration=iteration,
            )
            if not added_names:
                print("[REACT] Candidate produced no new unique tests; rotating strategy.")
                last_feedback = (
                    "Candidate produced only duplicate or non-test code; "
                    "write genuinely new test_* functions."
                )
                self.react_agent.observe_iteration_result(
                    self.state,
                    iteration=iteration,
                    strategy_mode=strategy_mode,
                    targeted_mutant_ids=targeted_ids,
                    valid=True,
                    improved=False,
                    mutants_killed_delta=0,
                    coverage_delta=0.0,
                    mutation_score_delta=0.0,
                    new_tests_generated=0,
                    new_tests_kept=0,
                    reason="no_new_unique_tests",
                )
                continue

            total_new_tests_generated += len(added_names)
            self.generated_test_file.write_text(merged_code, encoding="utf-8")

            pytest_result = self.pytest_tool.run_tests(
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            if not pytest_result["success"]:
                self.generated_test_file.write_text(best_test_code, encoding="utf-8")
                failure_excerpt = (pytest_result.get("output") or "").splitlines()[-6:]
                failure_summary = " | ".join(
                    line.strip() for line in failure_excerpt if line.strip()
                )
                print(
                    f"[REACT] Candidate tests failed pytest ({len(added_names)} rejected); "
                    "rolled back to best tests and continuing."
                )
                last_feedback = f"Candidate failed pytest: {failure_summary[:240]}"
                self.react_agent.observe_iteration_result(
                    self.state,
                    iteration=iteration,
                    strategy_mode=strategy_mode,
                    targeted_mutant_ids=targeted_ids,
                    valid=False,
                    improved=False,
                    mutants_killed_delta=0,
                    coverage_delta=0.0,
                    mutation_score_delta=0.0,
                    new_tests_generated=len(added_names),
                    new_tests_kept=0,
                    reason="pytest_failed_rolled_back",
                )
                continue

            coverage_result = self.coverage_tool.measure_coverage(
                str(self.source_file),
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            mutation_results = self.mutation_tool.run_mutation_testing(
                str(self.project_dir)
            )
            candidate_total = int(mutation_results.get("total", 0))
            candidate_killed = int(mutation_results.get("killed", 0))
            candidate_score = (
                (candidate_killed / candidate_total) * 100
                if candidate_total > 0
                else 0.0
            )
            candidate_coverage = float(coverage_result["coverage"])
            candidate_results = {
                "coverage": candidate_coverage,
                "mutation_score": candidate_score,
                "mutation_results": mutation_results,
                "iteration": iteration,
                "test_count": len(extract_test_function_names(merged_code)),
            }

            best_killed = int(best_results["mutation_results"].get("killed", 0))
            killed_delta = candidate_killed - best_killed
            cov_delta = candidate_coverage - float(best_results["coverage"])
            score_delta = candidate_score - float(best_results["mutation_score"])
            improved = self._is_better_result(candidate_results, best_results)

            if improved:
                best_test_code = merged_code
                best_test_names = extract_test_function_names(merged_code)
                best_results = candidate_results
                self.state.coverage = candidate_coverage
                self.state = self.react_agent.update_state_from_mutation_results(
                    self.state,
                    mutation_results,
                )
                kept_count = len(added_names)
                last_feedback = (
                    f"Iteration {iteration} succeeded (+{killed_delta} mutants killed, "
                    f"+{cov_delta:.2f}% coverage). Target remaining surviving mutants."
                )
                print(
                    f"[REACT] Improved at iteration {iteration}: "
                    f"coverage={candidate_coverage:.2f}%, mutation_score={candidate_score:.2f}%, "
                    f"killed={candidate_killed}/{candidate_total}"
                )
                obs_reason = "improved"
            else:
                self.generated_test_file.write_text(best_test_code, encoding="utf-8")
                kept_count = 0
                last_feedback = (
                    f"Iteration {iteration} under '{strategy_mode}' produced 0 gain "
                    f"(killed_delta={killed_delta}, coverage_delta={cov_delta:.2f}%). "
                    "Avoid redundant tests and target edge-case behavior of remaining mutants."
                )
                print(
                    f"[REACT] No improvement at iteration {iteration} "
                    f"(killed={candidate_killed}/{candidate_total}); rolled back non-improving tests."
                )
                obs_reason = "no_metric_improvement_rolled_back"

            self.react_agent.observe_iteration_result(
                self.state,
                iteration=iteration,
                strategy_mode=strategy_mode,
                targeted_mutant_ids=targeted_ids,
                valid=True,
                improved=improved,
                mutants_killed_delta=killed_delta,
                coverage_delta=cov_delta,
                mutation_score_delta=score_delta,
                new_tests_generated=len(added_names),
                new_tests_kept=kept_count,
                reason=obs_reason,
            )

        self.generated_test_file.write_text(best_test_code, encoding="utf-8")
        self.final_results = best_results
        self.react_stop_reason = self.react_agent.determine_stop_reason(self.state)
        self.react_summary = {
            "new_tests_generated": total_new_tests_generated,
            "new_tests_kept": max(0, best_results["test_count"] - initial_results["test_count"]),
        }

        return {
            "initial": self.initial_results,
            "final": self.final_results,
            "iterations": self.controller.current_iteration,
            "stop_reason": self.react_stop_reason,
        }

    
    def _build_and_save_report(self, context, *, print_summary: bool = True):

        def summarize_results(results):
            mutation = results.get("mutation_results", {})
            fallback_count = (
                len(
                    extract_test_function_names(
                        self.generated_test_file.read_text(encoding="utf-8")
                    )
                )
                if self.generated_test_file.exists()
                else 0
            )

            return {
                "coverage": results.get("coverage", 0.0),
                "mutation_score": results.get("mutation_score", 0.0),
                "total_mutants": mutation.get("total", 0),
                "killed_mutants": mutation.get("killed", 0),
                "surviving_mutants_count": mutation.get("survived", 0),
                "surviving_mutants": mutation.get("surviving_mutants", []),
                "iteration": results.get("iteration", 0),
                "test_count": results.get("test_count", fallback_count),
            }

        initial = summarize_results(self.initial_results)
        final = summarize_results(self.final_results)
        stop_reason = self.react_stop_reason or self.react_agent.determine_stop_reason(
            self.state
        )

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
                "mutants_killed_improvement": (
                    final["killed_mutants"] - initial["killed_mutants"]
                ),
                "mutants_surviving_reduction": (
                    initial["surviving_mutants_count"] - final["surviving_mutants_count"]
                ),
                "initial_tests_count": initial["test_count"],
                "final_tests_count": final["test_count"],
                "new_tests_generated": self.react_summary.get("new_tests_generated", 0),
                "new_tests_kept": max(0, final["test_count"] - initial["test_count"]),
                "iterations": self.controller.current_iteration,
                "max_iterations": self.controller.max_iterations,
                "react_stop_reason": stop_reason,
                "all_mutants_killed": final["surviving_mutants_count"] == 0,
                "iteration_history": self.state.iteration_history,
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

        if print_summary:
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

            print(
                "Tests (initial -> final):",
                f"{report['summary']['initial_tests_count']} -> {report['summary']['final_tests_count']}",
                f"(generated={report['summary']['new_tests_generated']}, kept={report['summary']['new_tests_kept']})",
            )
            print(
                "Mutants killed gain:",
                report["summary"]["mutants_killed_improvement"],
            )
            print("Iterations:", self.controller.current_iteration)
            print("ReAct stop reason:", stop_reason)
            print("All mutants killed:", report["summary"]["all_mutants_killed"])
            print("Report saved to:", self.report_file)

        return report

    def final_report(self, context):
        return self._build_and_save_report(context, print_summary=True)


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
