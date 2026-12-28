from gazekit.time_alignment import Timeline

t = 1_800_000_000_000_000_001
frames = Timeline([t, t + 10])
m = frames.nearest(t + 5, max_gap_ns=5)
assert m.index == 0 and m.gap_ns == 5
assert frames.nearest(t + 16, max_gap_ns=5) is None
print(m)
