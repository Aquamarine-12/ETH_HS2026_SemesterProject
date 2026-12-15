"""Selects archived runs and calculates CPU and GPU query means."""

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


@dataclass(frozen=True)
class Scenario:
    """Selects a fixed connection count, query order, and warmup count."""

    connections: int
    seed: str | int
    warmup_streams: int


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
    def connections(self) -> int:
        """Returns the number of measured streams."""
        return self.data["connections"]

    @property
    def query_orders(self) -> dict[int, list[int]]:
        """Returns each stream's measured query order by stream ID."""
        return {
            stream["stream_id"]: stream["query_order"]
            for stream in self.data["streams"]
        }

    def latency_ms(self, query: int) -> float:
        """Averages execute-and-fetch latency across this run's streams."""
        query_id = str(query)
        return mean(
            stream["query_latencies_s"][query_id]
            for stream in self.data["streams"]
        ) * 1e3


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


def read_run(path: Path, scenario: Scenario) -> Run:
    """Reads a run and validates its recorded scenario and streams."""
    data = read_json(path)
    for key in ("connections", "seed", "warmup_streams"):
        expected = getattr(scenario, key)
        if data[key] != expected:
            raise ValueError(
                f"{path}: expected {key}={expected!r}, found {data[key]!r}"
            )
    streams = data["streams"]
    if sorted(stream["stream_id"] for stream in streams) != list(
        range(scenario.connections)
    ):
        raise ValueError(f"{path}: expected {scenario.connections} measured streams")
    for stream in streams:
        stream_id = stream["stream_id"]
        if sorted(stream["query_order"]) != list(QUERIES):
            raise ValueError(f"{path}: unexpected query order for stream {stream_id}")
        if set(stream["query_latencies_s"]) != {str(query) for query in QUERIES}:
            raise ValueError(f"{path}: expected one latency per query for stream {stream_id}")
    return Run(path, data)


def check_consistency(run: Run, reference: Run, keys: tuple[str, ...]) -> None:
    """Rejects comparison groups that mix recorded workload settings."""
    if run.query_orders != reference.query_orders:
        raise ValueError(
            f"Different measured query order in {run.path} and {reference.path}"
        )
    for key in keys:
        if run.data.get(key) != reference.data.get(key):
            raise ValueError(f"Different {key} in {run.path} and {reference.path}")


def load_runs(
    index: Path, scenario: Scenario, entries: list[JsonObject] | None = None,
) -> dict[Device, list[Run]]:
    """Loads ordinary results for the selected scenario."""
    role = "baseline" if scenario.connections == 1 else "measurement"
    if entries is None:
        entries = read_json(index)["runs"]
    paths = {
        (index.parent / entry["result_json"]).resolve(): Device(entry["device"])
        for entry in entries
        if entry["connections"] == scenario.connections
        and entry["seed"] == scenario.seed
        and entry["warmup_streams"] == scenario.warmup_streams
        and entry["role"] == role and not entry.get("profile", False)
        and (role == "baseline" or entry.get("included", True))
    }
    groups: dict[Device, list[Run]] = defaultdict(list)
    for path, device in paths.items():
        run = read_run(path, scenario)
        if run.device != device:
            raise ValueError(f"{path}: index lists device {device}, found {run.device}")
        if run.data["role"] != role:
            raise ValueError(f"{path}: expected role {role!r}, found {run.data['role']!r}")
        if not run.data.get("profile", False):
            groups[device].append(run)
    if groups.keys() != set(Device):
        raise ValueError(
            f"{index}: expected ordinary CPU and GPU results for "
            f"connections={scenario.connections}, seed={scenario.seed!r}, "
            f"and warmup_streams={scenario.warmup_streams}"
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
