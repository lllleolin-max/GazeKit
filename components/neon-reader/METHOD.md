# neon-reader method

Read UTF-8 with optional BOM. Keep IDs as strings and timestamps as integer nanoseconds. Normalize digit-only fixation IDs with a trailing decimal zero fraction, preserving leading zeros. Use raw section IDs for fixation joins. Determine enrichment coverage by recording ID and exact timestamp. Conflicting cloud sections are ambiguous. The vendor's on-face flag is not the local classification. Non-finite points become missing. The adapter holds coverage, detections, frames and fixation metadata in memory while streaming raw gaze.

## Scope

Use original unpacked filenames. This adapter does not parse scene video, detect faces or reproduce cloud agreement tables.

[Usage](README.md) · [Executable example](example.py)
