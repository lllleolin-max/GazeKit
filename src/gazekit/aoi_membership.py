"""Non-exclusive sample hits clipped to a shared face box."""

from __future__ import annotations

from collections.abc import Iterable

from .dynamic_aoi import Region, validate_regions
from .face_geometry import NO_ADJUST, Box, Face, Point, check_margins


class Membership:
    """Reuse this object for all frames with the same AOI definitions."""

    def __init__(self, regions: Iterable[Region], *, margins: Box = NO_ADJUST):
        self.regions = validate_regions(regions)
        self.names = tuple(r.name for r in self.regions)
        self.margins = check_margins(margins)

    def __call__(self, face: Face | None, gaze: Point | None) -> dict[str, bool] | None:
        """None is missing. A valid point outside the face is an explicit nonface."""
        if face is None or gaze is None:
            return None
        left, top, right, bottom = face.bounds(self.margins)
        local = face.local(gaze)
        inside = left <= gaze[0] <= right and top <= gaze[1] <= bottom
        hits = {"face": inside, "nonface": not inside}
        for region in self.regions:
            hits[region.name] = inside and region.contains(local)
        return hits
