# fixation-voting

Score existing fixations from independent hits and summarize durations.

Create one Votes per (recording, raw section, fixation ID). Within the original half-open interval add each sample, including invalid samples as None. Call decide repeatedly for threshold sweeps. Pass pairs of duration_ns and Decision to summarize.

## Interface

- Import from `gazekit.fixation_voting`.
- Public names include `Votes`, `Decision`, `summarize`.
- Inputs include region names · one mapping of booleans or None per assigned sample · threshold in (0,1] · positive integer fixation duration in ns for summary.
- Returns Decision with label, flags, counts and ratios · one duration summary row per label.

Uses existing event IDs and whole fixation duration. It does not detect fixations or integrate dwell from gaze intervals.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_fixation_voting.py).

```sh
python components/fixation-voting/example.py
python -m unittest discover -s tests -p "test_fixation_voting.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/fixation_voting.py)
