"""Use the timeline alone with changing on-screen word boxes, without faces."""

from gazekit.time_alignment import MS, Timeline


def run():
    timeline = Timeline([0, 20 * MS, 40 * MS])
    # In this example the task displays one word per frame at a known position.
    boxes = [(0, 0, 40, 20), (40, 0, 80, 20), (80, 0, 120, 20)]
    results = []
    for sample_ns, x, y in [
        (10 * MS, 5, 8),
        (24 * MS, 10, 8),
        (45 * MS, 85, 8),
        (80 * MS, 85, 8),
    ]:
        match = timeline.nearest(sample_ns, max_gap_ns=10 * MS)
        if match is None:
            results.append(None)
            continue
        left, top, right, bottom = boxes[match.index]
        results.append(left <= x < right and top <= y < bottom)
    assert results == [True, False, True, None]
    return results


if __name__ == "__main__":
    print(run())
