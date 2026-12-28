"""Assemble five modules. One synthetic fixation and a face moving across frames."""

from gazekit.aoi_membership import Membership
from gazekit.dynamic_aoi import Region
from gazekit.face_geometry import Face
from gazekit.fixation_voting import Votes, summarize
from gazekit.time_alignment import MS, Timeline


def run():
    times = [0, 30 * MS, 60 * MS, 90 * MS]
    frames = Timeline(times)
    faces = [
        Face((i, 0, i + 100, 100), (i + 30, 40), (i + 70, 40)) for i in (0, 10, 20, 30)
    ]
    inside = Membership([Region.eyes("narrow", 1.3), Region.eyes("wide", 1.8)])
    votes = Votes(inside.names)
    # The caller has already filtered by section and [0 ms, 120 ms) fixation ID.
    for time_ns, point in [
        (0, (50, 40)),
        (31 * MS, (60, 40)),
        (62 * MS, (102, 40)),
        (90 * MS, None),
    ]:
        match = frames.nearest(time_ns, max_gap_ns=15 * MS)
        votes.add(inside(faces[match.index], point) if match else None)
    decision = votes.decide(0.5)
    assert (decision.total, decision.valid) == (4, 3)
    assert decision.flags["narrow"] and decision.flags["wide"]
    assert not votes.decide(0.8).flags["narrow"]
    assert votes.decide(0.8).flags["wide"]
    totals = summarize([(120 * MS, decision)])
    assert totals[0]["duration_ms"] == 120
    return decision.fields(), totals


if __name__ == "__main__":
    print(run())
