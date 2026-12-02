"""Collects native DuckDB profiles without owning benchmark execution.

Each measured worker retains its own captures. Retrieval happens before the
next SQL statement; file writing is deferred until the process's workload ends.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import duckdb

from device import Device
from json_io import write_json


def enable_profiling(connection: duckdb.DuckDBPyConnection) -> None:
    """Enables DuckDB 2.0 metrics without automatic file or console output."""
    connection.execute("SET tracked_metrics = ['*']")
    connection.execute("SET enable_profiling = 'no_output'")


def label_query(connection: duckdb.DuckDBPyConnection, label: str) -> None:
    """Labels the next Sirius query using the caller's execution identifiers."""
    escaped = label.replace("'", "''")
    connection.execute(f"CALL sirius_set_query_label('{escaped}')").fetchall()


@dataclass
class QueryProfile:
    """Retains one completed query's native profiles and clock readings."""

    query_id: int
    started_at: float
    finished_at: float
    profile_json: str
    profile_html: str


@dataclass
class StreamProfiler:
    """Collects one measured stream, with no shared mutable capture buffer."""

    connections: int
    stream_id: int
    device: Device
    started_at: float = 0.0
    captures: list[QueryProfile] = field(default_factory=list)

    def before_query(
        self, connection: duckdb.DuckDBPyConnection, query_id: int,
    ) -> None:
        """Identifies GPU work before starting the query latency timer."""
        if self.device == Device.GPU:
            label_query(connection, self.query_label(query_id))

    def query_label(self, query_id: int) -> str:
        """Identifies a query across all Ns and streams in a shared runtime."""
        return f"n{self.connections}_stream{self.stream_id}_q{query_id}"

    def capture(
        self, connection: duckdb.DuckDBPyConnection, query_id: int,
        started_at: float, finished_at: float,
    ) -> None:
        """Copies both engine-rendered formats before any further SQL."""
        self.captures.append(QueryProfile(
            query_id, started_at, finished_at,
            connection.get_profiling_information(format="json"),
            connection.get_profiling_information(format="html"),
        ))

    def save(self, directory: Path) -> None:
        """Writes retained profiles and their offsets from workload release."""
        directory.mkdir(parents=True, exist_ok=True)
        timeline = []
        for capture in self.captures:
            stem = directory / f"q{capture.query_id:02d}"
            stem.with_suffix(".json").write_text(
                capture.profile_json, encoding="utf-8",
            )
            stem.with_suffix(".html").write_text(
                capture.profile_html, encoding="utf-8",
            )
            timing: dict[str, object] = {
                "query_id": capture.query_id,
                "start_s": capture.started_at - self.started_at,
                "end_s": capture.finished_at - self.started_at,
            }
            if self.device == Device.GPU:
                timing["query_label"] = self.query_label(capture.query_id)
            timeline.append(timing)
        write_json(directory / "timeline.json", {
            "connections": self.connections, "stream_id": self.stream_id,
            "queries": timeline,
        })
