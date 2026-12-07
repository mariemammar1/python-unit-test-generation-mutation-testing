import io
import json
from pathlib import Path
import sys
import threading
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import api_server


SAMPLE_REPORT = {
    "source_file": "D:/projet_test/src/subject/calculator.py",
    "generated_test_file": "D:/projet_test/tests/subject/test_calculator_ai.py",
    "summary": {
        "coverage_improvement": 0.0,
        "mutation_score_improvement": 25.0,
        "iterations": 1,
        "all_mutants_killed": True,
    },
    "initial": {
        "coverage": 100.0,
        "mutation_score": 75.0,
        "total_mutants": 4,
        "killed_mutants": 3,
        "surviving_mutants_count": 1,
        "surviving_mutants": [],
        "iteration": 0,
    },
    "final": {
        "coverage": 100.0,
        "mutation_score": 100.0,
        "total_mutants": 4,
        "killed_mutants": 4,
        "surviving_mutants_count": 0,
        "surviving_mutants": [],
        "iteration": 1,
    },
}


class _FakeController:
    def __init__(self, max_iterations=3, iterations_to_run=1):
        self.max_iterations = max_iterations
        self.current_iteration = 0
        self._iterations_to_run = iterations_to_run

    def start_iteration(self):
        self.current_iteration += 1
        return self.current_iteration


class _FakeReactAgent:
    def update_state_from_mutation_results(self, state, mutation_results):
        return state


class _FakePipelineRunner:
    def __init__(
        self,
        tmp_path: Path,
        *,
        iterations_to_run: int = 1,
        fail_at_stage: str | None = None,
        pause_event: threading.Event | None = None,
        stage_entered_event: threading.Event | None = None,
    ):
        self.source_file = tmp_path / "calculator.py"
        self.source_file.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
        self.source_code = self.source_file.read_text(encoding="utf-8")
        self.controller = _FakeController(iterations_to_run=iterations_to_run)
        self.react_agent = _FakeReactAgent()
        self.fail_at_stage = fail_at_stage
        self.pause_event = pause_event
        self.stage_entered_event = stage_entered_event

    def code_analysis(self, context):
        return {"status": "success"}

    def initial_test_generation(self, context):
        if self.stage_entered_event:
            self.stage_entered_event.set()
        if self.pause_event:
            self.pause_event.wait(timeout=5)
        if self.fail_at_stage == "initial_test_generation":
            raise RuntimeError("Invalid generated syntax")
        return {"valid": True}

    def test_validation(self, context):
        return {"valid": True}

    def pytest_execution(self, context):
        if self.fail_at_stage == "pytest_execution":
            raise RuntimeError("Generated tests failed in pytest")
        return {"success": True}

    def coverage_measurement(self, context):
        return {"coverage": 100.0}

    def mutation_testing(self, context):
        self.react_agent.update_state_from_mutation_results(
            None,
            {"total": 4, "killed": 3 if self.controller._iterations_to_run else 4},
        )
        for _ in range(self.controller._iterations_to_run):
            self.controller.start_iteration()
        return {"iterations": self.controller.current_iteration}

    def final_report(self, context):
        return SAMPLE_REPORT

    def run(self):
        ctx = {}
        for name in [
            "code_analysis",
            "initial_test_generation",
            "test_validation",
            "pytest_execution",
            "coverage_measurement",
            "mutation_testing",
            "final_report",
        ]:
            ctx[name] = getattr(self, name)(ctx)
        return ctx


def _invoke_handler(method: str, path: str, body: bytes = b"", headers: dict | None = None):
    handler = api_server.PipelineRequestHandler.__new__(api_server.PipelineRequestHandler)
    handler.path = path
    handler.headers = headers or {}
    handler.rfile = io.BytesIO(body)
    response_buffer = io.BytesIO()
    handler.wfile = response_buffer
    captured = {"status": None}

    handler.send_response = lambda code, message=None: captured.__setitem__("status", code)
    handler.send_header = lambda key, value: None
    handler.end_headers = lambda: None

    if method == "GET":
        handler.do_GET()
    elif method == "POST":
        handler.do_POST()

    raw = response_buffer.getvalue().decode("utf-8")
    return captured["status"], json.loads(raw) if raw else None


def _build_multipart_body(filename="calculator.py"):
    boundary = "----ProgressTestBoundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: text/x-python\r\n\r\n"
        "def add(a, b):\n    return a + b\n\r\n"
        f"--{boundary}--\r\n"
    ).encode("utf-8")
    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Content-Length": str(len(body)),
    }
    return body, headers


def test_progress_tracks_full_success_with_iterations(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    fake_runner = _FakePipelineRunner(tmp_path, iterations_to_run=1)
    body, headers = _build_multipart_body()
    headers["X-Run-Id"] = "run-success-1"

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_record_history_safely"),
    ):
        status, payload = _invoke_handler("POST", "/api/pipeline/run", body=body, headers=headers)
        assert status == 200
        assert payload == SAMPLE_REPORT

        p_status, progress = _invoke_handler("GET", "/api/pipeline/progress?run_id=run-success-1")
        assert p_status == 200
        assert progress["status"] == "completed"
        assert [s["status"] for s in progress["stages"]] == ["success"] * 8


def test_progress_marks_test_improvement_skipped_when_zero_iterations(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    fake_runner = _FakePipelineRunner(tmp_path, iterations_to_run=0)
    body, headers = _build_multipart_body()

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_record_history_safely"),
    ):
        status, _ = _invoke_handler(
            "POST",
            "/api/pipeline/run?run_id=run-skip-react",
            body=body,
            headers=headers,
        )
        assert status == 200

        p_status, progress = _invoke_handler("GET", "/api/pipeline/progress?run_id=run-skip-react")
        assert p_status == 200
        stage_map = {s["id"]: s for s in progress["stages"]}
        assert stage_map["mutation_testing"]["status"] == "success"
        assert stage_map["test_improvement"]["status"] == "skipped"
        assert stage_map["final_report"]["status"] == "success"


def test_progress_preserves_completed_and_marks_failed_and_skipped_on_error(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    fake_runner = _FakePipelineRunner(tmp_path, fail_at_stage="pytest_execution")
    body, headers = _build_multipart_body()

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_record_history_safely"),
    ):
        status, payload = _invoke_handler(
            "POST",
            "/api/pipeline/run?run_id=run-fail-pytest",
            body=body,
            headers=headers,
        )
        assert status == 500
        assert "Generated tests failed in pytest" in payload["detail"]

        p_status, progress = _invoke_handler("GET", "/api/pipeline/progress?run_id=run-fail-pytest")
        assert p_status == 200
        assert progress["status"] == "failed"
        statuses = {s["id"]: s["status"] for s in progress["stages"]}
        assert statuses == {
            "code_analysis": "success",
            "initial_test_generation": "success",
            "test_validation": "success",
            "pytest_execution": "failed",
            "coverage_measurement": "skipped",
            "mutation_testing": "skipped",
            "test_improvement": "skipped",
            "final_report": "skipped",
        }
        failed_stage = next(s for s in progress["stages"] if s["id"] == "pytest_execution")
        assert "Generated tests failed in pytest" in failed_stage["error"]


def test_progress_reports_live_running_stage_mid_execution(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    entered = threading.Event()
    release = threading.Event()
    fake_runner = _FakePipelineRunner(
        tmp_path,
        pause_event=release,
        stage_entered_event=entered,
    )
    body, headers = _build_multipart_body()
    result_holder = {}

    def run_request():
        result_holder["res"] = _invoke_handler(
            "POST",
            "/api/pipeline/run?run_id=run-live-1",
            body=body,
            headers=headers,
        )

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_record_history_safely"),
    ):
        worker = threading.Thread(target=run_request)
        worker.start()
        assert entered.wait(timeout=3)

        p_status, live = _invoke_handler("GET", "/api/pipeline/progress?run_id=run-live-1")
        assert p_status == 200
        assert live["status"] == "running"
        statuses = {s["id"]: s["status"] for s in live["stages"]}
        assert statuses["code_analysis"] == "success"
        assert statuses["initial_test_generation"] == "running"
        assert statuses["test_validation"] == "pending"

        release.set()
        worker.join(timeout=5)
        assert result_holder["res"][0] == 200


def test_progress_returns_404_for_unknown_run():
    status, _ = _invoke_handler("GET", "/api/pipeline/progress?run_id=does-not-exist")
    assert status == 404


def test_async_pipeline_run_returns_202_and_reports_pytest_failure_without_dropping_server(tmp_path, monkeypatch):
    import time
    from history_store import AnalysisHistoryStore

    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    store = AnalysisHistoryStore(tmp_path / "async_history.db")
    fake_runner = _FakePipelineRunner(tmp_path, fail_at_stage="pytest_execution")
    body, headers = _build_multipart_body()

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_get_history_store", return_value=store),
    ):
        status, payload = _invoke_handler(
            "POST",
            "/api/pipeline/run?async=1&run_id=async-fail-1",
            body=body,
            headers=headers,
        )
        assert status == 202
        assert payload["run_id"] == "async-fail-1"
        assert payload["status"] == "running"

        snapshot = None
        for _ in range(40):
            p_status, snapshot = _invoke_handler(
                "GET", "/api/pipeline/progress?run_id=async-fail-1"
            )
            if p_status == 200 and snapshot["status"] in ("completed", "failed"):
                break
            time.sleep(0.05)

        assert snapshot is not None
        assert snapshot["status"] == "failed"
        assert "Generated tests failed in pytest" in snapshot["error"]

        health_status, health = _invoke_handler("GET", "/api/health")
        assert health_status == 200
        assert health["status"] == "ok"

        hist_status, hist = _invoke_handler("GET", "/api/history")
        assert hist_status == 200
        assert len(hist["items"]) == 1
        assert hist["items"][0]["status"] == "failed"


def test_async_pipeline_run_delivers_report_via_progress_endpoint(tmp_path, monkeypatch):
    import time
    from history_store import AnalysisHistoryStore

    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    store = AnalysisHistoryStore(tmp_path / "async_ok.db")
    fake_runner = _FakePipelineRunner(tmp_path, iterations_to_run=1)
    body, headers = _build_multipart_body()

    with (
        patch.object(api_server, "PipelineRunner", return_value=fake_runner),
        patch.object(api_server, "_get_history_store", return_value=store),
    ):
        status, payload = _invoke_handler(
            "POST",
            "/api/pipeline/run?async=1&run_id=async-ok-1",
            body=body,
            headers=headers,
        )
        assert status == 202

        snapshot = None
        for _ in range(40):
            p_status, snapshot = _invoke_handler(
                "GET", "/api/pipeline/progress?run_id=async-ok-1"
            )
            if p_status == 200 and snapshot["status"] in ("completed", "failed"):
                break
            time.sleep(0.05)

        assert snapshot is not None
        assert snapshot["status"] == "completed"
        assert snapshot["report"] == SAMPLE_REPORT


def test_send_json_ignores_broken_pipe_without_crashing():
    handler = api_server.PipelineRequestHandler.__new__(api_server.PipelineRequestHandler)
    handler.send_response = lambda code: None
    handler.send_header = lambda k, v: None
    handler.end_headers = lambda: None
    handler.wfile = type("BrokenWFile", (), {"write": lambda self, data: (_ for _ in ()).throw(BrokenPipeError())})()

    # Must not raise
    handler._send_json(200, {"status": "ok"})
