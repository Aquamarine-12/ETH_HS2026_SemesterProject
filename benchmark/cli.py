"""Loads command-line arguments and optional TOML experiment settings.

Explicit arguments override TOML values, which override built-in defaults.
Paths in TOML are relative to that file; explicit CLI paths use the cwd.
This module also defines the small sweep settings used by the runner.
"""

from __future__ import annotations

import argparse
import tomllib
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

from core import Device, IoBackend, RunSettings, StreamOrder, StreamSeed

PATH_FIELDS = {
    "db",
    "sirius_extension",
    "baseline_json",
    "output",
    "results_dir",
}


@dataclass
class SweepSettings:
    """Describes the repeated parameter combinations in one experiment."""

    connections: list[int]
    samples: int
    devices: list[Device]
    warmup_streams: list[int]
    seeds: list[StreamSeed]
    output: Path


def read_config(path: Path | None) -> dict[str, Any]:
    """Reads an optional TOML document."""
    if path is None:
        return {}
    return tomllib.loads(path.read_text(encoding="utf-8"))


def resolve_paths(values: dict[str, Any], base: Path) -> dict[str, Any]:
    """Expands home directories and anchors configured filesystem paths."""
    resolved = values.copy()
    for key in PATH_FIELDS & resolved.keys():
        if resolved[key] is not None:
            path = Path(resolved[key]).expanduser()
            resolved[key] = (base / path).resolve()
    return resolved


def load_run_settings(args: argparse.Namespace) -> RunSettings:
    """Combines built-in, TOML, and explicit single-run settings."""
    config = args.config
    base = config.resolve().parent if config is not None else Path.cwd()
    values = resolve_paths(asdict(RunSettings()), base)
    values.update(resolve_paths(read_config(config).get("run", {}), base))
    names = {field.name for field in fields(RunSettings)}
    overrides = {key: val for key, val in vars(args).items() if key in names}
    values.update(resolve_paths(overrides, Path.cwd()))
    if hasattr(args, "connection_counts"):
        values["connections"] = args.connection_counts[0]
    # CLI enable/disable flags become one internal stream count.
    if (
        getattr(args, "command", None) == "benchmark"
        and not getattr(args, "warmup", False)
    ):
        values["warmup_streams"] = 0
    values["device"] = Device(values["device"])
    values["io_backend"] = IoBackend(values["io_backend"])
    values["seed"] = parse_seed(values["seed"])
    return RunSettings(**values)


def parse_seed(value: str | int) -> StreamSeed:
    """Parses a numeric shuffle seed or a named deterministic stream order."""
    if isinstance(value, int):
        return value
    try:
        return StreamOrder(value.upper())
    except ValueError:
        return int(value)


def add_io_backend_argument(parser: argparse.ArgumentParser) -> None:
    """Adds the GPU input-path option shared by single runs and sweeps."""
    parser.add_argument(
        "--io-backend", choices=list(IoBackend), default=argparse.SUPPRESS,
        help="Sirius I/O path (GPU only; default: io_uring)",
    )


def add_seed_argument(parser: argparse.ArgumentParser) -> None:
    """Adds query-order selection shared by single runs and sweeps."""
    parser.add_argument(
        "--seed",
        type=parse_seed,
        default=argparse.SUPPRESS,
        help="Integer shuffle seed, ASC, DESC, or ASC-DESC (default: ASC)",
    )


def add_profile_argument(parser: argparse.ArgumentParser) -> None:
    """Adds explicit CLI overrides for optional execution profiling."""
    parser.add_argument(
        "--profile", action=argparse.BooleanOptionalAction,
        default=argparse.SUPPRESS,
        help="Capture every measured query's native profiles (default: off)",
    )


def add_run_arguments(parser: argparse.ArgumentParser) -> None:
    """Adds options for standalone measurements.

    Direct runs use CLI options alone; configured runs also read a TOML file.
    """
    parser.add_argument("--config", type=Path, help="Benchmark TOML settings")
    parser.add_argument("--db", type=Path, default=argparse.SUPPRESS)
    parser.add_argument(
        "--device", choices=list(Device), default=argparse.SUPPRESS
    )
    parser.add_argument(
        "--connections", dest="connection_counts", type=int, nargs="+",
        default=argparse.SUPPRESS,
        help="One connection count, or a list for a shared warm batch",
    )
    add_seed_argument(parser)
    parser.add_argument(
        "--sirius-extension", type=Path, default=argparse.SUPPRESS
    )
    add_io_backend_argument(parser)
    add_profile_argument(parser)
    add_warmup_arguments(parser)
    parser.add_argument(
        "--baseline-json",
        "--baseline",
        dest="baseline_json",
        type=Path,
        default=argparse.SUPPRESS,
        help="Reference from a separate N=1 run",
    )
    parser.add_argument("--output", type=Path, default=argparse.SUPPRESS)
    parser.add_argument("--results-dir", type=Path, default=argparse.SUPPRESS)
    parser.add_argument("--sample", type=int, default=argparse.SUPPRESS)


def add_warmup_arguments(parser: argparse.ArgumentParser) -> None:
    """Adds benchmark CLI controls normalized to one internal count."""
    parser.add_argument(
        "--warmup", action=argparse.BooleanOptionalAction,
        default=argparse.SUPPRESS,
        help="Enable the configured warmup streams (default: off)",
    )
    parser.add_argument(
        "--warmup-streams", type=int, default=argparse.SUPPRESS,
        help="Concurrent warmup streams, each with 22 queries (default: 0)",
    )


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Parses args for table generation or a single measurement."""
    parser = argparse.ArgumentParser(description="TPC-H stream benchmark")
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser(
        "generate-table", help="Generate TPC-H tables"
    )
    generate.add_argument("--config", type=Path)
    generate.add_argument("--db", type=Path, default=argparse.SUPPRESS)
    generate.add_argument("--scale-factor", type=float, required=True)
    run = commands.add_parser("benchmark", help="Measure N concurrent streams")
    add_run_arguments(run)
    return parser.parse_args(argv)


def sweep_argument_parser(include_profile: bool = True) -> argparse.ArgumentParser:
    """Builds the shared sweep parser for ordinary and paired experiments."""
    parser = argparse.ArgumentParser(
        description="Repeat TPC-H parameter sweeps"
    )
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--samples", type=int)
    parser.add_argument("--db", type=Path, default=argparse.SUPPRESS)
    parser.add_argument("--devices", choices=list(Device), nargs="+")
    parser.add_argument("--connections", type=int, nargs="+")
    parser.add_argument(
        "--seed", "--seeds", dest="seeds", nargs="+", type=parse_seed,
        default=argparse.SUPPRESS,
        help="Query orders: ASC, DESC, ASC-DESC, or integer shuffle seeds",
    )
    add_io_backend_argument(parser)
    if include_profile:
        add_profile_argument(parser)
    parser.add_argument(
        "--warmup-streams", type=int, nargs="+", default=argparse.SUPPRESS,
        help="Warmup counts to sweep; 0 means cold cache (default: 0)",
    )
    return parser


def parse_sweep_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Parses the experiment file and optional sweep overrides."""
    return sweep_argument_parser().parse_args(argv)


def load_sweep_settings(
    args: argparse.Namespace, run: RunSettings
) -> SweepSettings:
    """Resolves sweep values without treating them as single-run overrides."""
    values = read_config(args.config).get("sweep", {})
    for name in ("connections", "samples", "warmup_streams", "seeds", "devices"):
        value = getattr(args, name, None)
        if value is not None:
            values[name] = value
    output = run.results_dir
    if "output" in values:
        output = resolve_paths(
            {"output": values["output"]}, args.config.resolve().parent
        )["output"]
    if args.output is not None:
        output = args.output.expanduser().resolve()
    return SweepSettings(
        connections=values["connections"],
        samples=values.get("samples", 5),
        devices=[
            Device(value) for value in values.get("devices", [run.device])
        ],
        warmup_streams=values.get("warmup_streams", [run.warmup_streams]),
        seeds=[parse_seed(value) for value in values.get("seeds", [run.seed])],
        output=output,
    )
