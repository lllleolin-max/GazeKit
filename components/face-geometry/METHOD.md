# face-geometry method

Sort eyes by image x then y. For midpoint m and eye vector (a,b), local right and down basis vectors are (a,b) and (−b,a). For offset (x,y) from m, local coordinates are (ax+by, ay−bx) divided by a²+b². One unit is an interocular distance. In the inverse transform add the scaled basis vectors to m. Face margins are signed fractions [left, right, top, bottom] of box width or height. This differs from the box coordinate order. Positive fractions expand the box.

## Scope

Requires two distinct visible eye centers. The axes describe the image plane, not anatomical left/right or 3D head pose.

[Usage](README.md) · [Executable example](example.py)
