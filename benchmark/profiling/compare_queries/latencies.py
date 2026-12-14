"""Selects archived baselines and calculates CPU and GPU query means."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

from device import Device
from json_io import JsonObject, read_json


QUERIES = tuple(range(1, 23))
CONTEXT_KEYS = ("database", "duckdb_version", "cpu_model")
GPU_KEYS = ("io_backend", "gpu_model", "cpu_fallback")


@dataclass
class Run:
    """Holds a benchmark result and its location."""

    path: Path
    data: JsonObject

    @property
    def device(self) -> Device:
        """Returns the execution device recorded in the result."""
        return Device(self.data["device"])

    @property
    def query_order(self) -> list[int]:
        """Returns the measured order for the sole stream."""
        return self.data["streams"][0]["query_order"]

    def latency_ms(self, query: int) -> float:
        """Returns the sole stream's execute-and-fetch latency."""
        return self.data["streams"][0]["query_latencies_s"][str(query)] * 1e3


@dataclass
class QueryLatency:
    """Holds the CPU and GPU means for one query."""

    query: int
    cpu_ms: float
    gpu_ms: float

    @property
    def gap_ms(self) -> float:
        """Returns the signed GPU-minus-CPU gap."""
        return self.gpu_ms - self.cpu_ms


def read_run(path: Path, seed: str | int, warmup_streams: int) -> Run:
    """Reads an N=1 run and validates its recorded scenario."""
    data = read_json(path)
    for key, expected in (
        ("connections", 1), ("seed", seed), ("warmup_streams", warmup_streams),
    ):
        if data[key] != expected:
            raise ValueError(
                f"{path}: expected {key}={expected!r}, found {data[key]!r}"
            )
    stream, = data["streams"]
    if stream["stream_id"] != 0 or sorted(stream["query_order"]) != list(QUERIES):
        raise ValueError(f"Unexpected stream or query order in {path}")
    if set(stream["query_latencies_s"]) != {str(query) for query in QUERIES}:
        raise ValueError(f"Expected one latency per TPC-H query in {path}")
    return Run(path, data)


def check_consistency(run: Run, reference: Run, keys: tuple[str, ...]) -> None:
    """Rejects comparison groups that mix recorded workload settings."""
    if run.query_order != reference.query_order:
        raise ValueError(
            f"Different measured query order in {run.path} and {reference.path}"
        )
    for key in keys:
        if run.data.get(key) != reference.data.get(key):
            raise ValueError(f"Different {key} in {run.path} and {reference.path}")


def load_runs(
    index: Path, seed: str | int, warmup_streams: int,
) -> dict[Device, list[Run]]:
    """Loads ordinary N=1 baselines for the scenario selected in the index."""
    entries = {
        (index.parent / entry["result_json"]).resolve(): Device(entry["device"])
        for entry in read_json(index)["runs"]
        if entry["connections"] == 1 and entry["seed"] == seed
        and entry["warmup_streams"] == warmup_streams
        and entry["role"] == "baseline" and not entry.get("profile", False)
    }
    groups: dict[Device, list[Run]] = defaultdict(list)
    for path, device in entries.items():
        run = read_run(path, seed, warmup_streams)
        if run.device != device:
            raise ValueError(f"{path}: index lists device {device}, found {run.device}")
        if run.data["role"] != "baseline":
            raise ValueError(f"The index declares a baseline, but {path} does not")
        if not run.data.get("profile", False):
            groups[device].append(run)
    if groups.keys() != set(Device):
        raise ValueError(
            f"{index}: expected ordinary CPU and GPU baselines for "
            f"seed={seed!r} and warmup_streams={warmup_streams}"
        )
    for device, runs in groups.items():
        for run in runs:
            check_consistency(run, groups[Device.CPU][0], CONTEXT_KEYS)
            if device == Device.GPU:
                check_consistency(run, groups[Device.GPU][0], GPU_KEYS)
    return groups


def rank_queries(groups: dict[Device, list[Run]]) -> list[QueryLatency]:
    """Computes the two device means and ranks signed latency gaps."""
    ranked = [
        QueryLatency(
            query,
            cpu_ms=mean(run.latency_ms(query) for run in groups[Device.CPU]),
            gpu_ms=mean(run.latency_ms(query) for run in groups[Device.GPU]),
        )
        for query in QUERIES
    ]
    return sorted(ranked, key=lambda row: (-row.gap_ms, row.query))
