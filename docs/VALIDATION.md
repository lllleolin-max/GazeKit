# Validation record

## Reproduce the public baseline

From an installed checkout run the following commands with unused output paths.

```sh
python -m unittest discover -s tests -v
python tools/check_selections.py
python -m gazekit demo --out runs/reference
python examples/make_neon.py runs/fixture
python -m gazekit neon --raw runs/fixture/raw --mapper runs/fixture/mapper --out runs/roundtrip
```

The two result.json files should contain identical analysis objects. The round-trip test also compares the individual sample records. Run all optional integration tests with `python -m pip install ".[dev,excel,video]"`.

| Synthetic fixation | Expected result |
|---|---|
| 01 | All three eye sizes hit. Small has exactly 2 of 4 valid points. |
| 02 | Medium and large hit. Small misses. |
| 03 | Nonface with one excluded blink. |
| 04 | No valid gaze. One missing point and one frame without a detection. |
| 05 | No samples. Preserve the fixation with undefined flags. |
| 06 | Other part of the face. |

The 15 samples yield 12 valid points. Four classified fixations of 60 ms each give 240 ms of classified duration, with 180 ms on the face. Unclassified fixations do not enter that denominator.

## Extraction comparison

During extraction on Windows AMD64 with Python 3.14, the GazeKit 0.1.0 code was compared locally against Step C+ AOI Studio 4.0.0 in whole-recording independent-region mode. Both implementations read the same generated CSV inputs.

- 25 synthetic runs included nested presets and custom overlapping boxes, thresholds 0.35, 0.5, 0.7 and 1.0, and frame tolerances 0, 10, 40 and 50 ms.
- The comparison checked 7,279 sample rows for quality, frame index and hits, plus 10,628 fields across 394 fixation rows and 138 summary rows. All checked outputs agreed. Numeric comparisons used relative tolerance 1e−13 and absolute tolerance 1e−12.
- Another 5,000 synthetic cases checked nearest-frame indices and rotated, adjusted AOI membership, including corners. All matched.

The comparison used a separate reference installation. It is a historical check. The public tests run independently and do not require the original application. These checks establish implementation agreement for the tested inputs. They do not establish that a choice of AOI, tracker or threshold is valid for a particular study.

## Platform checks

[GitHub Actions](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml) tests the base installation and extras on Linux, Windows and macOS. The native jobs build a CLI ZIP, extract it into a fresh directory, run the synthetic and custom analyses, then inspect JSON, CSV and XLSX outputs. Each package's build.json records its source commit, runtime and processor architecture.
