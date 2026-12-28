# face-geometry

Transform scene pixels into face-relative coordinates and back.

Create a Face for each observed frame. Use local for analysis, pixel for overlays and bounds for a shared adjustable face clip. The constructor rejects degenerate boxes and eye separations below 0.000001 px.

## Interface

- Import from `gazekit.face_geometry`.
- Public names include `Face`.
- Inputs include box in pixels [left, top, right, bottom] · two eye centers in pixels.
- Returns Face, distance, center, midpoint, local coordinates, pixel coordinates.

Requires two distinct visible eye centers. The axes describe the image plane, not anatomical left/right or 3D head pose.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_face_geometry.py).

```sh
python components/face-geometry/example.py
python -m unittest discover -s tests -p "test_face_geometry.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/face_geometry.py)
