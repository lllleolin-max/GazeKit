# aoi-sensitivity

Compare nested eye regions on the same recording.

Use eye_sizes to create a 1.3, 1.5, 1.8 trio or pass your own strictly nested trio with the same names. Supply one summary from fixation-voting to compare.

## Interface

- Import from `gazekit.aoi_sensitivity`.
- Public names include `eye_sizes`, `compare`.
- Inputs include summary rows keyed by aoi_label · three nested regions named eye_small, eye_medium and eye_large.
- Returns size rows with width_ipd, height_ipd, added_count and added_duration_ms.

Descriptive sensitivity analysis only. Use one recording and the same threshold, target and valid gaze set.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_aoi_sensitivity.py).

```sh
python components/aoi-sensitivity/example.py
python -m unittest discover -s tests -p "test_aoi_sensitivity.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/aoi_sensitivity.py)
