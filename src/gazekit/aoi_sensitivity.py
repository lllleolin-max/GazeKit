"""Compare nested eye-box presets on the same recording."""

from __future__ import annotations

from collections.abc import Iterable

from .dynamic_aoi import Region, validate_regions


def eye_sizes() -> tuple[Region, ...]:
    return tuple(
        Region.eyes("eye_" + name, width)
        for name, width in (("small", 1.3), ("medium", 1.5), ("large", 1.8))
    )


def compare(summary: Iterable[dict], regions: Iterable[Region]) -> list[dict]:
    """Compute increments relative to the preceding smaller region."""
    named = {r.name: r for r in validate_regions(regions)}
    totals = {}
    for row in summary:
        key = row["aoi_label"]
        if key in totals:
            raise ValueError("Compare a single summary, without duplicate labels")
        totals[key] = row
    previous = None
    result = []
    for preset in eye_sizes():
        key = preset.name
        if key not in totals or key not in named:
            raise ValueError("Require eye_small, eye_medium and eye_large")
        region = named[key]
        row = totals[key]
        if previous is not None and (
            row["count"] < previous["count"]
            or row["duration_ms"] < previous["duration_ms"]
            or row["threshold"] != previous["threshold"]
        ):
            raise ValueError("Expected nested counts and durations at one threshold")
        result.append(
            {
                "eye_size": key,
                "width_ipd": round(region.x2 - region.x1, 10),
                "height_ipd": round(region.y2 - region.y1, 10),
                **{
                    k: row[k]
                    for k in (
                        "count",
                        "duration_ms",
                        "mean_ms",
                        "face_duration_ratio",
                        "threshold",
                    )
                },
                "compared_with": previous["aoi_label"] if previous else None,
                "added_count": row["count"] - previous["count"] if previous else None,
                "added_duration_ms": round(
                    row["duration_ms"] - previous["duration_ms"], 6
                )
                if previous
                else None,
            }
        )
        previous = row
    return result
