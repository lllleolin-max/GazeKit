# participant-organizer method

Accept Participant or Participants followed by optional spaces, hyphens or underscores and ASCII digits. Treat the digit string as the ID. Sort numerically with the string as a secondary key. Reject empty or repeated recording keys, missing partners, repeated participant strings and existing destinations. The plan is read-only and does not reserve destinations.

## Scope

One recording per participant. The caller supplies verified recording IDs. The planner neither reads archives nor copies data.

[Usage](README.md) · [Executable example](example.py)
