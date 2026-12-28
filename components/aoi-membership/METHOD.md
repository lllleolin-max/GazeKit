# aoi-membership method

The axis-aligned face box includes its edges. Each local rectangle is intersected with that box. A valid point receives exactly one of face and nonface and may receive several region hits. The sum of region flags can exceed one. The independent rule differs from a priority classifier in which an eye region extends beyond the face. No observation produces None and contributes no valid vote.

## Scope

Pre-filter blinks and invalid gaze. Pass None for a missing face or point.

[Usage](README.md) · [Executable example](example.py)
