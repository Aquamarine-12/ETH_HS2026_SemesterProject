"""Normalizes recorded family timings and averages them across captures."""

from collections import defaultdict
from dataclasses import asdict, dataclass
from statistics import mean
from typing import TypeAlias

from device import Device
from json_io import JsonObject

from .latencies import QUERIES, Scenario
from .profiles import FAMILIES, Capture, FamilyTime


FAMILY_NAMES = (*FAMILIES, "Unclassified")


@dataclass(frozen=True)
class FamilyShare:
    """Holds the observed operator names and mean percentage for a family."""

    operators: tuple[str, ...] = ()
    percent: float | None = None


QueryShares: TypeAlias = dict[Device, dict[int, dict[str, FamilyShare]]]
Percentages: TypeAlias = dict[str, float]
SampleShares: TypeAlias = dict[Device, list[dict[int, Percentages]]]


def execution_shares(timings: dict[str, FamilyTime]) -> Percentages | None:
    """Computes shares when all observed families have a recorded timing."""
    durations = {}
    for family, timing in timings.items():
        if timing.milliseconds is None:
            return None
        durations[family] = timing.milliseconds
    total = sum(durations.values())
    if total <= 0:
        return None
    return {family: 100 * durations.get(family, 0) / total for family in FAMILY_NAMES}


def query_shares(
    query: int, captures: list[Capture],
) -> tuple[dict[str, FamilyShare], dict[int, Percentages]]:
    """Returns a query summary and the contributing run means."""
    names: dict[str, set[str]] = defaultdict(set)
    run_means = {}
    for index, capture in enumerate(captures):
        streams = []
        for stream in range(capture.run.connections):
            timings = capture.queries.get((stream, query), {})
            for family, timing in timings.items():
                names[family].update(timing.names)
            shares = execution_shares(timings)
            if shares is not None:
                streams.append(shares)
        if streams:
            run_means[index] = {
                family: mean(row[family] for row in streams) for family in FAMILY_NAMES
            }
    if not names:
        return {}, run_means
    summary = {
        family: FamilyShare(
            tuple(sorted(names[family])),
            mean(run[family] for run in run_means.values()) if run_means else None,
        )
        for family in FAMILY_NAMES
    }
    return summary, run_means


def summarize_shares(captures: list[Capture]) -> tuple[QueryShares, SampleShares]:
    """Collects per-query summaries and sample means by device."""
    by_device: dict[Device, list[Capture]] = defaultdict(list)
    for capture in captures:
        by_device[capture.run.device].append(capture)
    shares: QueryShares = {}
    samples: SampleShares = {}
    for device, runs in by_device.items():
        shares[device] = {}
        samples[device] = [{} for _ in runs]
        for query in QUERIES:
            summary, run_means = query_shares(query, runs)
            shares[device][query] = summary
            for index, percentages in run_means.items():
                samples[device][index][query] = percentages
    return shares, samples


def shares_document(
    shares: QueryShares, samples: SampleShares, scenario: Scenario, metadata: JsonObject,
) -> JsonObject:
    """Serializes query summaries and unrounded run means for plotting."""
    return {
        "scenario": asdict(scenario),
        "gpu_io_backend": metadata.get("io_backend"),
        "cpu_model": metadata.get("cpu_model"),
        "gpu_model": metadata.get("gpu_model"),
        "families": list(FAMILY_NAMES),
        "query_percentages": {
            device.value: {
                str(query): {family: value.percent for family, value in summary.items()}
                for query, summary in queries.items()
            }
            for device, queries in shares.items()
        },
        "sample_query_percentages": {
            device.value: runs for device, runs in samples.items()
        },
    }
