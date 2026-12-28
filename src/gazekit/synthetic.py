"""Deterministic, invented data without recordings or participant information."""

from __future__ import annotations


def recording() -> dict:
    base = 1_800_000_000_000_000_001

    def ns(ms):
        return base + ms * 1_000_000

    times = (0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330)
    points = [
        (0, "01", [50, 40]),
        (10, "01", [50, 40]),
        (20, "01", [80, 40]),
        (30, "01", [84, 40]),
        (61, "02", [80, 40]),
        (72, "02", [80, 40]),
        (83, "02", [50, 40]),
        (90, "02", [130, 40]),
        (120, "03", [120, 40]),
        (132, "03", [50, 40]),
        (150, "03", [120, 40]),
        (180, "04", None),
        (210, "04", [50, 40]),
        (300, "06", [50, 78]),
        (330, "06", [55, 81]),
    ]
    return {
        "recording_id": "synthetic",
        "frames": [{"time_ns": ns(t), "section": "raw"} for t in times],
        "detections": [
            {
                "time_ns": ns(t),
                "box": [0, 0, 100, 100],
                "eye_a": [30, 40],
                "eye_b": [70, 40],
            }
            for t in times
            if t != 210
        ],
        "fixations": [
            {
                "section": "raw",
                "fixation_id": f"{i + 1:02d}",
                "start_ns": ns(60 * i),
                "end_ns": ns(60 * (i + 1)),
            }
            for i in range(6)
        ],
        "samples": [
            {
                "time_ns": ns(t),
                "section": "raw",
                "point": point,
                "fixation_id": fix,
                "blink": t == 132,
            }
            for t, fix, point in points
        ],
    }
