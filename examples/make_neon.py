"""Generate a tiny, synthetic pair of Neon-style exports in a NEW directory."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from gazekit.synthetic import recording


def generate(folder: Path) -> tuple[Path, Path]:
    data = recording()
    folder.mkdir(parents=True, exist_ok=False)
    raw, mapper = folder / "raw", folder / "mapper"
    raw.mkdir()
    mapper.mkdir()
    base = ["recording id", "section id"]
    ts = "timestamp [ns]"
    fix = "fixation id"
    rec = data["recording_id"]

    def put(path, fields, rows):
        with path.open("x", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(base + fields)
            writer.writerows(
                (rec, "raw" if path.parent == raw else "cloud", *row) for row in rows
            )

    put(raw / "world_timestamps.csv", [ts], [(r["time_ns"],) for r in data["frames"]])
    put(
        raw / "gaze.csv",
        [ts, "gaze x [px]", "gaze y [px]", fix, "worn", "blink id"],
        [
            (
                r["time_ns"],
                *(r["point"] or ("", "")),
                r["fixation_id"],
                1,
                "1" if r["blink"] else "",
            )
            for r in data["samples"]
        ],
    )
    put(
        mapper / "gaze_on_face.csv",
        [ts, "gaze on face"],
        [(r["time_ns"], "true") for r in data["samples"]],
    )
    fields = [fix, "start " + ts, "end " + ts]
    fixes = [(r["fixation_id"], r["start_ns"], r["end_ns"]) for r in data["fixations"]]
    put(
        raw / "fixations.csv",
        [*fields, "duration [ms]"],
        [(*r, (r[2] - r[1]) / 1_000_000) for r in fixes],
    )
    put(
        mapper / "fixations_on_face.csv",
        [*fields, "fixation on face"],
        [(*r, "true") for r in fixes],
    )
    pixel_fields = [
        f"{name} {axis} [px]"
        for name in ("p1", "p2", "eye left", "eye right")
        for axis in "xy"
    ]
    put(
        mapper / "face_detections.csv",
        [ts, *pixel_fields],
        [
            (d["time_ns"], *d["box"], *d["eye_a"], *d["eye_b"])
            for d in data["detections"]
        ],
    )
    return raw, mapper


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    generate(parser.parse_args().folder)
