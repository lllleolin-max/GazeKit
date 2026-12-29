# Research methods and reproducibility

Use this guide to build the application and produce a short methods note the researcher can verify. Do the work from available evidence. Do not turn the list into an intake form. Adapt it to the study. An unrelated UI fix needs only a note on what stayed unchanged and the checks performed.

## Before measuring

Use [the clarification and review workflow](review.md). Ask the researcher directly about unanswered choices that affect the result. For example, “For each participant and trial, are we counting the first time the gaze enters the word or adding all visits?” Follow up with a concrete example if ambiguity remains. For planning, mark illustrative settings provisional. Use the prespecified approach for confirmatory results. After inspecting outcomes, label new choices exploratory and preserve the original and changed analyses separately. Never tune parameters to obtain a desired effect.

Report verified details when available. Label unknowns rather than inventing values. [Dunn et al., 2024, Minimal reporting guideline for research involving eye tracking (2023 edition)](https://doi.org/10.3758/s13428-023-02187-1) is a reporting reference. The following synthesis adds GazeKit-specific reproducibility practices. It is neither a certification nor a universal choice of algorithm or cutoff.

- **Acquisition.** Record tracker make/model, software and firmware where known, tracked eye(s), measurement method, nominal and effective sampling rates, recording environment, participant setup, head movement constraints, calibration, validation and drift checks. Distinguish measured accuracy or precision from vendor specifications. For screen studies include viewing distance, resolution, display dimensions, scaling and timing. For mobile scenes include scene-camera resolution, frame clock and motion assumptions. For pupil size consider units, luminance, baseline and blink handling.
- **Alignment.** Name clocks, synchronization evidence, offsets, units, coordinate origins, transformations and tolerance. Retain integer nanoseconds and string IDs when using GazeKit. Guard section and trial boundaries. A time near a frame is not proof of synchronized devices.
- **Screen changes.** Distinguish sampled frames from a log of stimulus changes. For a change at 100 ms, a gaze at 99 ms belongs to the previous display state, even if the nearest timestamp is 100 ms. Use the known active interval [onset, next onset) with an explicit trial end. Never look ahead to a future word. Use nearest-frame matching only when appropriate to the recorded frame clock.
- **Events.** Distinguish raw samples, vendor events and newly detected events. Record filter, interpolation and gap limits, event algorithm or source, thresholds and versions. Define trial windows and event clipping. Do not infer missing samples from a row count alone.
- **Regions and measures.** Record units, geometric anchors, edges, overlap, occlusion, moving targets and tracking loss. State exactly which observations count, the denominator, equality and tie rules, time integration and treatment of unclassified data. If 2 of 4 valid points hit and 1 additional point is missing, the valid-point share is 50% and the all-point share is 40%. At an inclusive 50% cutoff these differ. Never add overlapping duration totals to recover a parent duration.
- **Quality and inference.** Distinguish invalid rows from gaps in acquisition, a true zero from missing data and a non-hit from no observable target. Report reasons and retained samples, events, trials and people where available. Preserve within-person clustering and units of inference. State contrasts, uncertainty, exclusions, sensitivity and multiple-comparison choices when relevant. Do not treat each gaze point as an independent participant.
- **Governance and attribution.** Respect consent, local research approvals, data-use limits and third-party rights. Keep identifiers, videos, gaze traces and derived results under project controls. Never invent an approval number, consent status, citation, preregistration, validation result or contributor. Record software origin, version and commit, analysis choices, verified primary sources, changes from existing methods and any AI assistance the team should disclose under its policy.

## Make the checks observable

Use synthetic inputs with hand-computable answers. Include edge and missing cases. Test an ordinary session, a boundary tie, a gap and duplicate identifiers where relevant. For an existing program compare old and new outputs with identical input and settings. For randomized tasks record seeds and counterbalancing rules. Test playback and trial logs separately from true timing. Confirm actual display or device timing on the target setup before claiming temporal accuracy. Explain any untested hardware or platform. Software agreement on synthetic data establishes only the tested behavior.

For the unchanged GazeKit full demo the baseline is 15 rows, 12 valid, 6 fixations and 180 ms of face time. The three overlapping eye sizes yield 60, 120 and 120 ms. For a minimal face recipe it is 4 rows, 3 valid and 120 ms of face time. Use a task-specific example instead for unrelated measurements.

## Report language

Use English by default. Researcher-facing reports can be in Simplified Chinese or both languages on request. A request in Chinese such as 「用中文交流，报告保留英文」sets the conversation and report languages separately. Use one set of calculations and one language-independent JSON file for each record.

| Output | Default | Chinese | Both |
|---|---|---|---|
| Methods | `review.py methods` | Add `--lang zh` | Add `--lang both` |
| Adversarial review | `review.py verify` | Add `--lang zh` | Add `--lang both` |
| Contribution decision | `pr_decision.py <assessment> --out <new-folder>` | Add `--lang zh` | Add `--lang both` |

These reports use `methods.md`, `review.md` and `decision.md`. In dual mode each English file links to its matching `.zh-CN.md` and back. Use a fresh private output folder for each command. Keep technical arguments and JSON keys in their original form. The older standalone `record.py` command keeps its original behavior for existing projects. Use the commands above for new work.

The helper translates built-in labels. For a single language write the narrative in that language. For dual reports write the original narrative in English. Use `--lang both` to collect the exact passages for translation. When text is missing, the helper marks the Chinese draft and writes a private `zh-text.pending.json` with the missing entries left blank. This is independent of the scientific verdict.

Fill the blanks yourself, for example `{"Compare visits per trial.":"按每轮比较访问次数。"}`. Use the unchanged original phrase as its own translation only when it must stay verbatim. Run the same command in a fresh output folder with `--lang both --zh-text "<completed map>"`. For a review, reuse the locked plan and actual observations. You can supply a complete map on the first run. Check that no pending file remains before describing the two copies as complete. Never ask the researcher to edit a map. Keep replay commands intact. Do not send research text to translation services. Compare both versions for meaning, units and inequality signs.

中文说明。报告默认英文。指定中文时，使用 `--lang zh`。要求中英两版时，使用 `--lang both`，让助手准备本地译文并核对两版。研究者无需编写文件。不要改动原始记录、实验材料和判定标准。

## Write the local record

For new analyses, deliver a concise human-readable methods note and machine-readable settings in a private output location. Prefer the project's format. The optional standard-library helper creates methods.md and methods.json in a **new** folder. It reads a clean full GazeKit checkout and records the selected dependencies. An extracted source ZIP without Git metadata has an unknown commit and a fingerprint over the catalog, selector and Python modules. Keep the experiment outside that checkout.

```sh
python "<skill>/scripts/review.py" methods --repo "<checkout>" --out "<private-new-folder>" --kind synthetic --components time-alignment --notes "<private-notes.json>"
```

Use `--kind plan`, `synthetic` or `local`. Include `--result "<run>/result.json"` only for an actual full-pipeline run from this checkout. Include all components actually used. Omit `--components` when you checked the catalog and used no modules. This option records thresholds, regions, quality counts and other settings. It omits raw rows but settings can still be sensitive. Never publish these records. The writer's Python version is not proof of the experiment runtime.

Prepare notes yourself from the request, protocol, code and test evidence. Example for an illustrated screen task:

```json
{
  "question": {"status": "specified", "text": "Compare visits to two word regions."},
  "metric": {"status": "provisional", "text": "A visit starts on entry after a valid outside sample. Gap handling still needs review."},
  "verification": {"status": "observed", "text": "A synthetic 10 ms tie chose the earlier of the 0 and 20 ms frames."}
}
```

Allowed note keys are `question`, `design`, `acquisition`, `calibration`, `sync`, `preprocessing`, `areas`, `metric`, `missing`, `analysis`, `governance`, `verification`, `replay`, `sources` and `limits`. Each status is `specified`, `observed`, `provisional`, `unknown` or `not_applicable`. State a reason for inapplicable items. Missing notes remain unknown. Replace illustration values with verified evidence and translate into the user's language. Include the exact run instructions, dependency versions, configuration, seeds and a local input fingerprint when appropriate. Never describe a default, assumption or passing unit test as empirical evidence.
