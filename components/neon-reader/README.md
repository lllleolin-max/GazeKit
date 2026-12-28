# neon-reader

Read native Neon Timeseries and Face Mapper CSV exports.

Call load(raw, mapper) and consume samples once. In the complete toolkit pass the returned mapping directly to analyze. For a second run reopen the input. The example exercises the standalone table reader.

## Interface

- Import from `gazekit.neon_reader`.
- Public names include `load`, `rows`.
- Inputs include raw directory with world_timestamps.csv, gaze.csv, fixations.csv · mapper directory with gaze_on_face.csv and face_detections.csv or face_positions.csv.
- Returns normalized recording dict with a one-pass samples iterator.

Use original unpacked filenames. This adapter does not parse scene video, detect faces or reproduce cloud agreement tables.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_neon_reader.py).

```sh
python components/neon-reader/example.py
python -m unittest discover -s tests -p "test_neon_reader.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/neon_reader.py)
