from gazekit.aoi_membership import Membership
from gazekit.dynamic_aoi import Region
from gazekit.face_geometry import Face

hit = Membership([Region.eyes("narrow", 1.3), Region.eyes("wide", 1.8)])
face = Face((0, 0, 100, 100), (30, 40), (70, 40))
flags = hit(face, (50, 40))
assert flags["narrow"] and flags["wide"]
assert hit(None, (50, 40)) is None
print(flags)
