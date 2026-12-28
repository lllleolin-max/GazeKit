# time-alignment

Match a gaze or detection timestamp to one scene frame.

Call Timeline once per recording. Reuse nearest for each query. For matching detections in the reference pipeline use 10 ms. For raw gaze the default is 50 ms. Both limits are inclusive.

## Interface

- Import from `gazekit.time_alignment`.
- Public names include `Timeline`, `Match`.
- Inputs include strictly increasing frame times in ns · query timestamp in ns · inclusive maximum gap in ns.
- Returns Match(index, time_ns, gap_ns) or None.

A Timeline has no knowledge of raw sections, events or recording IDs. Check those after matching.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_time_alignment.py).

```sh
python components/time-alignment/example.py
python -m unittest discover -s tests -p "test_time_alignment.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/time_alignment.py)
