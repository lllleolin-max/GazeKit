# time-alignment method

Binary search finds the insertion point. Choose the closer neighbor or the earlier one in a tie. The gap is absolute. Timestamps are checked as integers to retain individual nanoseconds at Unix epoch scale. Empty, duplicate and unordered frame lists are rejected. The closest frame can be the first or last frame even if the query lies outside the recorded frame range. Reject it if the gap exceeds the limit. Validation costs O(n) once, each query O(log n).

## Scope

A Timeline has no knowledge of raw sections, events or recording IDs. Check those after matching.

[Usage](README.md) · [Executable example](example.py)
