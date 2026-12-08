import json
from pathlib import Path

from orchestrator.pipeline_runner import PipelineRunner


SAMPLE_SOURCE = """def clamp_discount(price: float, percent: int) -> float:
    if price < 0:
        raise ValueError("price negative")
    if percent < 0 or percent > 100:
        raise ValueError("invalid percent")
    return round(price * (1 - percent / 100), 2)
"""


def _setup_workspace(tmp_path: Path):
    src_dir = tmp_path / "src" / "subject"
    tests_dir = tmp_path / "tests" / "subject"
    reports_dir = tmp_path / "reports"
    src_dir.mkdir(parents=True)
    tests_dir.mkdir(parents=True)
    reports_dir.mkdir(parents=True)

    (tmp_path / "src" / "__init__.py").write_text("", encoding="utf-8")
    (src_dir / "__init__.py").write_text("", encoding="utf-8")

    source_file = src_dir / "discount.py"
    test_file = tests_dir / "test_discount_ai.py"
    report_file = reports_dir / "final_report.json"

    source_file.write_text(SAMPLE_SOURCE, encoding="utf-8")
    test_file.write_text(
        "import pytest\n"
        "from subject.discount import clamp_discount\n\n"
        "def test_basic_discount():\n"
        "    assert clamp_discount(100.0, 10) == 90.0\n",
        encoding="utf-8",
    )
    return source_file, test_file, report_file


def _make_mutants(ids: list[str], total: int = 10) -> dict:
    surviving = [
        {
            "id": mid,
            "original": "if price < 0:",
            "mutated": "if price <= 0:",
            "diff": f"# {mid}: survived\n@@ -2,1 +2,1 @@\n-if price < 0:\n+if price <= 0:",
        }
        for mid in ids
    ]
    survived = len(surviving)
    killed = total - survived
    return {
        "total": total,
        "killed": killed,
        "survived": survived,
        "surviving_mutants": surviving,
        "mutation_score": round((killed / total) * 100, 2) if total else 0.0,
    }


def _build_runner(tmp_path: Path, max_iterations: int = 3) -> PipelineRunner:
    source_file, test_file, report_file = _setup_workspace(tmp_path)
    runner = PipelineRunner(
        max_iterations=max_iterations,
        project_dir=tmp_path,
        source_file=source_file,
        generated_test_file=test_file,
        report_file=report_file,
        module_name="subject.discount",
    )
    return runner


def test_react_runs_up_to_3_iterations_and_recalculates_metrics(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=3)

    prompts_seen = []
    candidates = [
        "def test_price_zero_boundary():\n    assert clamp_discount(0.0, 10) == 0.0\n",
        "def test_percent_zero_boundary():\n    assert clamp_discount(10.0, 0) == 10.0\n",
        "def test_percent_hundred_boundary():\n    assert clamp_discount(10.0, 100) == 0.0\n",
    ]
    mutation_sequence = [
        _make_mutants(["m1", "m2", "m3", "m4"], total=10),  # initial: 6/10 (60%)
        _make_mutants(["m2", "m3", "m4"], total=10),         # iter 1: 7/10 (70%)
        _make_mutants(["m3", "m4"], total=10),               # iter 2: 8/10 (80%)
        _make_mutants(["m4"], total=10),                     # iter 3: 9/10 (90%)
    ]
    coverage_sequence = [80.0, 88.0, 94.0, 100.0]

    def fake_generate_improved(source_code, instructions, **kwargs):
        prompts_seen.append((instructions, kwargs))
        return candidates.pop(0)

    cov_idx = {"i": 0}
    mut_idx = {"i": 0}

    runner.test_generator.generate_improved_tests = fake_generate_improved
    runner.pytest_tool.run_tests = lambda *a, **kw: {"success": True, "output": "passed"}
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {
        "coverage": coverage_sequence[cov_idx.__setitem__("i", cov_idx["i"] + 1) or cov_idx["i"] - 1]
    }
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: (
        mutation_sequence[mut_idx.__setitem__("i", mut_idx["i"] + 1) or mut_idx["i"] - 1]
    )

    context = {"coverage_measurement": runner.coverage_tool.measure_coverage()}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 3
    assert result["stop_reason"] == "max_iterations_reached"
    assert len(prompts_seen) == 3

    # Each cycle re-computed metrics and report reflects initial vs final
    assert report["initial"]["coverage"] == 80.0
    assert report["final"]["coverage"] == 100.0
    assert report["summary"]["coverage_improvement"] == 20.0
    assert report["initial"]["killed_mutants"] == 6
    assert report["final"]["killed_mutants"] == 9
    assert report["summary"]["mutants_killed_improvement"] == 3
    assert report["summary"]["initial_tests_count"] == 1
    assert report["summary"]["final_tests_count"] == 4
    assert report["summary"]["new_tests_generated"] == 3
    assert report["summary"]["new_tests_kept"] == 3
    assert report["summary"]["react_stop_reason"] == "max_iterations_reached"
    assert len(report["summary"]["iteration_history"]) == 3


def test_react_continues_after_invalid_and_failing_candidates(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=3)

    # Iter 1: invalid syntax -> rolled back, strategy rotates
    # Iter 2: failing pytest -> rolled back, strategy rotates
    # Iter 3: valid test killing remaining mutants -> kept!
    candidates = [
        "def test_broken_syntax(:\n    pass\n",
        "def test_failing_assertion():\n    assert clamp_discount(100.0, 10) == 999.0\n",
        "def test_negative_price():\n    with pytest.raises(ValueError):\n        clamp_discount(-1.0, 10)\n",
    ]
    call_idx = {"i": 0}

    def fake_generate_improved(*args, **kwargs):
        idx = call_idx["i"]
        call_idx["i"] += 1
        return candidates[idx]

    def fake_pytest(test_path, cwd=None):
        text = Path(test_path).read_text(encoding="utf-8")
        if "test_failing_assertion" in text:
            return {"success": False, "output": "FAILED test_failing_assertion"}
        return {"success": True, "output": "passed"}

    mut_calls = {"i": 0}
    mutation_sequence = [
        _make_mutants(["m1", "m2"], total=5),  # initial: 3/5
        _make_mutants(["m1"], total=5),        # iter 3: 4/5
    ]

    runner.test_generator.generate_improved_tests = fake_generate_improved
    runner.pytest_tool.run_tests = fake_pytest
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {"coverage": 95.0}
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: (
        mutation_sequence[mut_calls.__setitem__("i", mut_calls["i"] + 1) or mut_calls["i"] - 1]
    )

    context = {"coverage_measurement": {"coverage": 80.0}}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 3
    final_code = runner.generated_test_file.read_text(encoding="utf-8")
    assert "test_broken_syntax" not in final_code
    assert "test_failing_assertion" not in final_code
    assert "test_negative_price" in final_code
    assert report["summary"]["mutants_killed_improvement"] == 1
    assert report["summary"]["new_tests_kept"] == 1
    assert [h["strategy_mode"] for h in report["summary"]["iteration_history"]] == [
        "targeted_mutants",
        "boundary_and_edge_cases",
        "state_and_exception_paths",
    ]


def test_react_keeps_best_result_when_later_iteration_does_not_improve(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=3)

    candidates = [
        "def test_good_iter1():\n    assert clamp_discount(100.0, 0) == 100.0\n",
        "def test_redundant_iter2():\n    assert clamp_discount(100.0, 20) == 80.0\n",
        "def test_regressing_iter3():\n    assert clamp_discount(50.0, 50) == 25.0\n",
    ]
    call_idx = {"i": 0}
    mut_calls = {"i": 0}
    mutation_sequence = [
        _make_mutants(["m1", "m2", "m3"], total=10),  # initial: 7/10
        _make_mutants(["m2"], total=10),              # iter 1: 9/10 (BEST)
        _make_mutants(["m2"], total=10),              # iter 2: 9/10 (0 gain -> roll back)
        _make_mutants(["m2", "m3"], total=10),        # iter 3: 8/10 (regression -> roll back)
    ]

    runner.test_generator.generate_improved_tests = lambda *a, **kw: (
        candidates[call_idx.__setitem__("i", call_idx["i"] + 1) or call_idx["i"] - 1]
    )
    runner.pytest_tool.run_tests = lambda *a, **kw: {"success": True, "output": "passed"}
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {"coverage": 92.0}
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: (
        mutation_sequence[mut_calls.__setitem__("i", mut_calls["i"] + 1) or mut_calls["i"] - 1]
    )

    context = {"coverage_measurement": {"coverage": 85.0}}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 3
    final_code = runner.generated_test_file.read_text(encoding="utf-8")
    assert "test_good_iter1" in final_code
    assert "test_redundant_iter2" not in final_code
    assert "test_regressing_iter3" not in final_code
    assert report["final"]["killed_mutants"] == 9
    assert report["final"]["mutation_score"] == 90.0
    assert report["summary"]["new_tests_kept"] == 1
    assert report["summary"]["new_tests_generated"] == 3


def test_react_stops_immediately_when_all_mutants_killed(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=3)

    candidates = [
        "def test_kill_remaining():\n    assert clamp_discount(0.0, 0) == 0.0\n",
    ]
    mut_calls = {"i": 0}
    mutation_sequence = [
        _make_mutants(["m1"], total=5),  # initial: 4/5
        _make_mutants([], total=5),      # iter 1: 5/5 (0 surviving!)
    ]

    runner.test_generator.generate_improved_tests = lambda *a, **kw: candidates[0]
    runner.pytest_tool.run_tests = lambda *a, **kw: {"success": True, "output": "passed"}
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {"coverage": 100.0}
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: (
        mutation_sequence[mut_calls.__setitem__("i", mut_calls["i"] + 1) or mut_calls["i"] - 1]
    )

    context = {"coverage_measurement": {"coverage": 90.0}}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 1
    assert result["stop_reason"] == "no_surviving_mutants"
    assert report["summary"]["all_mutants_killed"] is True
    assert report["summary"]["react_stop_reason"] == "no_surviving_mutants"


def test_report_does_not_claim_all_mutants_killed_when_mutmut_failed(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=0)
    failed_results = {
        "coverage": 100.0,
        "mutation_score": 100.0,
        "mutation_results": {
            "success": False,
            "analysis_complete": False,
            "total": 3,
            "killed": 3,
            "survived": 0,
            "surviving_mutants": [],
            "status_counts": {"killed": 3},
        },
        "test_count": 1,
    }
    runner.initial_results = failed_results
    runner.final_results = failed_results

    report = runner._build_and_save_report({}, print_summary=False)

    assert report["summary"]["all_mutants_killed"] is False
    assert report["final"]["mutation_success"] is False
    assert report["final"]["mutation_analysis_complete"] is False


def test_react_handles_zero_improvement_gracefully_with_explicit_reason(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=3)

    idx = {"i": 0}

    def fake_generate(*a, **kw):
        idx["i"] += 1
        percent = idx["i"] * 20
        expected = round(100.0 * (1 - percent / 100), 2)
        return f"def test_attempt_{idx['i']}():\n    assert clamp_discount(100.0, {percent}) == {expected}\n"

    # Every run leaves the exact same 2 surviving mutants
    runner.test_generator.generate_improved_tests = fake_generate
    runner.pytest_tool.run_tests = lambda *a, **kw: {"success": True, "output": "passed"}
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {"coverage": 85.0}
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: _make_mutants(
        ["m1", "m2"], total=5
    )

    context = {"coverage_measurement": {"coverage": 85.0}}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 3
    assert report["summary"]["react_stop_reason"] == "no_improvement_possible"
    assert report["summary"]["final_tests_count"] == report["summary"]["initial_tests_count"]
    assert report["summary"]["new_tests_kept"] == 0
    assert Path(runner.report_file).exists()
    saved = json.loads(Path(runner.report_file).read_text(encoding="utf-8"))
    assert saved["summary"]["react_stop_reason"] == "no_improvement_possible"


def test_initial_generation_repairs_syntax_error_and_saves_debug_files(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=1)

    broken_raw = (
        "Here are your tests:\n"
        "```python\n"
        "from subject.discount import clamp_discount\n\n"
        "def test_valid():\n"
        "    assert clamp_discount(100.0, 10 == 90.0\n"
    )
    repaired_raw = (
        "import pytest\n"
        "from subject.discount import clamp_discount\n\n"
        "def test_valid():\n"
        "    assert clamp_discount(100.0, 10) == 90.0\n"
    )

    runner.test_generator.generate_initial_tests = lambda *a, **kw: broken_raw
    repair_calls = []

    def fake_repair(broken, source, err, **kw):
        repair_calls.append((broken, err))
        return repaired_raw

    runner.test_generator.repair_syntax_errors = fake_repair

    res = runner.initial_test_generation({})
    assert res["valid"] is True
    assert len(repair_calls) == 1
    assert "line 5" in repair_calls[0][1] or "was never closed" in repair_calls[0][1]
    assert (tmp_path / "reports" / "debug" / "initial_raw_llm.txt").exists()
    assert (tmp_path / "reports" / "debug" / "initial_cleaned_candidate.py").exists()


def test_react_isolates_passing_tests_from_failing_siblings_and_records_diagnostics(tmp_path):
    runner = _build_runner(tmp_path, max_iterations=1)

    batch_candidate = (
        "def test_bad_sibling():\n"
        "    assert clamp_discount(100.0, 10) == 999.0\n\n"
        "def test_good_zero_price():\n"
        "    assert clamp_discount(0.0, 10) == 0.0\n"
    )

    def fake_pytest(test_path, cwd=None):
        text = Path(test_path).read_text(encoding="utf-8")
        if "test_bad_sibling" in text:
            return {"success": False, "output": "AssertionError: assert 90.0 == 999.0"}
        return {"success": True, "output": "2 passed"}

    mut_calls = {"i": 0}
    mutation_sequence = [
        _make_mutants(["m1", "m2"], total=5),  # initial: 3/5
        _make_mutants(["m2"], total=5),        # isolated good test killed m1 -> 4/5
    ]

    runner.test_generator.generate_improved_tests = lambda *a, **kw: batch_candidate
    runner.pytest_tool.run_tests = fake_pytest
    runner.coverage_tool.measure_coverage = lambda *a, **kw: {"coverage": 95.0}
    runner.mutation_tool.run_mutation_testing = lambda *a, **kw: (
        mutation_sequence[mut_calls.__setitem__("i", mut_calls["i"] + 1) or mut_calls["i"] - 1]
    )

    context = {"coverage_measurement": {"coverage": 85.0}}
    result = runner.mutation_testing(context)
    report = runner.final_report(context)

    assert result["iterations"] == 1
    final_code = runner.generated_test_file.read_text(encoding="utf-8")
    assert "test_good_zero_price" in final_code
    assert "test_bad_sibling" not in final_code
    assert report["final"]["killed_mutants"] == 4
    diag = report["summary"]["iteration_history"][0]["candidate_diagnostics"]
    assert diag["total_candidates"] == 2
    assert diag["passed_candidates"] == 1
    assert diag["failed_candidates"] == 1
    assert diag["kept_candidates"] == 1
    assert [t["status"] for t in diag["per_test_results"]] == ["failed", "passed"]

