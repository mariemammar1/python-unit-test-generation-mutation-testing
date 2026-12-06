import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import api_server
from history_store import AnalysisHistoryStore, MAX_STORED_SOURCE_BYTES


SAMPLE_REPORT_1 = {
    "source_file": "D:/projet_test/src/subject/calculator.py",
    "generated_test_file": "D:/projet_test/tests/subject/test_calculator_ai.py",
    "summary": {
        "coverage_improvement": 10.0,
        "mutation_score_improvement": 25.0,
        "iterations": 1,
        "all_mutants_killed": True,
    },
    "initial": {
        "coverage": 90.0,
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


def test_history_persists_across_store_restarts(tmp_path):
    db_file = tmp_path / "history.db"

    store_before_restart = AnalysisHistoryStore(db_file)
    record_id = store_before_restart.save_analysis(
        filename="calculator.py",
        status="completed",
        report=SAMPLE_REPORT_1,
        source_code="def add(a, b):\n    return a + b\n",
    )

    store_after_restart = AnalysisHistoryStore(db_file)
    items = store_after_restart.list_analyses()

    assert len(items) == 1
    assert items[0]["id"] == record_id
    assert items[0]["filename"] == "calculator.py"
    assert items[0]["status"] == "completed"
    assert items[0]["coverage"] == 100.0
    assert items[0]["mutation_score"] == 100.0
    assert items[0]["total_mutants"] == 4
    assert items[0]["killed_mutants"] == 4
    assert items[0]["surviving_mutants_count"] == 0
    assert items[0]["all_mutants_killed"] is True

    details = store_after_restart.get_analysis(record_id)
    assert details is not None
    assert details["report"] == SAMPLE_REPORT_1
    assert "def add" in details["source_code"]


def test_multiple_analyses_do_not_overwrite_each_other(tmp_path):
    db_file = tmp_path / "history.db"
    store = AnalysisHistoryStore(db_file)

    id_1 = store.save_analysis(
        filename="first.py",
        status="completed",
        report=SAMPLE_REPORT_1,
    )
    second_report = {
        **SAMPLE_REPORT_1,
        "summary": {
            **SAMPLE_REPORT_1["summary"],
            "all_mutants_killed": False,
        },
        "final": {
            **SAMPLE_REPORT_1["final"],
            "coverage": 85.0,
            "mutation_score": 50.0,
            "killed_mutants": 2,
            "surviving_mutants_count": 2,
        },
    }
    id_2 = store.save_analysis(
        filename="second.py",
        status="completed",
        report=second_report,
    )
    id_3 = store.save_analysis(
        filename="broken.py",
        status="failed",
        error_message="Ollama connection refused",
    )

    items = store.list_analyses()
    assert [item["id"] for item in items] == [id_3, id_2, id_1]
    assert [item["filename"] for item in items] == ["broken.py", "second.py", "first.py"]
    assert items[0]["status"] == "failed"
    assert items[1]["coverage"] == 85.0
    assert items[2]["coverage"] == 100.0


def test_large_source_code_is_not_duplicated_in_db(tmp_path):
    db_file = tmp_path / "history.db"
    store = AnalysisHistoryStore(db_file)

    large_code = "x = 1\n" * (MAX_STORED_SOURCE_BYTES // 5)
    record_id = store.save_analysis(
        filename="large.py",
        status="completed",
        report=SAMPLE_REPORT_1,
        source_code=large_code,
    )

    details = store.get_analysis(record_id)
    assert details is not None
    assert details["source_code"] is None
    assert details["report"] == SAMPLE_REPORT_1


def _invoke_handler(method: str, path: str, body: bytes = b"", headers: dict | None = None):
    handler = api_server.PipelineRequestHandler.__new__(api_server.PipelineRequestHandler)
    handler.path = path
    handler.headers = headers or {}
    handler.rfile = io.BytesIO(body)
    response_buffer = io.BytesIO()
    handler.wfile = response_buffer
    captured = {"status": None, "headers": {}}

    def send_response(code, message=None):
        captured["status"] = code

    def send_header(key, value):
        captured["headers"][key] = value

    def end_headers():
        pass

    handler.send_response = send_response
    handler.send_header = send_header
    handler.end_headers = end_headers

    if method == "GET":
        handler.do_GET()
    elif method == "POST":
        handler.do_POST()

    raw = response_buffer.getvalue().decode("utf-8")
    return captured["status"], json.loads(raw) if raw else None


def test_api_server_saves_and_serves_history_without_changing_report_contract(tmp_path):
    store = AnalysisHistoryStore(tmp_path / "api_history.db")

    boundary = "----TestBoundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="calculator.py"\r\n'
        "Content-Type: text/x-python\r\n\r\n"
        "def add(a, b):\n    return a + b\n\r\n"
        f"--{boundary}--\r\n"
    ).encode("utf-8")

    with (
        patch.object(api_server, "_get_history_store", return_value=store),
        patch.object(api_server, "_run_existing_pipeline", return_value=SAMPLE_REPORT_1),
    ):
        status, payload = _invoke_handler(
            "POST",
            "/api/pipeline/run",
            body=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "Content-Length": str(len(body)),
            },
        )
        assert status == 200
        assert payload == SAMPLE_REPORT_1

        list_status, list_payload = _invoke_handler("GET", "/api/history")
        assert list_status == 200
        assert len(list_payload["items"]) == 1
        saved_id = list_payload["items"][0]["id"]
        assert list_payload["items"][0]["filename"] == "calculator.py"

        detail_status, detail_payload = _invoke_handler("GET", f"/api/history/{saved_id}")
        assert detail_status == 200
        assert detail_payload["item"]["report"] == SAMPLE_REPORT_1

        missing_status, _ = _invoke_handler("GET", "/api/history/99999")
        assert missing_status == 404


def test_api_server_returns_report_even_if_history_save_fails(tmp_path):
    class BrokenStore:
        def save_analysis(self, **kwargs):
            raise RuntimeError("disk full")

    boundary = "----TestBoundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="calculator.py"\r\n'
        "Content-Type: text/x-python\r\n\r\n"
        "def add(a, b):\n    return a + b\n\r\n"
        f"--{boundary}--\r\n"
    ).encode("utf-8")

    with (
        patch.object(api_server, "_get_history_store", return_value=BrokenStore()),
        patch.object(api_server, "_run_existing_pipeline", return_value=SAMPLE_REPORT_1),
    ):
        status, payload = _invoke_handler(
            "POST",
            "/api/pipeline/run",
            body=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "Content-Length": str(len(body)),
            },
        )
        assert status == 200
        assert payload == SAMPLE_REPORT_1
