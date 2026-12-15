"""Normalizes recorded family timings and averages them across captures."""

from collections import defaultdict
from dataclasses import dataclass
from statistics import mean
from typing import TypeAlias

from device import Device

from .latencies import QUERIES
from .profiles import FAMILIES, Capture, FamilyTime


FAMILY_NAMES = (*FAMILIES, "Unclassified")


@dataclass(frozen=True)
class FamilyShare:
    """Holds the observed operator names and mean percentage for a family."""

    operators: tuple[str, ...] = ()
    percent: float | None = None


QueryShares: TypeAlias = dict[Device, dict[int, dict[str, FamilyShare]]]


def execution_shares(timings: dict[str, FamilyTime]) -> dict[str, float] | None:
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


def query_shares(query: int, captures: list[Capture]) -> dict[str, FamilyShare]:
    """Averages execution shares across streams and then across runs."""
    names: dict[str, set[str]] = defaultdict(set)
    run_means = []
    for capture in captures:
        streams = []
        for stream in range(capture.run.connections):
            timings = capture.queries.get((stream, query), {})
            for family, timing in timings.items():
                names[family].update(timing.names)
            shares = execution_shares(timings)
            if shares is not None:
                streams.append(shares)
        if streams:
            run_means.append({
                family: mean(row[family] for row in streams) for family in FAMILY_NAMES
            })
    if not names:
        return {}
    return {
        family: FamilyShare(
            tuple(sorted(names[family])),
            mean(run[family] for run in run_means) if run_means else None,
        )
        for family in FAMILY_NAMES
    }


def summarize_shares(captures: list[Capture]) -> QueryShares:
    """Computes the per-query compositions for each profiled device."""
    by_device: dict[Device, list[Capture]] = defaultdict(list)
    for capture in captures:
        by_device[capture.run.device].append(capture)
    return {
        device: {query: query_shares(query, samples) for query in QUERIES}
        for device, samples in by_device.items()
    }
