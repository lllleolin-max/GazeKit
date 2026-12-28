from gazekit.face_geometry import Face

face = Face((0, 0, 100, 100), (70, 40), (30, 40))
assert face.local((50, 60)) == (0, 0.5)
assert face.pixel((0, 0.5)) == (50, 60)
print(face.distance)
