# aoi-sensitivity method

In ascending size order compute width and height in interocular distances. Each delta is the current count or duration minus the previous size. The smallest size has no baseline. Reject non-monotone totals and inconsistent thresholds. A larger rectangle includes hits in nested smaller rectangles, so counts across sizes are dependent.

## Scope

Descriptive sensitivity analysis only. Use one recording and the same threshold, target and valid gaze set.

[Usage](README.md) · [Executable example](example.py)
