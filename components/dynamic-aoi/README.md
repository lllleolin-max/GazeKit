# dynamic-aoi

Create and project moving rectangles relative to the eyes.

Use Region.eyes for a built-in width or Region(name, x1, y1, x2, y2) for an arbitrary rectangle. Validate a set before use. Names must be distinct case-insensitively and avoid generated column names.

## Interface

- Import from `gazekit.dynamic_aoi`.
- Public names include `Region`, `validate_regions`.
- Inputs include AOI name and signed bounds in interocular distances · Face for projection.
- Returns Region with local contains() and pixel corners().

Projection does not clip to the face. Use aoi-membership before assigning gaze labels.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_dynamic_aoi.py).

```sh
python components/dynamic-aoi/example.py
python -m unittest discover -s tests -p "test_dynamic_aoi.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/dynamic_aoi.py)
