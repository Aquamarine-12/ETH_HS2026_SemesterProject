"""Defines the execution backend shared by benchmarking and profiling."""

from enum import StrEnum


class Device(StrEnum):
    """Selects the execution backend."""

    CPU = "cpu"
    GPU = "gpu"
