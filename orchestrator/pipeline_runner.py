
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
        isolate_mutation_testing: bool = False,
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
        self.isolate_mutation_testing = isolate_mutation_testing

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

    def _save_debug_artifact(self, filename: str, content: str) -> None:
        """Persist raw/cleaned LLM outputs under reports/debug for troubleshooting."""
        try:
            debug_dir = self.report_file.parent / "debug"
            debug_dir.mkdir(parents=True, exist_ok=True)
            (debug_dir / filename).write_text(content or "", encoding="utf-8")
        except OSError:
            pass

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

        self._save_debug_artifact("initial_raw_llm.txt", generated_code)
        validation = self.test_validator.validate(generated_code)
        self._save_debug_artifact(
            "initial_cleaned_candidate.py",
            validation.get("code", ""),
        )

        if not validation["valid"] and self.max_repair_attempts > 0:
            repair_fn = getattr(self.test_generator, "repair_syntax_errors", None)
            if callable(repair_fn):
                max_syntax_repairs = min(2, max(1, self.max_repair_attempts))
                candidate_to_fix = validation.get("code") or generated_code
                for attempt in range(1, max_syntax_repairs + 1):
                    val_error = str(validation.get("error") or "invalid syntax")
                    print(
                        f"[INITIAL] Invalid syntax/validation ({val_error}); "
                        f"attempting bounded repair {attempt}/{max_syntax_repairs}"
                    )
                    try:
                        repaired_raw = repair_fn(
                            candidate_to_fix,
                            self.source_code,
                            val_error,
                            module_name=self.module_name,
                        )
                    except TimeoutError as exc:
                        raise OllamaTimeoutError(
                            f"Initial Test Generation syntax repair timed out: {exc}"
                        ) from exc

                    self._save_debug_artifact(
                        f"initial_syntax_repair_{attempt}_raw.txt",
                        repaired_raw,
                    )
                    validation = self.test_validator.validate(repaired_raw)
                    self._save_debug_artifact(
                        f"initial_syntax_repair_{attempt}_cleaned.py",
                        validation.get("code", ""),
                    )
                    if validation["valid"]:
                        break
                    candidate_to_fix = validation.get("code") or repaired_raw

        if not validation["valid"]:
            raise ValueError(
                "Generated tests contain invalid Python syntax: "
                + str(validation.get("error") or "unknown validation error")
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
                repair_fn = self.test_repair_agent.analyze_and_repair
                repair_kwargs = {
                    "source_code": self.source_code,
                    "test_code": current_test_code,
                    "pytest_output": result["output"],
                    "failed_tests": result.get("failed_tests", []),
                    "module_name": self.module_name,
                    "previous_error": previous_repair_error,
                }
                try:
                    params = inspect.signature(repair_fn).parameters
                    if "project_dir" in params or any(
                        p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
                    ):
                        repair_kwargs["project_dir"] = self.project_dir
                except (TypeError, ValueError):
                    pass
                repair = repair_fn(**repair_kwargs)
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
                previous_repair_error = None
                self.test_repair_report["final_pytest"] = {
                    "success": True,
                    "passed": result["passed"],
                    "failed": result["failed"],
                    "errors": result["errors"],
                }
                return result

            failed_summary = ", ".join(remaining_failed) or "unknown failure"
            excerpt = "\n".join((result.get("output") or "").splitlines()[-12:])
            previous_repair_error = (
                f"Repair attempt {attempt} was syntactically valid, but pytest still failed on "
                f"[{failed_summary}]. Fix ALL remaining assertion/exception mismatches below:\n"
                f"{excerpt}"
            )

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
    ) -> tuple[str, list[str], int, list[tuple[str, str]]]:
        """Append new unique test functions from candidate_code onto existing_code.

        Returns `(merged_code, added_names, skipped_duplicates, extra_imports)`.
        """
        try:
            existing_tree = ast.parse(existing_code)
            candidate_tree = ast.parse(candidate_code)
        except SyntaxError:
            return existing_code, [], 0, []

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
        new_body_blocks: list[tuple[str, str]] = []
        added_names: list[str] = []
        skipped_duplicates = 0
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
                    skipped_duplicates += 1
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
                new_body_blocks.append((final_name, segment.strip()))

        if not added_names:
            return existing_code, [], skipped_duplicates, []

        merged = self._assemble_test_code(
            existing_code,
            new_import_blocks,
            [block for _, block in new_body_blocks],
        )
        return merged, added_names, skipped_duplicates, new_import_blocks

    @staticmethod
    def _assemble_test_code(
        base_code: str,
        extra_imports: list[str],
        test_blocks: list[str],
    ) -> str:
        parts = []
        if extra_imports:
            parts.append("\n".join(extra_imports))
        parts.append(base_code.rstrip())
        parts.extend(test_blocks)
        return "\n\n".join(part for part in parts if part) + "\n"

    @staticmethod
    def _split_top_level_test_blocks(code: str, target_names: list[str]) -> list[tuple[str, str]]:
        """Extract `(func_name, source)` pairs for target_names from valid test code."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return []
        target_set = set(target_names)
        blocks: list[tuple[str, str]] = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in target_set:
                seg = ast.get_source_segment(code, node)
                if seg:
                    blocks.append((node.name, seg.strip()))
        return blocks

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
        existing_tests_code: str,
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
            if accepts_var_kw or "existing_tests_code" in params:
                kwargs["existing_tests_code"] = existing_tests_code
            if accepts_var_kw or "strategy_mode" in params:
                kwargs["strategy_mode"] = strategy_mode
            if accepts_var_kw or "previous_feedback" in params:
                kwargs["previous_feedback"] = previous_feedback
        except (TypeError, ValueError):
            pass

        return generator_fn(source_code, improvement_instructions, **kwargs)

    def _run_mutation_testing(self) -> dict:
        if self.isolate_mutation_testing:
            results = self.mutation_tool.run_mutation_testing(
                str(self.project_dir),
                source_file=str(self.source_file),
                test_file=str(self.generated_test_file),
            )
        else:
            results = self.mutation_tool.run_mutation_testing(
                str(self.project_dir)
            )

        if results.get("success") is False:
            detail = results.get("error") or results.get("output") or "unknown error"
            raise RuntimeError(
                f"Mutation testing failed for {self.module_name}: {detail}"
            )

        return results

    def mutation_testing(self, context):
        initial_mutation_results = self._run_mutation_testing()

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
                    existing_tests_code=best_test_code,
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

            self._save_debug_artifact(f"react_iter_{iteration}_raw.txt", improved_code)
            candidate_for_validation = self._ensure_candidate_has_imports(
                best_test_code,
                improved_code,
            )
            validation = self.test_validator.validate(candidate_for_validation)
            self._save_debug_artifact(
                f"react_iter_{iteration}_cleaned.py",
                validation.get("code", ""),
            )

            if not validation["valid"]:
                error_detail = str(validation.get("error") or "validation failed")
                print(
                    f"[REACT] Candidate validation failed ({error_detail}); "
                    "keeping previous tests and rotating strategy."
                )
                last_feedback = f"Candidate rejected by validator: {error_detail}"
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
                    reason=f"invalid_generated_code: {error_detail}",
                    tests_executed=False,
                    candidate_diagnostics={
                        "validation_error": error_detail,
                        "total_candidates": 0,
                        "passed_candidates": 0,
                        "failed_candidates": 0,
                        "duplicate_skipped": 0,
                        "kept_candidates": 0,
                    },
                )
                continue

            merged_code, added_names, duplicate_skipped, extra_imports = (
                self._merge_candidate_tests(
                    best_test_code,
                    validation["code"],
                    iteration=iteration,
                )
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
                    tests_executed=False,
                    candidate_diagnostics={
                        "total_candidates": 0,
                        "passed_candidates": 0,
                        "failed_candidates": 0,
                        "duplicate_skipped": duplicate_skipped,
                        "kept_candidates": 0,
                    },
                )
                continue

            total_new_tests_generated += len(added_names)
            self.generated_test_file.write_text(merged_code, encoding="utf-8")

            pytest_result = self.pytest_tool.run_tests(
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            per_test_results: list[dict] = []
            passing_names: list[str] = []
            failing_feedback_parts: list[str] = []

            if pytest_result["success"]:
                passing_names = list(added_names)
                per_test_results = [
                    {"name": name, "status": "passed", "error": None}
                    for name in added_names
                ]
            elif len(added_names) > 1:
                # Isolate individually passing tests from failing siblings in the same batch
                candidate_blocks = self._split_top_level_test_blocks(merged_code, added_names)
                kept_blocks: list[str] = []
                for cand_name, cand_src in candidate_blocks:
                    single_code = self._assemble_test_code(
                        best_test_code,
                        extra_imports,
                        [cand_src],
                    )
                    self.generated_test_file.write_text(single_code, encoding="utf-8")
                    single_res = self.pytest_tool.run_tests(
                        str(self.generated_test_file),
                        cwd=str(self.project_dir),
                    )
                    if single_res["success"]:
                        passing_names.append(cand_name)
                        kept_blocks.append(cand_src)
                        per_test_results.append({"name": cand_name, "status": "passed", "error": None})
                    else:
                        err_lines = [
                            line.strip()
                            for line in (single_res.get("output") or "").splitlines()[-4:]
                            if line.strip()
                        ]
                        err_msg = " | ".join(err_lines)[:180]
                        failing_feedback_parts.append(f"{cand_name}: {err_msg}")
                        per_test_results.append(
                            {"name": cand_name, "status": "failed", "error": err_msg}
                        )
                if kept_blocks:
                    merged_code = self._assemble_test_code(
                        best_test_code,
                        extra_imports,
                        kept_blocks,
                    )
                    self.generated_test_file.write_text(merged_code, encoding="utf-8")
            else:
                err_lines = [
                    line.strip()
                    for line in (pytest_result.get("output") or "").splitlines()[-6:]
                    if line.strip()
                ]
                err_msg = " | ".join(err_lines)[:240]
                failing_feedback_parts.append(f"{added_names[0]}: {err_msg}")
                per_test_results = [
                    {"name": added_names[0], "status": "failed", "error": err_msg}
                ]

            if not passing_names:
                self.generated_test_file.write_text(best_test_code, encoding="utf-8")
                failure_summary = "; ".join(failing_feedback_parts) or "pytest failed"
                print(
                    f"[REACT] Candidate tests failed pytest ({len(added_names)} rejected); "
                    "rolled back to best tests and continuing."
                )
                last_feedback = f"Candidate failed pytest: {failure_summary[:260]}"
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
                    tests_executed=False,
                    candidate_diagnostics={
                        "total_candidates": len(added_names),
                        "passed_candidates": 0,
                        "failed_candidates": len(added_names),
                        "duplicate_skipped": duplicate_skipped,
                        "kept_candidates": 0,
                        "per_test_results": per_test_results,
                    },
                )
                continue

            coverage_result = self.coverage_tool.measure_coverage(
                str(self.source_file),
                str(self.generated_test_file),
                cwd=str(self.project_dir),
            )

            try:
                mutation_results = self._run_mutation_testing()
            except (OSError, RuntimeError, ValueError):
                self.generated_test_file.write_text(
                    best_test_code,
                    encoding="utf-8",
                )
                raise

            surviving_after_ids = {
                m.get("id", "unknown")
                for m in mutation_results.get("surviving_mutants", [])
            }
            status_by_id = {
                item.get("id"): item.get("status")
                for item in mutation_results.get("mutant_statuses", [])
            }
            targeted_outcomes = [
                {
                    "id": item.get("mutant_id", "unknown"),
                    "original": item.get("original", ""),
                    "mutated": item.get("mutated", ""),
                    "status": status_by_id.get(item.get("mutant_id")),
                    "killed": (
                        status_by_id[item["mutant_id"]] == "killed"
                        if item.get("mutant_id") in status_by_id
                        else item.get("mutant_id", "unknown") not in surviving_after_ids
                    ),
                }
                for item in improvement_instructions
            ]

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
                kept_count = len(passing_names)
                killed_target_names = [
                    t["id"] for t in targeted_outcomes if t["killed"]
                ]
                last_feedback = (
                    f"Iteration {iteration} succeeded (+{killed_delta} mutants killed, "
                    f"+{cov_delta:.2f}% coverage; kept {kept_count}/{len(added_names)} passing tests). "
                    + (f"Killed targets: {', '.join(killed_target_names)}. " if killed_target_names else "")
                    + ("Rejected failing tests: " + "; ".join(failing_feedback_parts[:2]) if failing_feedback_parts else "")
                ).strip()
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
                    "Targeted mutants still survived — verify exact inputs where original differs from mutated code."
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
                tests_executed=True,
                candidate_diagnostics={
                    "total_candidates": len(added_names),
                    "passed_candidates": len(passing_names),
                    "failed_candidates": len(added_names) - len(passing_names),
                    "duplicate_skipped": duplicate_skipped,
                    "kept_candidates": kept_count,
                    "per_test_results": per_test_results,
                    "targeted_mutants": targeted_outcomes,
                },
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
            total_mutants = int(mutation.get("total", 0))
            killed_mutants = int(mutation.get("killed", 0))
            surviving_mutants_count = int(mutation.get("survived", 0))
            mutation_success = mutation.get("success") is not False
            mutation_analysis_complete = mutation.get("analysis_complete")
            if mutation_analysis_complete is None:
                mutation_analysis_complete = (
                    mutation_success
                    and total_mutants > 0
                    and killed_mutants + surviving_mutants_count == total_mutants
                )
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
                "total_mutants": total_mutants,
                "killed_mutants": killed_mutants,
                "surviving_mutants_count": surviving_mutants_count,
                "surviving_mutants": mutation.get("surviving_mutants", []),
                "mutation_success": mutation_success,
                "mutation_analysis_complete": mutation_analysis_complete,
                "mutation_status_counts": mutation.get("status_counts", {}),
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
                "all_mutants_killed": (
                    final["mutation_success"]
                    and final["mutation_analysis_complete"]
                    and final["total_mutants"] > 0
                    and final["killed_mutants"] == final["total_mutants"]
                ),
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

        try:
            return workflow.run()
        finally:
            self.mutation_tool.close()


if __name__ == "__main__":
    runner = PipelineRunner(max_iterations=3)
    runner.run()
