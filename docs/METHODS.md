# One recording from input to summary

The [reference analysis](../src/gazekit/analysis.py) implements independent face-clipped AOIs over a whole recording. It accepts a mapping in Python or a [normalized JSON document](../examples/synthetic.json). [Custom settings](../examples/custom.json) may override the defaults. The CLI writes results only to a new directory.

## Input contract

For an adapter, validate the [recording schema](../schemas/recording.schema.json) and [configuration schema](../schemas/config.schema.json) first. With the developer extra installed, run `python tools/validate_inputs.py examples/synthetic.json --config examples/custom.json`. This checks keys and types and performs one in-memory analysis. The core CLI can run without a JSON Schema library.

Use one recording per call. All coordinate pairs are scene pixels ordered x then y, with origin at top left. All timestamps share one clock. Use integers in nanoseconds. Avoid tools that convert JSON numbers to floating point before parsing timestamps. JavaScript integrations need a lossless integer parser for large values.

| Field | Contents |
|---|---|
| `recording_id` | Nonempty string |
| `frames[]` | One row per scene frame with `time_ns` and raw `section`. Times strictly increase across the recording. |
| `detections[]` | One row per candidate with `time_ns`, `box` as [left, top, right, bottom], and two eye centers `eye_a`, `eye_b`. Omit rows for missing detections. Optional `enrichment` identifies the mapper section. |
| `samples[]` | Each row has `time_ns`, raw `section`, `point` as [x,y] or null, optional string `fixation_id`, boolean `worn` (default true) and `blink` (default false). Times strictly increase per raw section. Empty fixation ID means unassigned. |
| `fixations[]` | One row per existing event with string `fixation_id`, raw `section`, integer `start_ns` and `end_ns`. IDs are unique within each raw section. |

Without a cloud export, omit `enrichment` on both detections and samples. Both then use the local section sentinel. With enrichment, use a matching string on both. An empty string on a sample means outside coverage and null means an ambiguous section. A raw section and an enrichment section are separate identifiers. No sampler should use visual gaze position to select the target face.

### Native CSV adapter

Use unmodified filenames in two separate directories. For a generated example run `python examples/make_neon.py runs/input`. CSVs use UTF-8, with an optional byte order mark. The common fields are `recording id`, `section id`, and, except for fixations, `timestamp [ns]`.

| Input | Additional required columns |
|---|---|
| raw/world_timestamps.csv | Common fields only |
| raw/gaze.csv | gaze x [px], gaze y [px], fixation id, worn, blink id |
| raw/fixations.csv | fixation id, start timestamp [ns], end timestamp [ns] |
| mapper/face_detections.csv or face_positions.csv | x and y in px for p1, p2, eye left and eye right, e.g. `eye left x [px]` |
| mapper/gaze_on_face.csv | Common fields only, used for coverage |

The loader streams sample rows once. Other tables are held in memory. A new load is required for another pass. Set the scene size explicitly for recordings that differ from the default. This adapter does not inspect the video to infer dimensions.

## Settings

| Setting | Default | Meaning |
|---|---|---|
| `threshold` | 0.5 | Inclusive required share of valid samples, in (0,1] |
| `max_gap_ms` | 50 | Inclusive scene and detection tolerances for a gaze sample, in [0,50] ms |
| `size` | [1600,1200] | Scene width and height in pixels for candidate selection |
| `margins` | [0,0,0,0] | Signed left, right, top, bottom adjustment, relative to face width or height |
| `regions` | Three nested eye boxes | Nonempty list of objects with name, x1, y1, x2, y2 in eye distances |
| `tracking` | [Tracking defaults](../components/face-tracking/METHOD.md) | Optional center_x, center_y, jump_distance, jump_scale and reset_ms |

A local AOI origin is the midpoint of the eye centers. Positive x goes right along the eye axis, positive y goes down perpendicular to that axis. One interocular distance is the unit. Define left < right and top < bottom. The clip is always the adjusted face box. The conventional names eye_small, eye_medium and eye_large together enable the sensitivity table and require strict nesting.

## Processing order

1. Map each detection to the globally nearest frame once. At equal distances, choose the earlier frame. Ignore detection gaps above 10 ms. Two different detection times or enrichment sections assigned to one frame make it ambiguous.
2. Select a face by geometry only. Keep empty frames empty. Check the [tracking heuristic](../components/face-tracking/METHOD.md) and inspect multi-person segments before using the output.
3. Independently find the nearest scene frame per gaze. Reject a mismatched raw section or excessive gap without searching for a substitute. Quality precedence is not worn, blink, invalid gaze, no frame, invalid coverage, missing or rejected face, enrichment mismatch, excessive detection gap, then valid.
4. Compute each region hit separately. For each known fixation ID, count only samples in the matching raw section with start_ns ≤ time_ns < end_ns. Retain missing observations in gaze_count and exclude them from valid_gaze_count.
5. Compare face and nonface votes. A tie favors face. If the winning proportion is below threshold, neither face nor nonface wins. A named region wins only if face wins and that region reaches the threshold using **all valid samples** as denominator. See [voting details](../components/fixation-voting/METHOD.md).
6. Compute fixation duration as (end_ns − start_ns) / 1,000,000 ms. Assign the whole duration once to each winning AOI. Include each classified fixation once in the denominator for duration_ratio. The sum of overlapping AOI durations can exceed the face duration. Never infer continuous dwell time from this total.

## Read the outputs

- `config.json` stores the full set of replayable parameters. Pass it back with `--config` on the same version to reuse them.

- `samples.jsonl` contains one row per input sample. A null hits field means unusable gaze. A false assigned flag means the sample did not enter a fixation accumulator.
- `result.json` records the effective settings, quality counts, tracking diagnostics, per-fixation fields, duration summaries and nested eye-size comparisons. `no_samples` and `no_valid_gaze` are distinct. An undefined flag is null and a valid negative flag is 0.
- CSV tables are written only for nonempty results. Treat external identifiers as text. For spreadsheet use prefer `--excel` to preserve timestamps and IDs. The workbook includes AOI boundaries. Keep result.json with it to retain all settings.

The open modules target the numerical methods. The original desktop interface, profile library, event-window analyses, automatic file moves, per-identity tracking and cloud agreement reporting are outside this release.
