"""Captures native DuckDB profiles and Sirius GPU execution traces.

Reuses the active benchmark's cold-start setup and N=1 worker connection.
This diagnostic runs one TPC-H query, fully fetches it, and saves DuckDB 2.0's
native JSON and HTML profiles without conversion or overhead measurement.
GPU captures always enable Quent, with NVTX capture disabled.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
import time

# Use the active benchmark helpers when invoked directly from any directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import duckdb

from core import (
    DEFAULT_SIRIUS_EXTENSION, Device, IoBackend, RunSettings,
    configure_connection, open_session,
)
from hardware import hardware_info
from json_io import create_result_directory, write_json


@dataclass
class QueryCapture:
    """Contains one query's raw profile, timing, and engine information."""

    profile_json: str
    profile_html: str
    wall_s: float
    row_count: int
    engine_version: list[str]
    engine_settings: dict[str, str]


def parse_arguments() -> argparse.Namespace:
    """Parses the single-query visibility check's settings."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--device", type=Device, choices=list(Device),
                        default=Device.CPU)
    parser.add_argument("--query", type=int, choices=range(1, 23), default=9)
    parser.add_argument("--sirius-extension", type=Path,
                        default=DEFAULT_SIRIUS_EXTENSION)
    parser.add_argument("--io-backend", type=IoBackend, choices=list(IoBackend),
                        default=IoBackend.IO_URING)
    parser.add_argument("--output-dir", type=Path,
                        help="New artifact directory; defaults to results/profile-...")
    return parser.parse_args()


def enable_profiling(connection: duckdb.DuckDBPyConnection) -> None:
    """Enables all available metrics, retaining the engine's raw schema."""
    connection.execute("SET tracked_metrics = ['*']")
    connection.execute("SET enable_profiling = 'no_output'")


def capture_query(
    connection: duckdb.DuckDBPyConnection, sql: str, device: Device,
    query_id: int,
) -> QueryCapture:
    """Fully executes one query and retrieves its profile on the worker."""
    # System table functions are CPU metadata, not GPU workload. Restore the
    # benchmark's worker configuration before enabling profiling or timing.
    print("Reading engine metadata on CPU...", flush=True)
    if device == Device.GPU:
        connection.execute("SET gpu_execution = false")
    version = connection.execute("PRAGMA version").fetchone()
    settings = dict(connection.execute(
        "SELECT name, value FROM duckdb_settings() WHERE name IN "
        "('threads', 'memory_limit', 'enable_duckdb_fallback')"
    ).fetchall())
    if device == Device.GPU:
        # Label the next Sirius query while system calls still execute on CPU.
        connection.execute(
            f"CALL sirius_set_query_label('tpch_q{query_id}')"
        ).fetchall()
    configure_connection(connection, device)
    print("Enabling query profiling...", flush=True)
    enable_profiling(connection)
    print(f"Executing TPC-H query on {device}...", flush=True)
    start = time.perf_counter()
    rows = connection.execute(sql).fetchall()
    elapsed = time.perf_counter() - start
    # Read both formats from the same completed query, outside its timer and
    # before any further SQL can replace the profile. DuckDB renders the HTML.
    print("Retrieving completed query profile...", flush=True)
    raw = connection.get_profiling_information(format="json")
    html = connection.get_profiling_information(format="html")
    return QueryCapture(
        profile_json=raw, profile_html=html, wall_s=elapsed, row_count=len(rows),
        engine_version=list(version), engine_settings=settings,
    )


def save_capture(
    settings: RunSettings, query_id: int, sql: str, result: QueryCapture,
    directory: Path,
) -> None:
    """Saves native profiles and observed metadata after query completion."""
    # Validate JSON before publishing, but preserve the returned text verbatim.
    json.loads(result.profile_json)
    (directory / "profile.json").write_text(result.profile_json, encoding="utf-8")
    (directory / "profile.html").write_text(result.profile_html, encoding="utf-8")
    (directory / "query.sql").write_text(sql + "\n", encoding="utf-8")
    metadata = {
        "device": settings.device, "query_id": query_id,
        "database": str(settings.db), "wall_s": result.wall_s,
        "result_rows": result.row_count,
        "duckdb_python_version": duckdb.__version__, "process_id": os.getpid(),
        "hardware": hardware_info(), "engine_version": result.engine_version,
        "engine_settings": result.engine_settings,
    }
    if settings.device == Device.GPU:
        metadata["io_backend"] = settings.io_backend
        metadata["cuda_visible_devices"] = os.environ.get("CUDA_VISIBLE_DEVICES")
        metadata["query_label"] = f"tpch_q{query_id}"
    write_json(directory / "metadata.json", metadata)
    print(f"Captured {settings.device} Q{query_id}: {result.wall_s:.6f} s, "
          f"{result.row_count} result rows")
    print(f"Raw profile: {directory / 'profile.json'}")
    print(f"HTML profile: {directory / 'profile.html'}")


def capture(args: argparse.Namespace, directory: Path) -> None:
    """Runs the cold N=1 check, enabling Quent for every GPU capture."""
    settings = RunSettings(db=args.db.expanduser().resolve(), device=args.device,
                           connections=1, warmup_streams=0,
                           sirius_extension=args.sirius_extension.expanduser(),
                           io_backend=args.io_backend)
    telemetry_directory = directory / "quent" if args.device == Device.GPU else None
    if telemetry_directory is not None:
        telemetry_directory.mkdir()
    with open_session(settings, directory / "sirius.yaml",
                      telemetry_directory=telemetry_directory) as session:
        sql = session.queries[args.query]
        result = session.pool.submit(
            capture_query, session.connections[0], sql, settings.device, args.query,
        ).result()
    save_capture(settings, args.query, sql, result, directory)


def main() -> None:
    """Creates a unique directory and captures one diagnostic profile."""
    args = parse_arguments()
    if args.output_dir is None:
        directory = create_result_directory(
            Path("results"), f"profile-{args.device}-q{args.query}"
        ).resolve()
    else:
        directory = args.output_dir.expanduser().resolve()
        directory.mkdir(parents=True, exist_ok=False)
    capture(args, directory)


if __name__ == "__main__":
    main()
