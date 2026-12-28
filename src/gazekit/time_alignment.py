"""Integer nanosecond alignment for a single recording."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable
from dataclasses import dataclass

MS = 1_000_000


def _ns(value: int) -> int:
    if type(value) is not int:
        raise TypeError("Use integer nanoseconds, never float timestamps")
    return value


@dataclass(frozen=True)
class Match:
    index: int
    time_ns: int
    gap_ns: int


class Timeline:
    """Validate once, then find a nearest frame in O(log n) per query."""

    def __init__(self, times_ns: Iterable[int]):
        self.times = tuple(_ns(t) for t in times_ns)
        if not self.times or any(
            a >= b for a, b in zip(self.times, self.times[1:], strict=False)
        ):
            raise ValueError(
                "Frame timestamps must be nonempty and strictly increasing"
            )

    def nearest(self, time_ns: int, *, max_gap_ns: int = 50 * MS) -> Match | None:
        """Choose the earlier frame on a tie. A gap exactly at the limit is valid."""
        if _ns(max_gap_ns) < 0:
            raise ValueError("max_gap_ns must be nonnegative")
        times = self.times
        i = bisect_left(times, _ns(time_ns))
        if i == len(times) or (i and time_ns - times[i - 1] <= times[i] - time_ns):
            i -= 1
        gap = abs(times[i] - time_ns)
        return Match(i, times[i], gap) if gap <= max_gap_ns else None
