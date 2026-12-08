import io
import json
import sys
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import api_server


def _project_zip(files=None):
    files = files or {
        "demo/alpha.py": "def alpha(): return 1\n",
        "demo/beta.py": "def beta(): return 2\n",
        "demo/gamma.py": "def gamma(): return 3\n",
    }
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def _multipart_body(filename, payload):
    boundary = "----ProjectApiTestBoundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: application/zip\r\n\r\n"
    ).encode() + payload + f"\r\n--{boundary}--\r\n".encode()
    return body, {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Content-Length": str(len(body)),
    }


def _invoke_handler(method, path, body=b"", headers=None):
    handler = api_server.PipelineRequestHandler.__new__(
        api_server.PipelineRequestHandler
    )
    handler.path = path
    handler.headers = headers or {}
    handler.rfile = io.BytesIO(body)
    response = io.BytesIO()
    handler.wfile = response
    result = {"status": None}
    handler.send_response = lambda status, message=None: result.__setitem__(
        "status", status
    )
    handler.send_header = lambda key, value: None
    handler.end_headers = lambda: None
    if method == "POST":
        handler.do_POST()
    else:
        handler.do_GET()
    raw = response.getvalue().decode("utf-8")
    return result["status"], json.loads(raw) if raw else None


class _FakeTestTool:
    def run_tests(self, *_args, **_kwargs):
        return {"success": True, "passed": 2, "failed": 0, "errors": 0}


class _FakeCoverageTool:
    COVERAGE: ClassVar[dict[str, tuple[int, int]]] = {
        "alpha.py": (1, 2),
        "beta.py": (2, 4),
        "gamma.py": (6, 6),
    }

    def measure_coverage(self, source_file, *_args, **_kwargs):
        covered, total = self.COVERAGE[Path(source_file).name]
        return {
            "success": True,
            "coverage": covered * 100.0 / total,
            "covered_statements": covered,
            "total_statements": total,
        }


class _FakePipelineRunner:
    def __init__(self, **kwargs):
        self.source_file = Path(kwargs["source_file"])
        self.pytest_tool = _FakeTestTool()
        self.coverage_tool = _FakeCoverageTool()

    def run(self):
        return {
            "final_report": {
                "source_file": str(self.source_file),
                "generated_test_file": "generated_test.py",
                "summary": {
                    "initial_tests_count": 1,
                    "final_tests_count": 2,
                    "new_tests_generated": 1,
                },
                "initial": {"coverage": 0.0, "mutation_score": 0.0},
                "final": {
                    "coverage": 0.0,
                    "mutation_score": 50.0,
                    "total_mutants": 2,
                    "killed_mutants": 1,
                    "surviving_mutants_count": 1,
                    "mutation_success": True,
                    "mutation_analysis_complete": True,
                    "mutation_status_counts": {"killed": 1, "survived": 1},
                    "test_count": 2,
                },
            }
        }


def test_project_zip_route_runs_modules_and_returns_weighted_global_results(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    body, headers = _multipart_body("demo.zip", _project_zip())
    headers["X-Run-Id"] = "project-route-weighted"
    saved = []

    with (
        patch.object(api_server, "PipelineRunner", _FakePipelineRunner),
        patch.object(api_server, "_instrument_runner_progress"),
        patch.object(
            api_server,
            "_record_history_safely",
            side_effect=lambda **kwargs: saved.append(kwargs),
        ),
    ):
        status, report = _invoke_handler(
            "POST",
            "/api/project/run",
            body=body,
            headers=headers,
        )

    assert status == 200
    assert report["run_type"] == "project_zip"
    assert report["summary"]["total_modules"] == 3
    assert report["summary"]["successful_modules"] == 3
    assert report["summary"]["failed_modules"] == 0
    assert report["summary"]["total_tests_generated"] == 6
    assert report["summary"]["tests_passed"] == 6
    assert [
        module["tests_generated"] for module in report["modules"]
    ] == [2, 2, 2]
    assert report["summary"]["coverage"] == 75.0
    assert report["summary"]["mutation_score"] == 50.0
    assert len({module["report_file"] for module in report["modules"]}) == 3
    assert all(Path(module["report_file"]).is_file() for module in report["modules"])
    assert Path(report["report_file"]).is_file()
    assert saved[0]["run_type"] == "project_zip"
    assert saved[0]["project_name"] == "demo"
    _, progress = _invoke_handler(
        "GET",
        "/api/pipeline/progress?run_id=project-route-weighted",
    )
    assert progress["status"] == "completed"
    assert progress["report"] == report


def test_project_zip_route_rejects_bad_extension_and_corrupt_archive():
    body, headers = _multipart_body("demo.py", _project_zip())
    status, payload = _invoke_handler(
        "POST", "/api/project/run", body=body, headers=headers
    )
    assert status == 400
    assert ".zip" in payload["detail"]

    body, headers = _multipart_body("broken.zip", b"not a zip file")
    status, payload = _invoke_handler(
        "POST", "/api/project/run", body=body, headers=headers
    )
    assert status == 400
    assert "valid ZIP" in payload["detail"]


def test_project_zip_async_route_starts_isolated_worker():
    body, headers = _multipart_body("demo.zip", _project_zip())
    headers["X-Run-Id"] = "project-route-async"
    started = []

    class ThreadStub:
        def __init__(self, *, target, args, daemon):
            self.target = target
            self.args = args
            self.daemon = daemon

        def start(self):
            started.append((self.target, self.args, self.daemon))

    with patch.object(api_server.threading, "Thread", ThreadStub):
        status, payload = _invoke_handler(
            "POST",
            "/api/project/run?async=1",
            body=body,
            headers=headers,
        )

    assert status == 202
    assert payload == {"run_id": "project-route-async", "status": "running"}
    assert started[0][0] is api_server._run_project_pipeline_background
    assert started[0][1][0] == "demo.zip"
    assert started[0][2] is True
    progress = api_server._get_progress_snapshot("project-route-async")
    assert progress["run_type"] == "project_zip"
    assert progress["current_stage"] == "uploading"


def test_project_zip_route_rejects_request_over_limit_before_reading():
    headers = {
        "Content-Type": "multipart/form-data; boundary=test",
        "Content-Length": str(
            api_server.MAX_ZIP_UPLOAD_BYTES
            + api_server._MULTIPART_OVERHEAD_BYTES
            + 1
        ),
    }
    status, payload = _invoke_handler(
        "POST", "/api/project/run", headers=headers
    )
    assert status == 413
    assert "50 MiB" in payload["detail"]


def test_project_zip_route_rejects_projects_without_python_modules(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    body, headers = _multipart_body(
        "empty.zip",
        _project_zip({"demo/README.md": "No Python source files"}),
    )
    headers["X-Run-Id"] = "project-route-empty"
    with patch.object(api_server, "_record_history_safely"):
        status, payload = _invoke_handler(
            "POST",
            "/api/project/run",
            body=body,
            headers=headers,
        )
    assert status == 422
    assert "no valid Python modules" in payload["detail"]
    _, progress = _invoke_handler(
        "GET",
        "/api/pipeline/progress?run_id=project-route-empty",
    )
    assert progress["status"] == "failed"
    assert progress["report"] is None


def test_module_failure_is_reported_without_stopping_later_modules(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("ANALYSIS_RUNS_DIR", str(tmp_path / "runs"))
    body, headers = _multipart_body("demo.zip", _project_zip())
    headers["X-Run-Id"] = "project-route-partial"
    saved = []

    def fail_beta_runner(**kwargs):
        if Path(kwargs["source_file"]).name == "beta.py":
            raise RuntimeError("beta runner could not be created")
        return _FakePipelineRunner(**kwargs)

    with (
        patch.object(api_server, "PipelineRunner", side_effect=fail_beta_runner),
        patch.object(api_server, "_instrument_runner_progress"),
        patch.object(
            api_server,
            "_record_history_safely",
            side_effect=lambda **kwargs: saved.append(kwargs),
        ),
    ):
        status, report = _invoke_handler(
            "POST",
            "/api/project/run",
            body=body,
            headers=headers,
        )

    assert status == 200
    assert report["status"] == "partial_failed"
    assert report["summary"]["total_modules"] == 3
    assert report["summary"]["successful_modules"] == 2
    assert report["summary"]["failed_modules"] == 1
    assert report["summary"]["coverage_complete"] is False
    assert report["summary"]["coverage"] is None
    assert report["summary"]["mutation_complete"] is False
    assert report["summary"]["mutation_score"] is None
    assert [module["status"] for module in report["modules"]] == [
        "success",
        "failed",
        "success",
    ]
    assert "beta runner could not be created" in report["modules"][1]["error"]
    assert Path(report["modules"][1]["report_file"]).is_file()
    assert saved[0]["status"] == "partial_failed"
    _, progress = _invoke_handler(
        "GET",
        "/api/pipeline/progress?run_id=project-route-partial",
    )
    assert progress["status"] == "completed_with_errors"
    assert progress["report"] == report
    assert all(
        stage["status"] not in {"pending", "running"}
        for stage in progress["stages"]
    )
