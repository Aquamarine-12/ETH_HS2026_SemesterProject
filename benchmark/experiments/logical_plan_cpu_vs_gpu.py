"""Compares DuckDB's optimized logical EXPLAIN trees for one TPC-H query.

Both configurations plan the original SQL directly. Sirius may apply further
rewrites to its own copy during GPU planning.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
import difflib
import json
from pathlib import Path
import sys

import duckdb

# Use the active benchmark's connection and backend setup.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import (
    DEFAULT_SIRIUS_EXTENSION,
    Device,
    IoBackend,
    RunSettings,
    configure_connection,
    connect_database,
    initialize_database,
)
from json_io import create_result_directory


def parse_arguments() -> argparse.Namespace:
    """Parses the database, query, and Sirius setup for the comparison."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--query", type=int, choices=range(1, 23), default=1)
    parser.add_argument("--sirius-extension", type=Path,
                        default=DEFAULT_SIRIUS_EXTENSION)
    parser.add_argument("--io-backend", type=IoBackend, choices=list(IoBackend),
                        default=IoBackend.IO_URING)
    parser.add_argument("--output-dir", type=Path,
                        help="New directory for the query, plans, and diff")
    return parser.parse_args()


def explain(
    root: duckdb.DuckDBPyConnection, device: Device, sql: str
) -> str:
    """Returns the optimized logical tree with benchmark worker settings."""
    with root.cursor() as connection:
        configure_connection(connection, device)
        connection.execute("SET explain_output = 'optimized_only'")
        rows = connection.execute(f"EXPLAIN (FORMAT JSON) {sql}").fetchall()
    # Normalize JSON formatting while preserving the order of plan children.
    plan = json.loads(dict(rows)["logical_opt"])
    return json.dumps(plan, indent=2, sort_keys=True) + "\n"


def compare(settings: RunSettings, query_id: int, directory: Path) -> None:
    """Captures CPU and Sirius plans in separate read-only instances."""
    config_path = directory / "sirius.yaml"
    with connect_database(settings) as cpu:
        queries, _ = initialize_database(cpu, settings, config_path)
        sql = queries[query_id]
        cpu_plan = explain(cpu, settings.device, sql)

    gpu_settings = replace(settings, device=Device.GPU)
    with connect_database(gpu_settings) as gpu:
        initialize_database(gpu, gpu_settings, config_path)
        gpu_plan = explain(gpu, gpu_settings.device, sql)

    diff = "".join(difflib.unified_diff(
        cpu_plan.splitlines(keepends=True), gpu_plan.splitlines(keepends=True),
        fromfile="cpu.json", tofile="gpu.json",
    ))
    (directory / "query.sql").write_text(sql, encoding="utf-8")
    (directory / "cpu.json").write_text(cpu_plan, encoding="utf-8")
    (directory / "gpu.json").write_text(gpu_plan, encoding="utf-8")
    (directory / "logical_plan.diff").write_text(diff, encoding="utf-8")
    result = "differ" if diff else "match"
    print(f"Q{query_id}: CPU and Sirius EXPLAIN trees {result}.")


def main() -> None:
    """Creates a fresh output directory and runs the comparison."""
    args = parse_arguments()
    settings = RunSettings(
        db=args.db.expanduser().resolve(),
        sirius_extension=args.sirius_extension.expanduser(),
        io_backend=args.io_backend,
    )
    if args.output_dir is None:
        directory = create_result_directory(
            Path("results"), f"logical-plan-q{args.query}"
        )
    else:
        directory = args.output_dir.expanduser()
        directory.mkdir(parents=True, exist_ok=False)
    compare(settings, args.query, directory)
    print(f"Saved plans and diff to {directory.resolve()}")


if __name__ == "__main__":
    main()
