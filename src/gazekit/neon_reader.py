"""Read one Neon Timeseries + Face Mapper export. CSV only, no GUI or media."""

from __future__ import annotations

import csv
import math
from collections.abc import Iterator
from pathlib import Path

REC = "recording id"
SEC = "section id"
TS = "timestamp [ns]"
FIX = "fixation id"


def rows(path: Path, required: tuple[str, ...]) -> Iterator[dict[str, str]]:
    """Read a table without converting timestamps, IDs or leading zeros to floats."""
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        names = reader.fieldnames or []
        missing = set(required) - set(names)
        if missing or len(set(names)) != len(names):
            raise ValueError(
                f"{path.name}: missing {sorted(missing)} or duplicated columns"
            )
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: malformed row {reader.line_num}")
            yield row


def _id(raw: str) -> str:
    value = raw.strip()
    whole, dot, tail = value.partition(".")
    if dot and whole.isdigit() and tail and not tail.strip("0"):
        return whole
    return value


def _point(row: dict, name: str) -> tuple[float, float] | None:
    try:
        x, y = (float(row[f"{name} {axis} [px]"]) for axis in "xy")
    except (TypeError, ValueError):
        return None
    return (x, y) if math.isfinite(x) and math.isfinite(y) else None


def _worn(raw: str) -> bool:
    if raw.strip().lower() == "true":
        return True
    try:
        return float(raw) == 1
    except ValueError:
        return False


def _raw(folder: Path, name: str, rec: str, fields: tuple[str, ...]):
    for row in rows(folder / name, (REC, SEC, *fields)):
        if row[REC] != rec or not row[SEC].strip():
            raise ValueError(f"{name}: recording mismatch or missing raw section")
        yield row


def _gaze(folder: Path, rec: str, coverage: dict) -> Iterator[dict]:
    fields = (TS, FIX, "gaze x [px]", "gaze y [px]", "worn", "blink id")
    matched = False
    for row in _raw(folder, "gaze.csv", rec, fields):
        ts = int(row[TS])
        matched |= ts in coverage
        yield {
            "time_ns": ts,
            "section": row[SEC],
            "fixation_id": _id(row[FIX]),
            "point": _point(row, "gaze"),
            "worn": _worn(row["worn"]),
            "blink": bool(row["blink id"].strip()),
            "enrichment": coverage.get(ts, ""),
        }
    if not matched:
        raise ValueError("No raw gaze timestamps matched the enrichment")


def load(raw: str | Path, mapper: str | Path) -> dict:
    """Return normalized data with a one-pass gaze iterator. Use original filenames."""
    raw, mapper = Path(raw), Path(mapper)
    frames = []
    rec = ""
    for row in rows(raw / "world_timestamps.csv", (REC, SEC, TS)):
        rec = rec or row[REC]
        if not rec.strip() or row[REC] != rec or not row[SEC].strip():
            raise ValueError("Expect one recording and nonempty sections")
        frames.append({"time_ns": int(row[TS]), "section": row[SEC]})
    if not frames:
        raise ValueError("No scene frames")
    fixes = [
        {
            "fixation_id": _id(r[FIX]),
            "section": r[SEC],
            "start_ns": int(r["start " + TS]),
            "end_ns": int(r["end " + TS]),
        }
        for r in _raw(raw, "fixations.csv", rec, (FIX, "start " + TS, "end " + TS))
    ]
    coverage = {}
    for r in rows(mapper / "gaze_on_face.csv", (REC, SEC, TS)):
        if r[REC] != rec:
            continue
        ts = int(r[TS])
        coverage[ts] = r[SEC] if coverage.get(ts, r[SEC]) == r[SEC] else None
    if not coverage:
        raise ValueError("No gaze enrichment for this recording")
    path = mapper / "face_detections.csv"
    if not path.exists():
        path = mapper / "face_positions.csv"
    fields = tuple(
        f"{part} {axis} [px]"
        for part in ("p1", "p2", "eye left", "eye right")
        for axis in "xy"
    )
    detections = []
    other = False
    for r in rows(path, (REC, SEC, TS, *fields)):
        if r[REC] != rec:
            other = True
            continue
        p, q = _point(r, "p1"), _point(r, "p2")
        detections.append(
            {
                "time_ns": int(r[TS]),
                "enrichment": r[SEC],
                "box": (*p, *q) if p and q else None,
                "eye_a": _point(r, "eye left"),
                "eye_b": _point(r, "eye right"),
            }
        )
    if other and not detections:
        raise ValueError("No face detections for this recording")
    return {
        "recording_id": rec,
        "frames": frames,
        "fixations": fixes,
        "detections": detections,
        "samples": _gaze(raw, rec, coverage),
    }
