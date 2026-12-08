"""SQLite persistence layer for storing and retrieving analysis history."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "analysis_history.db"
MAX_STORED_SOURCE_BYTES = 65536

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS analysis_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    created_at TEXT NOT NULL,
    status TEXT NOT NULL,
    run_type TEXT NOT NULL DEFAULT 'single_file',
    project_name TEXT,
    coverage REAL NOT NULL DEFAULT 0.0,
    mutation_score REAL NOT NULL DEFAULT 0.0,
    total_mutants INTEGER NOT NULL DEFAULT 0,
    killed_mutants INTEGER NOT NULL DEFAULT 0,
    surviving_mutants_count INTEGER NOT NULL DEFAULT 0,
    initial_coverage REAL NOT NULL DEFAULT 0.0,
    initial_mutation_score REAL NOT NULL DEFAULT 0.0,
    coverage_improvement REAL NOT NULL DEFAULT 0.0,
    mutation_score_improvement REAL NOT NULL DEFAULT 0.0,
    iterations INTEGER NOT NULL DEFAULT 0,
    all_mutants_killed INTEGER NOT NULL DEFAULT 0,
    source_file TEXT,
    generated_test_file TEXT,
    source_code TEXT,
    error_message TEXT,
    report_json TEXT
)
"""


def get_db_path() -> Path:
    """Resolve the persistent SQLite database path."""
    override = os.environ.get("ANALYSIS_HISTORY_DB", "").strip()
    return Path(override) if override else DEFAULT_DB_PATH


class AnalysisHistoryStore:
    """Lightweight SQLite store for pipeline analysis history."""

    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path) if db_path is not None else get_db_path()
        self.initialize()

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        """Create the history table if it does not already exist."""
        conn = self._connect()
        try:
            with conn:
                conn.execute(_CREATE_TABLE_SQL)
                columns = {
                    row["name"]
                    for row in conn.execute(
                        "PRAGMA table_info(analysis_history)"
                    ).fetchall()
                }
                if "run_type" not in columns:
                    conn.execute(
                        "ALTER TABLE analysis_history "
                        "ADD COLUMN run_type TEXT NOT NULL DEFAULT 'single_file'"
                    )
                if "project_name" not in columns:
                    conn.execute(
                        "ALTER TABLE analysis_history ADD COLUMN project_name TEXT"
                    )
        finally:
            conn.close()

    def save_analysis(
        self,
        *,
        filename: str,
        status: str,
        report: dict[str, Any] | None = None,
        source_code: str | None = None,
        error_message: str | None = None,
        run_type: str = "single_file",
        project_name: str | None = None,
    ) -> int:
        """Persist a completed or failed analysis record and return its ID."""
        if run_type not in {"single_file", "project_zip"}:
            raise ValueError(f"Unsupported analysis run type: {run_type}")
        report_data = report if isinstance(report, dict) else {}
        summary = report_data.get("summary") or {}
        initial = report_data.get("initial") or {}
        final = report_data.get("final") or {}

        stored_source: str | None = None
        if isinstance(source_code, str) and len(source_code.encode("utf-8")) <= MAX_STORED_SOURCE_BYTES:
            stored_source = source_code

        created_at = datetime.now(timezone.utc).isoformat()
        report_json = json.dumps(report_data) if report is not None else None

        params = (
            filename,
            created_at,
            status,
            run_type,
            project_name,
            float(final.get("coverage", summary.get("coverage", 0.0)) or 0.0),
            float(final.get("mutation_score", summary.get("mutation_score", 0.0)) or 0.0),
            int(final.get("total_mutants", summary.get("total_mutants", 0)) or 0),
            int(final.get("killed_mutants", summary.get("killed_mutants", 0)) or 0),
            int(
                final.get(
                    "surviving_mutants_count",
                    summary.get("surviving_mutants_count", 0),
                )
                or 0
            ),
            float(initial.get("coverage", 0.0) or 0.0),
            float(initial.get("mutation_score", 0.0) or 0.0),
            float(summary.get("coverage_improvement", 0.0) or 0.0),
            float(summary.get("mutation_score_improvement", 0.0) or 0.0),
            int(summary.get("iterations", 0) or 0),
            1 if summary.get("all_mutants_killed") else 0,
            report_data.get("source_file"),
            report_data.get("generated_test_file"),
            stored_source,
            error_message,
            report_json,
        )

        conn = self._connect()
        try:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO analysis_history (
                        filename,
                        created_at,
                        status,
                        run_type,
                        project_name,
                        coverage,
                        mutation_score,
                        total_mutants,
                        killed_mutants,
                        surviving_mutants_count,
                        initial_coverage,
                        initial_mutation_score,
                        coverage_improvement,
                        mutation_score_improvement,
                        iterations,
                        all_mutants_killed,
                        source_file,
                        generated_test_file,
                        source_code,
                        error_message,
                        report_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    params,
                )
                return int(cursor.lastrowid)
        finally:
            conn.close()

    def list_analyses(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return historical analysis summaries ordered newest first."""
        safe_limit = max(1, min(int(limit), 200))
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT
                    id,
                    filename,
                    created_at,
                    status,
                    run_type,
                    project_name,
                    coverage,
                    mutation_score,
                    total_mutants,
                    killed_mutants,
                    surviving_mutants_count,
                    initial_coverage,
                    initial_mutation_score,
                    coverage_improvement,
                    mutation_score_improvement,
                    iterations,
                    all_mutants_killed,
                    source_file,
                    generated_test_file,
                    error_message,
                    report_json
                FROM analysis_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        finally:
            conn.close()

        return [self._row_to_summary(row) for row in rows]

    def get_analysis(self, analysis_id: int) -> dict[str, Any] | None:
        """Return a single historical analysis record with its stored report."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM analysis_history WHERE id = ?",
                (int(analysis_id),),
            ).fetchone()
        finally:
            conn.close()

        if row is None:
            return None

        item = self._row_to_summary(row)
        item["source_code"] = row["source_code"]

        raw_report = row["report_json"]
        if raw_report:
            try:
                item["report"] = json.loads(raw_report)
            except json.JSONDecodeError:
                item["report"] = None
        else:
            item["report"] = None

        return item

    @staticmethod
    def _row_to_summary(row: sqlite3.Row) -> dict[str, Any]:
        summary = {
            "id": row["id"],
            "filename": row["filename"],
            "created_at": row["created_at"],
            "status": row["status"],
            "run_type": row["run_type"],
            "project_name": row["project_name"],
            "coverage": row["coverage"],
            "mutation_score": row["mutation_score"],
            "total_mutants": row["total_mutants"],
            "killed_mutants": row["killed_mutants"],
            "surviving_mutants_count": row["surviving_mutants_count"],
            "initial_coverage": row["initial_coverage"],
            "initial_mutation_score": row["initial_mutation_score"],
            "coverage_improvement": row["coverage_improvement"],
            "mutation_score_improvement": row["mutation_score_improvement"],
            "iterations": row["iterations"],
            "all_mutants_killed": bool(row["all_mutants_killed"]),
            "source_file": row["source_file"],
            "generated_test_file": row["generated_test_file"],
            "error_message": row["error_message"],
        }
        if row["run_type"] == "project_zip" and row["report_json"]:
            try:
                report = json.loads(row["report_json"])
            except json.JSONDecodeError:
                report = None
            project_summary = (
                report.get("summary", {})
                if isinstance(report, dict)
                else {}
            )
            if isinstance(project_summary, dict):
                summary["coverage"] = (
                    project_summary.get("coverage")
                    if project_summary.get("coverage_complete")
                    else None
                )
                summary["mutation_score"] = (
                    project_summary.get("mutation_score")
                    if project_summary.get("mutation_complete")
                    else None
                )
                if project_summary.get("mutation_complete"):
                    summary["total_mutants"] = project_summary.get(
                        "total_mutants"
                    )
                    summary["killed_mutants"] = project_summary.get(
                        "killed_mutants"
                    )
                    total_mutants = project_summary.get("total_mutants") or 0
                    killed_mutants = project_summary.get("killed_mutants") or 0
                    summary["surviving_mutants_count"] = max(
                        0,
                        total_mutants - killed_mutants,
                    )
                    summary["all_mutants_killed"] = bool(
                        total_mutants > 0 and total_mutants == killed_mutants
                    )
        return summary
