"""Reference composition for one whole recording, independent regions, no GUI."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field

from . import __version__
from .aoi_membership import Membership
from .aoi_sensitivity import compare, eye_sizes
from .dynamic_aoi import Region
from .face_geometry import NO_ADJUST, Box, Face, finite
from .face_tracking import Tracker, Tracking
from .fixation_voting import Votes, check_threshold, summarize
from .time_alignment import MS, Timeline

DEFAULT_TRACKING = Tracking()


@dataclass
class _Frame:
    time_ns: int
    section: str
    detection_ns: int | None = None
    enrichment: str = ""
    candidates: list = field(default_factory=list)
    ambiguous: bool = False
    face: Face | None = None
    status: str = "no_detection"


def _name(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Recording, section and fixation IDs must be nonempty strings")
    return value


def _frames(
    recording: dict, size: tuple[int, int], tracking: Tracking, diagnostics: Counter
):
    frames = [_Frame(f["time_ns"], _name(f["section"])) for f in recording["frames"]]
    timeline = Timeline(f.time_ns for f in frames)
    for d in recording["detections"]:
        diagnostics["detections"] += 1
        ts = d["time_ns"]
        match = timeline.nearest(ts, max_gap_ns=10 * MS)
        if not match:
            diagnostics["unmatched_detections"] += 1
            continue
        f = frames[match.index]
        cloud = d.get("enrichment", "local")
        if not cloud or (
            f.candidates and (f.detection_ns != ts or f.enrichment != cloud)
        ):
            f.ambiguous = True
        if not f.candidates:
            f.detection_ns = ts
            f.enrichment = cloud
        try:
            face = Face(d["box"], d["eye_a"], d["eye_b"])
        except (TypeError, ValueError):
            face = None
            diagnostics["invalid_landmarks"] += 1
        f.candidates.append(face)
    if (
        diagnostics["detections"]
        and diagnostics["detections"] == diagnostics["unmatched_detections"]
    ):
        raise ValueError("No detections aligned within 10 ms of a scene frame")
    tracker = Tracker(size, tracking)
    for f in frames:
        choice = tracker.select(
            f.time_ns,
            f.candidates,
            section=f.section,
            enrichment=f.enrichment,
            ambiguous=f.ambiguous,
        )
        f.face = choice.face
        f.status = choice.status
        diagnostics["frames_" + choice.status] += 1
        if len(f.candidates) > 1:
            diagnostics["multi_face_frames"] += 1
        if choice.jump:
            diagnostics["jump_frames"] += 1
        f.candidates.clear()
    return frames, timeline


def _quality(sample: dict, frame: _Frame | None, limit: int) -> str:
    if (
        type(sample.get("worn", True)) is not bool
        or type(sample.get("blink", False)) is not bool
    ):
        raise ValueError("worn and blink must be booleans")
    if not sample.get("worn", True):
        return "not_worn"
    if sample.get("blink", False):
        return "blink"
    point = sample["point"]
    if not isinstance(point, (list, tuple)) or len(point) != 2 or not finite(*point):
        return "invalid_gaze"
    if frame is None:
        return "no_frame"
    cloud = sample.get("enrichment", "local")
    if cloud is None:
        return "ambiguous_section"
    if not cloud:
        return "outside_enrichment"
    if not frame.face:
        return frame.status
    if frame.enrichment != cloud:
        return "section_mismatch"
    if abs(frame.detection_ns - sample["time_ns"]) > limit:
        return "detection_gap"
    return "valid"


def analyze(
    recording: dict,
    regions: Iterable[Region] | None = None,
    *,
    threshold: float = 0.5,
    max_gap_ms: float = 50,
    size: tuple[int, int] = (1600, 1200),
    margins: Box = NO_ADJUST,
    tracking: Tracking = DEFAULT_TRACKING,
    on_sample: Callable[[dict], None] | None = None,
) -> dict:
    """Consume a normalized recording. Optionally stream one QA row per raw sample."""
    rec = _name(recording["recording_id"])
    check_threshold(threshold)
    if (
        type(max_gap_ms) not in (int, float)
        or not math.isfinite(max_gap_ms)
        or not 0 <= max_gap_ms <= 50
    ):
        raise ValueError("max_gap_ms must be in [0, 50]")
    limit = round(max_gap_ms * MS)
    hits = Membership(eye_sizes() if regions is None else regions, margins=margins)
    diagnostics = Counter()
    frames, timeline = _frames(recording, size, tracking, diagnostics)
    events = {}
    for event in recording["fixations"]:
        key = (_name(event["section"]), _name(event["fixation_id"]))
        start, end = event["start_ns"], event["end_ns"]
        if (
            key in events
            or type(start) is not int
            or type(end) is not int
            or end <= start
        ):
            raise ValueError(
                "Duplicate fixation or invalid integer nanosecond interval"
            )
        events[key] = (start, end, Votes(hits.names))
    last = {}
    quality = Counter()
    for sample in recording["samples"]:
        ts, sec = sample["time_ns"], _name(sample["section"])
        match = timeline.nearest(ts, max_gap_ns=limit)
        if sec in last and ts <= last[sec]:
            raise ValueError("Gaze times must strictly increase per section")
        last[sec] = ts
        frame = frames[match.index] if match else None
        if frame and frame.section != sec:
            frame = None
        reason = _quality(sample, frame, limit)
        quality[reason] += 1
        flags = hits(frame.face, sample["point"]) if reason == "valid" else None
        fixation_id = sample.get("fixation_id", "")
        if not isinstance(fixation_id, str):
            raise ValueError("Use string fixation IDs. Empty string means unassigned")
        assigned = False
        if fixation_id:
            event = events.get((sec, fixation_id))
            if not event:
                diagnostics["unknown_fixation_gaze"] += 1
            elif not event[0] <= ts < event[1]:
                diagnostics["out_of_interval_gaze"] += 1
            else:
                event[2].add(flags)
                assigned = True
        if on_sample is not None:
            on_sample(
                {
                    "recording_id": rec,
                    "section_id": sec,
                    "fixation_id": fixation_id,
                    "timestamp_ns": ts,
                    "frame_index": match.index if frame else None,
                    "quality": reason,
                    "assigned": assigned,
                    "hits": flags,
                }
            )
    if not quality:
        raise ValueError("Expected at least one gaze sample")
    rows = []
    scored = []
    for (sec, fix), (start, end, votes) in sorted(
        events.items(), key=lambda item: item[1][0]
    ):
        decision = votes.decide(threshold)
        scored.append((end - start, decision))
        rows.append(
            {
                "recording_id": rec,
                "section_id": sec,
                "fixation_id": fix,
                "start_ns": start,
                "end_ns": end,
                "duration_ms": (end - start) / MS,
                **decision.fields(),
            }
        )
    summary = summarize(scored)
    sizes = (
        compare(summary, hits.regions)
        if summary and all(r.name in hits.names for r in eye_sizes())
        else []
    )
    return {
        "recording_id": rec,
        "settings": {
            "version": __version__,
            "threshold": threshold,
            "max_gap_ms": max_gap_ms,
            "detection_sync_ms": 10,
            "size": list(size),
            "margins": list(margins),
            "tracking": asdict(tracking),
            "regions": [asdict(r) for r in hits.regions],
        },
        "quality": dict(quality),
        "diagnostics": dict(diagnostics),
        "fixations": rows,
        "summary": summary,
        "eye_sizes": sizes,
    }


def configured(recording: dict, config: dict, **kwargs) -> dict:
    """Translate the public JSON settings into typed AOIs and tracker parameters."""
    options = dict(config)
    if set(options) - {
        "threshold",
        "max_gap_ms",
        "size",
        "margins",
        "tracking",
        "regions",
    }:
        raise ValueError("Unknown configuration key")
    if "regions" in options:
        options["regions"] = [Region(**r) for r in options["regions"]]
    if "tracking" in options:
        options["tracking"] = Tracking(**options["tracking"])
    return analyze(recording, **options, **kwargs)
