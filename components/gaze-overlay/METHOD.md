# gaze-overlay method

Render the face rectangle in blue, local AOI outlines in cyclic colors and the gaze center as a red dot. Pass projected corners from dynamic-aoi. Outlines are unclipped and may extend beyond the valid face. Inputs must be in the same pixel space. The preview uses the source average frame rate or 30 Hz. Never measure timing or membership from the rendered video.

## Scope

Visual QA only. The video does not preserve variable frame timing. No automatic gaze-to-frame selection.

[Usage](README.md) · [Executable example](example.py)
