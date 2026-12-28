from gazekit.dynamic_aoi import Region
from gazekit.face_geometry import Face

region = Region.eyes("eyes", 1.5)
face = Face((0, 0, 100, 100), (30, 40), (70, 40))
assert region.contains((0.75, 0))
assert region.corners(face)[0] == (20, 27.2)
print(region.corners(face))
