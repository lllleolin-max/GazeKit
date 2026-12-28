# participant-organizer

Pair recording exports and plan participant folders without moving files.

Build input tuples from verified metadata. Pair by recording ID regardless of file order. Inspect the plan before deciding how to store or process the files.

## Interface

- Import from `gazekit.participant_organizer`.
- Public names include `participant_number`, `plan`, `Pair`.
- Inputs include raw triples (recording_id, participant label, path) · mapper pairs (recording_id, path) · destination root.
- Returns ordered Pair objects with proposed destinations.

One recording per participant. The caller supplies verified recording IDs. The planner neither reads archives nor copies data.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_participant_organizer.py).

```sh
python components/participant-organizer/example.py
python -m unittest discover -s tests -p "test_participant_organizer.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/participant_organizer.py)
