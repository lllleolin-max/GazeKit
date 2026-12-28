"""Accumulate independent hits and score pre-existing fixation intervals."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


def check_threshold(value: float) -> float:
    if (
        type(value) not in (float, int)
        or not math.isfinite(value)
        or not 0 < value <= 1
    ):
        raise ValueError("Use a threshold in (0, 1]")
    return value


@dataclass(frozen=True)
class Decision:
    label: str
    threshold: float
    total: int
    valid: int
    counts: dict[str, int]
    ratios: dict[str, float | None]
    flags: dict[str, bool | None]

    def fields(self) -> dict:
        """Flatten to a table. Empty cells distinguish unclassified from zero."""
        return {
            "aoi_label": self.label,
            "gaze_count": self.total,
            "valid_gaze_count": self.valid,
            "valid_ratio": self.valid / self.total if self.total else None,
            **{k: int(v) if v is not None else None for k, v in self.flags.items()},
            **{k + "_count": v for k, v in self.counts.items()},
            **{k + "_ratio": v for k, v in self.ratios.items()},
        }


class Votes:
    """One accumulator per (recording, raw section, fixation). Store only counts."""

    def __init__(self, regions: Iterable[str]):
        if isinstance(regions, str):
            raise TypeError("Pass a sequence of region names")
        self.counts = {"face": 0, "nonface": 0}
        reserved = set(
            "face nonface other_face face_count nonface_count face_ratio nonface_ratio gaze_count valid_gaze_count valid_ratio aoi_label".split()
        )
        for name in regions:
            if not isinstance(name, str) or not name.isidentifier():
                raise ValueError("Invalid AOI name")
            fields = {name.casefold() + suffix for suffix in ("", "_count", "_ratio")}
            if fields & reserved:
                raise ValueError(f"Conflicting AOI name: {name}")
            reserved.update(fields)
            self.counts[name] = 0
        self.total = 0

    def add(self, hits: Mapping[str, bool] | None) -> None:
        if hits is not None:
            if hits.keys() != self.counts.keys() or any(
                type(v) is not bool for v in hits.values()
            ):
                raise ValueError(
                    "Supply exactly one boolean for face, nonface and every region"
                )
            if hits["face"] == hits["nonface"] or (
                hits["nonface"] and sum(hits.values()) != 1
            ):
                raise ValueError(
                    "Face and nonface partition valid gaze. Region hits require face"
                )
            for key, value in hits.items():
                self.counts[key] += int(value)
        self.total += 1

    def decide(self, threshold: float = 0.5) -> Decision:
        """Change the threshold and call again without revisiting images or gaze."""
        check_threshold(threshold)
        counts = self.counts.copy()
        valid = counts["face"] + counts["nonface"]
        ratios = {name: n / valid if valid else None for name, n in counts.items()}
        flags: dict[str, bool | None] = dict.fromkeys(counts)
        label = "no_valid_gaze" if self.total else "no_samples"
        if valid:
            label = "face" if 2 * counts["face"] >= valid else "nonface"
            if ratios[label] >= threshold:
                flags["face"] = label == "face"
                flags["nonface"] = label == "nonface"
            else:
                label = "below_threshold"
            for name in counts:
                if name not in ("face", "nonface"):
                    flags[name] = label == "face" and ratios[name] >= threshold
        flags["other_face"] = (
            None
            if flags["face"] is None
            else (
                flags["face"]
                and not any(v for k, v in flags.items() if k not in ("face", "nonface"))
            )
        )
        return Decision(label, threshold, self.total, valid, counts, ratios, flags)


def summarize(events: Iterable[tuple[int, Decision]]) -> list[dict]:
    """Sum full fixation durations in ns, once per matching label."""
    counts = {}
    durations = {}
    threshold = None
    total = 0
    for ns, decision in events:
        if type(ns) is not int or ns <= 0:
            raise ValueError("Each fixation requires a positive integer duration in ns")
        if threshold is None:
            threshold = decision.threshold
            counts = dict.fromkeys(decision.flags, 0)
            durations = counts.copy()
        if decision.flags.keys() != counts.keys() or decision.threshold != threshold:
            raise ValueError("Cannot aggregate different AOIs or thresholds")
        if decision.flags["face"] is not None:
            total += ns
        for key, hit in decision.flags.items():
            if hit:
                counts[key] += 1
                durations[key] += ns
    result = []
    for key, n in counts.items():
        ns = durations[key]
        face_ns = durations["face"]
        result.append(
            {
                "aoi_label": key,
                "count": n,
                "duration_ms": ns / 1_000_000,
                "mean_ms": ns / 1_000_000 / n if n else None,
                "duration_ratio": ns / total if total else None,
                "face_duration_ratio": ns / face_ns
                if key != "nonface" and face_ns
                else None,
                "threshold": threshold,
            }
        )
    return result
