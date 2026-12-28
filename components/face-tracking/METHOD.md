# face-tracking method

Minimize normalized distance to the default scene anchor (0.50, 0.45) plus a frontal-shape heuristic. With a previous face add center displacement in eye distances and 0.7 times absolute log eye-distance ratio. The first tied candidate wins. Warn above 1.5 eye distances or 30% scale change. Reject above twice the scale limit or twice the displacement limit per nominal 30 Hz interval, capped at four intervals. Reset after a gap over 200 ms or a change of event, raw section or populated enrichment section.

## Scope

No identity recognition. The selected person can switch, especially after resets. Review multi-face frames.

[Usage](README.md) · [Executable example](example.py)
