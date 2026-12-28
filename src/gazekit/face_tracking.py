"""Short-term geometric face selection. No recognition or biometric identity."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from .face_geometry import Face, finite


@dataclass(frozen=True)
class Tracking:
    center_x: float = 0.50
    center_y: float = 0.45
    jump_distance: float = 1.5
    jump_scale: float = 0.30
    reset_ms: float = 200

    def __post_init__(self):
        if not finite(
            self.center_x,
            self.center_y,
            self.jump_distance,
            self.jump_scale,
            self.reset_ms,
        ) or not (
            0 <= self.center_x <= 1
            and 0 <= self.center_y <= 1
            and min(self.jump_distance, self.jump_scale, self.reset_ms) > 0
        ):
            raise ValueError("Invalid tracking settings")


@dataclass(frozen=True)
class Selection:
    status: str
    face: Face | None = None
    index: int | None = None
    jump: str = ""


class Tracker:
    """One tracker per recording. Feed every frame in chronological order."""

    def __init__(self, size: tuple[int, int], tuning: Tracking = Tracking()):
        if len(size) != 2 or not finite(*size) or min(size) <= 0:
            raise ValueError("Require positive scene width and height")
        self.size = size
        self.tuning = tuning
        self._previous = None
        self._time = None

    def _score(self, face: Face, last: Face | None) -> float:
        x, y = face.center
        w, h = self.size
        left, top, right, bottom = face.box
        location = math.hypot(
            x / w - self.tuning.center_x, y / h - self.tuning.center_y
        )
        frontal = abs(face.distance / (right - left) - 0.45) + 0.20 * abs(
            (right - left) / (bottom - top) - 0.78
        )
        score = location + 0.65 * frontal
        if last:
            score += math.dist(face.center, last.center) / last.distance
            score += 0.7 * abs(math.log(face.distance / last.distance))
        return score

    def select(
        self,
        time_ns: int,
        candidates: Sequence[Face | None],
        *,
        section: str = "",
        event: str = "",
        enrichment: str = "",
        ambiguous: bool = False,
    ) -> Selection:
        if type(time_ns) is not int or (
            self._time is not None and time_ns <= self._time
        ):
            raise ValueError("Supply strictly increasing integer frame times")
        self._time = time_ns
        tuning = self.tuning
        last = None
        if self._previous:
            ts, sec, task, cloud, previous = self._previous
            if (
                section != sec
                or event != task
                or time_ns - ts > tuning.reset_ms * 1_000_000
                or (enrichment and enrichment != cloud)
            ):
                self._previous = None
            else:
                last = previous
        if ambiguous:
            return Selection("ambiguous_detection")
        if not candidates:
            return Selection("no_detection")
        valid = [(i, f) for i, f in enumerate(candidates) if f is not None]
        if not valid:
            return Selection("invalid_landmarks")
        index, face = min(valid, key=lambda p: self._score(p[1], last))
        reasons = []
        if last is not None:
            movement = math.dist(face.center, last.center) / last.distance
            change = abs(face.distance / last.distance - 1)
            if movement > tuning.jump_distance:
                reasons.append("center")
            if change > tuning.jump_scale:
                reasons.append("ipd")
            intervals = min(4, max(1, (time_ns - ts) * 30 / 1_000_000_000))
            if (
                movement > 2 * tuning.jump_distance * intervals
                or change > 2 * tuning.jump_scale
            ):
                return Selection("jump_rejected", jump="+".join(reasons))
        self._previous = (time_ns, section, event, enrichment, face)
        return Selection("tracked", face, index, "+".join(reasons))
