"""Standalone HTTP bridge connecting the React frontend to PipelineRunner.

This module does not alter any backend pipeline logic: it simply exposes HTTP
endpoints that invoke ``orchestrator.pipeline_runner.PipelineRunner`` as-is.
"""

from __future__ import annotations

from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import sys
import threading
import traceback
from typing import Any
from urllib.parse import parse_qs, urlparse
import uuid

from history_store import AnalysisHistoryStore
from orchestrator.pipeline_runner import PipelineRunner

HOST = os.environ.get("API_HOST", "127.0.0.1")
PORT = int(os.environ.get("API_PORT", "8000"))

_VENV_SCRIPTS_DIR = str(Path(sys.executable).resolve().parent)
if _VENV_SCRIPTS_DIR not in os.environ.get("PATH", ""):
    os.environ["PATH"] = f"{_VENV_SCRIPTS_DIR}{os.pathsep}{os.environ.get('PATH', '')}"

_PIPELINE_LOCK = threading.Lock()
_PROGRESS_LOCK = threading.Lock()
_HISTORY_STORE: AnalysisHistoryStore | None = None

PIPELINE_STAGE_DEFINITIONS: list[tuple[str, str]] = [
    ("code_analysis", "Code Analysis"),
    ("initial_test_generation", "Initial Test Generation"),
    ("test_validation", "Test Validation"),
    ("pytest_execution", "Pytest Execution"),
    ("coverage_measurement", "Coverage Measurement"),
    ("mutation_testing", "Mutation Testing"),
    ("test_improvement", "ReAct Test Improvement"),
    ("final_report", "Final Report"),
]

_PROGRESS_RUNS: dict[str, dict[str, Any]] = {}
_LATEST_RUN_ID: str | None = None


def _create_initial_progress(run_id: str, filename: str) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "filename": filename,
        "status": "running",
        "current_stage": "code_analysis",
        "error": None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "stages": [
            {
                "id": stage_id,
                "label": label,
                "status": "running" if idx == 0 else "pending",
                "detail": None,
                "error": None,
            }
            for idx, (stage_id, label) in enumerate(PIPELINE_STAGE_DEFINITIONS)
        ],
    }


def _init_progress_run(run_id: str, filename: str) -> None:
    global _LATEST_RUN_ID
    state = _create_initial_progress(run_id, filename)
    with _PROGRESS_LOCK:
        _PROGRESS_RUNS[run_id] = state
        _LATEST_RUN_ID = run_id
        # Keep memory bounded to the most recent 25 runs
        if len(_PROGRESS_RUNS) > 25:
            oldest_key = next(iter(_PROGRESS_RUNS))
            if oldest_key != run_id:
                _PROGRESS_RUNS.pop(oldest_key, None)


def _update_stage(
    run_id: str,
    stage_id: str,
    status: str,
    *,
    detail: str | None = None,
    error: str | None = None,
) -> None:
    with _PROGRESS_LOCK:
        run_state = _PROGRESS_RUNS.get(run_id)
        if not run_state:
            return
        for stage in run_state["stages"]:
            if stage["id"] == stage_id:
                stage["status"] = status
                if detail is not None or status != "running":
                    stage["detail"] = detail
                stage["error"] = error
                break
        if status == "running":
            run_state["current_stage"] = stage_id
        run_state["updated_at"] = datetime.now(timezone.utc).isoformat()


def _finalize_progress_run(
    run_id: str,
    *,
    failed_stage: str | None = None,
    error: str | None = None,
    report: dict[str, Any] | None = None,
) -> None:
    with _PROGRESS_LOCK:
        run_state = _PROGRESS_RUNS.get(run_id)
        if not run_state:
            return
        if failed_stage is not None:
            run_state["status"] = "failed"
            run_state["current_stage"] = failed_stage
            run_state["error"] = error
            run_state["report"] = None
            seen_failed = False
            for stage in run_state["stages"]:
                if stage["id"] == failed_stage:
                    stage["status"] = "failed"
                    stage["error"] = error
                    seen_failed = True
                elif seen_failed and stage["status"] in ("pending", "running"):
                    stage["status"] = "skipped"
                    stage["detail"] = "Skipped due to previous failure"
        else:
            run_state["status"] = "completed"
            run_state["current_stage"] = None
            run_state["error"] = None
            if report is not None:
                run_state["report"] = report
        run_state["updated_at"] = datetime.now(timezone.utc).isoformat()


def _get_progress_snapshot(run_id: str | None = None) -> dict[str, Any] | None:
    with _PROGRESS_LOCK:
        target_id = run_id or _LATEST_RUN_ID
        if not target_id or target_id not in _PROGRESS_RUNS:
            return None
        return json.loads(json.dumps(_PROGRESS_RUNS[target_id]))


def _get_history_store() -> AnalysisHistoryStore:
    global _HISTORY_STORE
    if _HISTORY_STORE is None:
        _HISTORY_STORE = AnalysisHistoryStore()
    return _HISTORY_STORE


def _record_history_safely(
    *,
    filename: str,
    status: str,
    report: dict[str, Any] | None = None,
    source_code: str | None = None,
    error_message: str | None = None,
) -> None:
    try:
        _get_history_store().save_analysis(
            filename=filename,
            status=status,
            report=report,
            source_code=source_code,
            error_message=error_message,
        )
    except Exception as exc:  # pragma: no cover - defensive DB guard
        print(f"[history_store] Failed to save analysis history: {exc}", file=sys.stderr)


def _parse_uploaded_file(content_type: str, body: bytes) -> tuple[str, bytes]:
    """Extract the uploaded ``file`` part (filename, bytes) from multipart data."""
    if "multipart/form-data" not in content_type.lower():
        raise ValueError("Expected multipart/form-data request body.")

    raw_message = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
        + body
    )
    message = BytesParser(policy=policy.default).parsebytes(raw_message)

    if not message.is_multipart():
        raise ValueError("Invalid multipart/form-data payload.")

    for part in message.iter_parts():
        field_name = part.get_param("name", header="content-disposition")
        if field_name == "file":
            filename = part.get_filename() or ""
            payload = part.get_payload(decode=True)
            if payload is None:
                payload = b""
            return filename, payload

    raise ValueError("Missing 'file' field in multipart upload.")


def _instrument_runner_progress(runner: PipelineRunner, run_id: str) -> None:
    """Attach non-invasive progress callbacks to a PipelineRunner instance."""
    simple_stages = [
        "code_analysis",
        "initial_test_generation",
        "test_validation",
        "pytest_execution",
        "coverage_measurement",
        "final_report",
    ]

    for stage_name in simple_stages:
        original_fn = getattr(runner, stage_name)

        def make_wrapper(name: str, fn: Any) -> Any:
            def wrapper(context: dict[str, Any]) -> Any:
                _update_stage(run_id, name, "running")
                try:
                    result = fn(context)
                except Exception as exc:
                    _finalize_progress_run(run_id, failed_stage=name, error=str(exc))
                    raise
                _update_stage(run_id, name, "success")
                return result

            return wrapper

        setattr(runner, stage_name, make_wrapper(stage_name, original_fn))

    # Instrument mutation_testing + ReAct improvement loop without altering logic
    original_mutation_testing = runner.mutation_testing
    original_start_iteration = runner.controller.start_iteration
    mutation_phase_done = {"value": False}

    original_update_state = runner.react_agent.update_state_from_mutation_results

    def wrapped_update_state(state: Any, mutation_results: dict[str, Any]) -> Any:
        updated = original_update_state(state, mutation_results)
        if not mutation_phase_done["value"]:
            mutation_phase_done["value"] = True
            total = mutation_results.get("total", 0)
            killed = mutation_results.get("killed", 0)
            _update_stage(
                run_id,
                "mutation_testing",
                "success",
                detail=f"{killed}/{total} mutants killed initially",
            )
        return updated

    def wrapped_start_iteration() -> int:
        iteration = original_start_iteration()
        _update_stage(
            run_id,
            "test_improvement",
            "running",
            detail=f"Iteration {iteration} of {runner.controller.max_iterations}",
        )
        return iteration

    def wrapped_mutation_testing(context: dict[str, Any]) -> Any:
        _update_stage(run_id, "mutation_testing", "running", detail="Running initial mutation testing")
        try:
            result = original_mutation_testing(context)
        except Exception as exc:
            failed = "test_improvement" if mutation_phase_done["value"] else "mutation_testing"
            _finalize_progress_run(run_id, failed_stage=failed, error=str(exc))
            raise

        if not mutation_phase_done["value"]:
            _update_stage(run_id, "mutation_testing", "success")

        iterations_run = getattr(runner.controller, "current_iteration", 0)
        if iterations_run > 0:
            _update_stage(
                run_id,
                "test_improvement",
                "success",
                detail=f"Completed {iterations_run} iteration(s)",
            )
        else:
            _update_stage(
                run_id,
                "test_improvement",
                "skipped",
                detail="All mutants killed on initial run",
            )
        return result

    runner.react_agent.update_state_from_mutation_results = wrapped_update_state
    runner.controller.start_iteration = wrapped_start_iteration
    runner.mutation_testing = wrapped_mutation_testing


DEFAULT_RUNS_DIR = Path(__file__).resolve().parent / "data" / "runs"


def _get_runs_dir() -> Path:
    override = os.environ.get("ANALYSIS_RUNS_DIR", "").strip()
    return Path(override) if override else DEFAULT_RUNS_DIR


def _sanitize_module_stem(filename: str) -> str:
    stem = Path(filename).stem
    safe = re.sub(r"[^0-9a-zA-Z_]", "_", stem).strip("_")
    if not safe:
        safe = "uploaded_module"
    if safe[0].isdigit():
        safe = f"mod_{safe}"
    return safe


def _prepare_isolated_workspace(
    filename: str,
    uploaded_source: str,
    run_id: str,
) -> tuple[Path, Path, Path, Path, str]:
    """Create a per-run workspace so uploaded files, tests, and mutmut stay isolated."""
    module_stem = _sanitize_module_stem(filename)
    run_dir = _get_runs_dir() / f"{module_stem}_{run_id[:12]}"

    source_dir = run_dir / "src" / "subject"
    tests_dir = run_dir / "tests"
    reports_dir = run_dir / "reports"
    source_dir.mkdir(parents=True, exist_ok=True)
    tests_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    source_path = source_dir / f"{module_stem}.py"
    source_path.write_text(uploaded_source, encoding="utf-8")

    test_rel_path = f"tests/test_{module_stem}_ai.py"
    test_path = run_dir / test_rel_path
    report_path = reports_dir / "final_report.json"

    pyproject_content = (
        '[tool.pytest.ini_options]\n'
        'pythonpath = ["src"]\n'
        'norecursedirs = ["mutants"]\n\n'
        '[tool.mutmut]\n'
        'source_paths = ["src/subject/"]\n'
        f'pytest_add_cli_args_test_selection = ["{test_rel_path}"]\n'
    )
    (run_dir / "pyproject.toml").write_text(pyproject_content, encoding="utf-8")

    return run_dir, source_path, test_path, report_path, f"subject.{module_stem}"


def _validate_upload_inputs(filename: str, file_bytes: bytes) -> str:
    if not filename.lower().endswith(".py"):
        raise ValueError("Only Python (.py) files are supported.")

    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Uploaded file must be valid UTF-8 text.") from exc


def _run_existing_pipeline(
    filename: str,
    file_bytes: bytes,
    run_id: str | None = None,
    *,
    init_progress: bool = True,
    finalize_progress: bool = True,
) -> dict[str, Any]:
    """Run PipelineRunner in an isolated per-run workspace for the uploaded file."""
    uploaded_source = _validate_upload_inputs(filename, file_bytes)

    active_run_id = run_id or uuid.uuid4().hex
    if init_progress:
        _init_progress_run(active_run_id, filename)

    with _PIPELINE_LOCK:
        run_dir, source_path, test_path, report_path, module_name = (
            _prepare_isolated_workspace(filename, uploaded_source, active_run_id)
        )
        runner = PipelineRunner(
            max_iterations=3,
            project_dir=run_dir,
            source_file=source_path,
            generated_test_file=test_path,
            report_file=report_path,
            module_name=module_name,
        )
        _instrument_runner_progress(runner, active_run_id)

        try:
            context = runner.run()
            report = context.get("final_report")
            if not isinstance(report, dict):
                raise RuntimeError("Pipeline completed without generating a final report.")
            if finalize_progress:
                _finalize_progress_run(active_run_id, report=report)
            return report
        except Exception as exc:
            if finalize_progress:
                snapshot = _get_progress_snapshot(active_run_id)
                if snapshot and snapshot.get("status") == "running":
                    current = snapshot.get("current_stage") or "code_analysis"
                    _finalize_progress_run(active_run_id, failed_stage=current, error=str(exc))
            raise


def _run_pipeline_background(
    filename: str,
    file_bytes: bytes,
    source_text: str | None,
    run_id: str,
) -> None:
    """Execute pipeline asynchronously and persist history without blocking HTTP sockets."""
    try:
        report = _run_existing_pipeline(
            filename,
            file_bytes,
            run_id=run_id,
            init_progress=False,
            finalize_progress=False,
        )
    except Exception as exc:
        traceback.print_exc()
        snapshot = _get_progress_snapshot(run_id)
        failed_stage = (snapshot or {}).get("current_stage") or "code_analysis"
        _record_history_safely(
            filename=filename,
            status="failed",
            source_code=source_text,
            error_message=str(exc),
        )
        _finalize_progress_run(
            run_id,
            failed_stage=failed_stage,
            error=f"Pipeline execution failed: {exc}",
        )
        return

    _record_history_safely(
        filename=filename,
        status="completed",
        report=report,
        source_code=source_text,
    )
    _finalize_progress_run(run_id, report=report)


class PipelineRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler bridging frontend requests to PipelineRunner."""

    server_version = "AITestGeneratorBridge/1.0"

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Run-Id, X-Async-Run")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        try:
            self.send_response(status)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            print("[api_server] Client closed connection before response completed.", file=sys.stderr)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        clean_path = parsed.path.rstrip("/") or "/"

        if clean_path == "/api/health":
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "busy": _PIPELINE_LOCK.locked(),
                },
            )
            return

        if clean_path == "/api/pipeline/progress":
            query = parse_qs(parsed.query)
            run_id = query.get("run_id", [None])[0]
            snapshot = _get_progress_snapshot(run_id)
            if snapshot is None:
                self._send_json(
                    HTTPStatus.NOT_FOUND,
                    {"detail": "No active or recent pipeline run found."},
                )
                return
            self._send_json(HTTPStatus.OK, snapshot)
            return

        if clean_path == "/api/history":
            query = parse_qs(parsed.query)
            raw_limit = query.get("limit", ["50"])[0]
            try:
                limit = int(raw_limit)
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": "Invalid limit parameter."})
                return

            try:
                items = _get_history_store().list_analyses(limit=limit)
            except Exception as exc:  # pragma: no cover - defensive DB guard
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    {"detail": f"Failed to load analysis history: {exc}"},
                )
                return

            self._send_json(HTTPStatus.OK, {"items": items})
            return

        if clean_path.startswith("/api/history/"):
            raw_id = clean_path.removeprefix("/api/history/")
            try:
                analysis_id = int(raw_id)
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": "Invalid analysis ID."})
                return

            try:
                item = _get_history_store().get_analysis(analysis_id)
            except Exception as exc:  # pragma: no cover - defensive DB guard
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    {"detail": f"Failed to retrieve analysis record: {exc}"},
                )
                return

            if item is None:
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Analysis record not found."})
                return

            self._send_json(HTTPStatus.OK, {"item": item})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Endpoint not found."})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path.rstrip("/") != "/api/pipeline/run":
            self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Endpoint not found."})
            return

        content_length = int(self.headers.get("Content-Length", "0") or 0)
        if content_length <= 0:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": "Empty request body."})
            return

        body = self.rfile.read(content_length)
        content_type = self.headers.get("Content-Type", "")
        query = parse_qs(parsed.query)
        run_id = self.headers.get("X-Run-Id") or query.get("run_id", [None])[0]
        is_async = (
            query.get("async", ["0"])[0].lower() in ("1", "true", "yes")
            or (self.headers.get("X-Async-Run", "").lower() in ("1", "true", "yes"))
        )

        try:
            filename, file_bytes = _parse_uploaded_file(content_type, body)
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
            return

        source_text: str | None = None
        try:
            source_text = _validate_upload_inputs(filename, file_bytes)
        except ValueError as exc:
            if is_async:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
                return
            source_text = None

        if is_async:
            active_run_id = run_id or uuid.uuid4().hex
            _init_progress_run(active_run_id, filename)
            worker = threading.Thread(
                target=_run_pipeline_background,
                args=(filename, file_bytes, source_text, active_run_id),
                daemon=True,
            )
            worker.start()
            self._send_json(
                HTTPStatus.ACCEPTED,
                {
                    "run_id": active_run_id,
                    "status": "running",
                },
            )
            return

        try:
            report = (
                _run_existing_pipeline(filename, file_bytes, run_id=run_id)
                if run_id
                else _run_existing_pipeline(filename, file_bytes)
            )
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
            return
        except Exception as exc:  # pragma: no cover - runtime bridge error path
            traceback.print_exc()
            _record_history_safely(
                filename=filename,
                status="failed",
                source_code=source_text,
                error_message=str(exc),
            )
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"detail": f"Pipeline execution failed: {exc}"},
            )
            return

        _record_history_safely(
            filename=filename,
            status="completed",
            report=report,
            source_code=source_text,
        )
        self._send_json(HTTPStatus.OK, report)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), PipelineRequestHandler)
    server.daemon_threads = True
    print(f"AI Test Generator HTTP bridge listening on http://{HOST}:{PORT}")
    print("Connected to orchestrator.pipeline_runner.PipelineRunner (unmodified).")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down HTTP bridge...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
