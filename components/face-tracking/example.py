from gazekit.face_geometry import Face
from gazekit.face_tracking import Tracker

tracker = Tracker((100, 100))
face = Face((0, 0, 100, 100), (30, 40), (70, 40))
assert tracker.select(0, [None, face]).index == 1
assert tracker.select(30_000_000, []).face is None
print(tracker.select(60_000_000, [face]).status)
