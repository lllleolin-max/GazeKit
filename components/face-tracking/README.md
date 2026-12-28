# face-tracking

Select one short-term geometric face track among frame candidates.

Create a new Tracker per recording. Pass every frame, including empty and ambiguous frames. Supply the actual scene width and height when available. Empty frames never inherit the last face.

## Interface

- Import from `gazekit.face_tracking`.
- Public names include `Tracker`, `Tracking`, `Selection`.
- Inputs include scene size in pixels · strictly increasing integer frame times in ns · ordered Face candidates or None · optional event and section IDs.
- Returns Selection(status, face, index, jump).

No identity recognition. The selected person can switch, especially after resets. Review multi-face frames.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_face_tracking.py).

```sh
python components/face-tracking/example.py
python -m unittest discover -s tests -p "test_face_tracking.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/face_tracking.py)
