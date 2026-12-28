"""Rectangles defined in a face's moving coordinate system."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from .face_geometry import Face, Point, finite

# width in eye distances -> (above, below). These are calibration starting points.
PRESETS = {1.3: (0.26, 0.22), 1.5: (0.32, 0.28), 1.8: (0.38, 0.34), 2.0: (0.44, 0.40)}


@dataclass(frozen=True)
class Region:
    name: str
    x1: float
    y1: float
    x2: float
    y2: float

    def __post_init__(self):
        if (
            not isinstance(self.name, str)
            or not self.name.isidentifier()
            or self.name.startswith("_")
            or len(self.name) > 32
        ):
            raise ValueError(
                "Use an identifier of up to 32 characters for the AOI name"
            )
        if (
            not finite(self.x1, self.y1, self.x2, self.y2)
            or self.x1 >= self.x2
            or self.y1 >= self.y2
        ):
            raise ValueError("Expected finite left < right and top < bottom")

    @classmethod
    def eyes(cls, name: str = "eye", width: float = 1.5) -> Region:
        if width not in PRESETS:
            raise ValueError("Choose a preset width or construct a custom Region")
        top, bottom = PRESETS[width]
        return cls(name, -width / 2, -top, width / 2, bottom)

    def corners(self, face: Face) -> tuple[Point, ...]:
        """Unclipped corners in pixel coordinates, clockwise from local top left."""
        return tuple(
            face.pixel(point)
            for point in (
                (self.x1, self.y1),
                (self.x2, self.y1),
                (self.x2, self.y2),
                (self.x1, self.y2),
            )
        )

    def contains(self, local: Point) -> bool:
        x, y = local
        eps = 1e-9
        return (
            self.x1 - eps <= x <= self.x2 + eps and self.y1 - eps <= y <= self.y2 + eps
        )


def validate_regions(regions: Iterable[Region]) -> tuple[Region, ...]:
    """Check output collisions and the optional nested three-size convention."""
    regions = tuple(regions)
    if not regions:
        raise ValueError("Provide at least one AOI")
    reserved = set(
        "face nonface other_face face_count nonface_count face_ratio nonface_ratio gaze_count valid_gaze_count valid_ratio aoi_label threshold quality duration_ms start_ns end_ns timestamp_ns fixation_id section_id recording_id participant_number frame_index".split()
    )
    for region in regions:
        name = region.name.casefold()
        fields = {name, name + "_count", name + "_ratio"}
        if reserved & fields:
            raise ValueError(f"Conflicting AOI name: {region.name}")
        reserved.update(fields)
    named = {r.name: r for r in regions}
    trio = ("eye_small", "eye_medium", "eye_large")
    if all(k in named for k in trio):
        for key, next_key in zip(trio, trio[1:], strict=False):
            a, b = named[key], named[next_key]
            if not (
                b.x1 <= a.x1
                and b.y1 <= a.y1
                and b.x2 >= a.x2
                and b.y2 >= a.y2
                and (b.x1, b.y1, b.x2, b.y2) != (a.x1, a.y1, a.x2, a.y2)
            ):
                raise ValueError("The three eye sizes must be strictly nested")
    return regions
