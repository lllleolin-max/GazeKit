# fixation-voting method

Use valid samples as denominator for all regions. A tie between face and nonface goes to face. The winning share must be at least the configured threshold, default 0.5. Regions can only win alongside face. If neither side passes, label below_threshold and leave face flags undefined with region hits false. With no valid samples every flag is undefined. Distinguish no_samples and no_valid_gaze. A facial fixation with no region hit counts as other_face. Sum each fixation's full duration once per matching label. The denominator for duration_ratio is all classified duration. For face_duration_ratio it is facial duration. Undefined ratios remain null. Overlapping region durations must never be added to estimate total face time.

## Scope

Uses existing event IDs and whole fixation duration. It does not detect fixations or integrate dwell from gaze intervals.

[Usage](README.md) · [Executable example](example.py)
