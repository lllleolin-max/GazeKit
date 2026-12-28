# dynamic-aoi method

The origin is the midpoint of the eye centers. Positive axes go right and down in the rotated face frame. Each boundary includes an absolute tolerance of 1e−9 eye distances. Corners go clockwise from local top left. Preset width, above and below values are (1.3, 0.26, 0.22), (1.5, 0.32, 0.28), (1.8, 0.38, 0.34) and (2.0, 0.44, 0.40). These are calibration starting points. If all three conventional size names are present they must nest strictly.

## Scope

Projection does not clip to the face. Use aoi-membership before assigning gaze labels.

[Usage](README.md) · [Executable example](example.py)
