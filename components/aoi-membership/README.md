# aoi-membership

Classify a valid gaze into zero or more face-clipped regions.

Build Membership once per region set and call it on each frame and point. Pass the resulting mapping or None directly to Votes.add. Use margins only to adjust the shared face clip.

## Interface

- Import from `gazekit.aoi_membership`.
- Public names include `Membership`.
- Inputs include validated regions · Face or None · gaze (x,y) in scene pixels or None.
- Returns boolean mapping containing face, nonface and each region, or None.

Pre-filter blinks and invalid gaze. Pass None for a missing face or point.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_aoi_membership.py).

```sh
python components/aoi-membership/example.py
python -m unittest discover -s tests -p "test_aoi_membership.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/aoi_membership.py)
