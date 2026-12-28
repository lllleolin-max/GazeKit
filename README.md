# GazeKit

[![Verify GazeKit](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml/badge.svg)](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml) · [中文说明](README.zh-CN.md) · [Agent guide](AGENTS.md) · [Component catalog](catalog.json) · [Downloads](https://github.com/lllleolin-max/GazeKit/releases)

**Python building blocks for eye-tracking experiments.** Match gaze to scene frames, project moving areas of interest (AOIs), score overlapping regions and audit fixation durations. Use the whole pipeline or extract only the modules your experiment needs.

The core runs locally with Python 3.10+ and the standard library. Excel and video are optional. All examples use synthetic data.

## Try a recording

From a fresh Python environment, run the following commands.

```sh
git clone https://github.com/lllleolin-max/GazeKit.git
cd GazeKit
python -m pip install .
python -m gazekit demo --out runs/demo
```

Open `runs/demo/result.json`. The fixture has **15 gaze samples, 12 valid samples and 6 fixations**. Two eye regions can receive credit for the same fixation.

| Region | Fixations | Duration |
|---|---:|---:|
| Face | 3 | 180 ms |
| Small eye box | 1 | 60 ms |
| Medium eye box | 2 | 120 ms |
| Large eye box | 2 | 120 ms |

The eye boxes overlap. Adding their durations would overcount face time. See [how voting works](components/fixation-voting/METHOD.md) and [the validation record](docs/VALIDATION.md).

## Take just what you need

The selector reads [catalog.json](catalog.json) with the standard library. Without `--out` it prints a dependency plan. With `--out` it builds an installable source tree in a new directory.

```sh
python tools/pick.py --list
python tools/pick.py aoi-membership time-alignment fixation-voting
python tools/pick.py aoi-membership time-alignment fixation-voting --out ../my-gaze-kit
```

This selects five modules including the required geometry code. The folder includes tests, API examples, matching recipes, method notes, license notices and source hashes. In a **separate Python environment** for the selection, run the following from that folder.

```sh
cd ../my-gaze-kit
python -m pip install .
python recipes/face_attention.py
python -m unittest discover -s tests -v
```

The selection and full toolkit share the `gazekit` import name. Use one per environment. See [AGENTS.md](AGENTS.md) for a step-by-step workflow and a reusable handoff prompt.

## Choose a component

| Component | Use it to |
|---|---|
| [time-alignment](components/time-alignment/) | Match integer nanosecond timestamps and bound the frame gap |
| [face-geometry](components/face-geometry/) | Transform between scene pixels and eye-relative coordinates |
| [dynamic-aoi](components/dynamic-aoi/) | Project rotating, scaled rectangles onto a moving face |
| [aoi-membership](components/aoi-membership/) | Test independent, overlapping regions clipped to one face |
| [fixation-voting](components/fixation-voting/) | Score original fixations and sum classified durations |
| [face-tracking](components/face-tracking/) | Select a short-term geometric track from multiple candidates |
| [aoi-sensitivity](components/aoi-sensitivity/) | Compare three nested eye boxes and their increments |
| [neon-reader](components/neon-reader/) | Read Pupil Labs Neon and Face Mapper CSV exports |
| [participant-organizer](components/participant-organizer/) | Plan recording pairs and participant paths without moving data |
| [gaze-overlay](components/gaze-overlay/) | Draw review images or silent MP4 previews with the video extra |
| [excel-export](components/excel-export/) | Write XLSX tables with literal IDs and timestamps using the Excel extra |

## Assemble an experiment

| Starting point | Runnable example | Change for your study |
|---|---|---|
| Face attention | [Moving rectangles](recipes/face_attention.py) | Landmark source, regions, valid samples and threshold |
| Reading or screen stimuli | [Screen boxes](recipes/screen_alignment.py) | Stimulus clock and word boundaries |
| Threshold sensitivity | [Vote sweep](recipes/threshold_sweep.py) | Candidate cutoffs and outcome table |
| A full recording | [Normalized JSON](examples/synthetic.json) and [configuration](examples/custom.json) | Device adapter, scene dimensions and predeclared AOIs |

To exercise the Neon reader without a device, generate two synthetic export folders.

```sh
python -m pip install ".[excel]"
python examples/make_neon.py runs/neon-input
python -m gazekit neon --raw runs/neon-input/raw --mapper runs/neon-input/mapper --out runs/neon --excel
python -m gazekit analyze --input examples/synthetic.json --config examples/custom.json --out runs/custom
```

Each run writes a reusable `config.json`. Pass it to `--config` with a fresh output directory to repeat the same settings. For overlays install `python -m pip install ".[video]"` and see [gaze-overlay](components/gaze-overlay/). The native [CLI packages](docs/CLI.md) include the Excel writer.

## Research scope

The reference pipeline scores **existing fixations** from a single recording. It expects input landmarks. The tracker is a geometric heuristic and can switch people. Inspect ambiguous frames and record the scene dimensions, quality policy, threshold, coordinate system and exact version. The presets are calibration starting points. Validate them for your population and task.

Read the [data contract and methods](docs/METHODS.md) before adapting an analysis. Keep participant data and results outside public repositories. [Contributing](CONTRIBUTING.md) covers component extraction and verification.

## Origin and license

Adapted from the independent AOI workflow of Step C+ AOI Studio 4.0.0 with upstream work by [Pupil Labs](https://github.com/pupil-labs/gaze-on-facial-landmarks). Distributed under the [MIT license](LICENSE). Retain the [notices](NOTICE) with copied code.
