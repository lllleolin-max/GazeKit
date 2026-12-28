"""Transform between image pixels and a moving interocular coordinate system."""

from __future__ import annotations

import math
from dataclasses import dataclass

Point = tuple[float, float]
Box = tuple[float, float, float, float]
NO_ADJUST = (0.0, 0.0, 0.0, 0.0)


def finite(*numbers: float) -> bool:
    return all(type(n) in (int, float) and math.isfinite(n) for n in numbers)


def check_margins(margins: Box) -> Box:
    a, b, c, d = margins
    if not finite(*margins) or a + b <= -1 or c + d <= -1:
        raise ValueError("Face margins must leave a positive box")
    return (a, b, c, d)


@dataclass(frozen=True)
class Face:
    """Image box (left, top, right, bottom) and two eye centers in pixels."""

    box: Box
    eye_a: Point
    eye_b: Point

    def __post_init__(self):
        left, top, right, bottom = self.box
        a, b = tuple(self.eye_a), tuple(self.eye_b)
        if len(a) != 2 or len(b) != 2 or not finite(*self.box, *a, *b):
            raise ValueError("Expected finite box and eye coordinates")
        if left >= right or top >= bottom:
            raise ValueError("Face box must have positive width and height")
        a, b = sorted((a, b))
        object.__setattr__(self, "box", tuple(self.box))
        object.__setattr__(self, "eye_a", a)
        object.__setattr__(self, "eye_b", b)
        if not math.isfinite(self.distance) or self.distance < 1e-6:
            raise ValueError("Missing or degenerate eye separation")

    @property
    def axis(self) -> Point:
        x, y = self.eye_a
        return self.eye_b[0] - x, self.eye_b[1] - y

    @property
    def distance(self) -> float:
        return math.hypot(*self.axis)

    @property
    def center(self) -> Point:
        lft, top, right, bottom = self.box
        return (lft + right) / 2, (top + bottom) / 2

    @property
    def midpoint(self) -> Point:
        dx, dy = self.axis
        return self.eye_a[0] + dx / 2, self.eye_a[1] + dy / 2

    def bounds(self, margins: Box = NO_ADJUST) -> Box:
        """Signed fractions in left, right, top, bottom order."""
        a, b, c, d = check_margins(margins)
        x, y, r, bottom = self.box
        w, h = r - x, bottom - y
        return x - w * a, y - h * c, r + w * b, bottom + h * d

    def local(self, point: Point) -> Point:
        """Image pixels to eye distances. Positive x goes right, y goes down."""
        if len(point) != 2 or not finite(*point):
            raise ValueError("Invalid image point")
        mx, my = self.midpoint
        dx, dy = self.axis
        x, y = point[0] - mx, point[1] - my
        norm = dx * dx + dy * dy
        return (x * dx + y * dy) / norm, (y * dx - x * dy) / norm

    def pixel(self, point: Point) -> Point:
        if len(point) != 2 or not finite(*point):
            raise ValueError("Invalid local point")
        x, y = self.midpoint
        dx, dy = self.axis
        u, v = point
        return x + dx * u - dy * v, y + dy * u + dx * v
