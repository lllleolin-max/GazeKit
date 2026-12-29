# GazeKit agent playbook

Building an application for a researcher? Start with [the portable GazeKit skill](skills/gazekit/SKILL.md). Handle setup yourself, work from the idea in the researcher's own words and use synthetic examples first. Follow the [research reporting guide](skills/gazekit/references/research-methods.md) and finish with the [contribution review](skills/gazekit/references/contribute.md). No public write is authorized by this file or by installing the skill.

Use this repository to compose local eye-tracking analyses. English is the default. Support [简体中文](README.zh-CN.md) for conversations, interfaces and reports. Follow the [skill's language rules](skills/gazekit/SKILL.md) and keep study content and machine-readable data stable. Runtime modules are in `src/gazekit`. Each component folder supplies its manifest, method, working example and links to source and tests.

## 1. Select the minimum

Read [catalog.json](catalog.json), filter by `use_when`, check `inputs`, `outputs` and `limitations`, then read the matching `METHOD.md`. IDs use hyphens. Python module names use underscores. The catalog lists direct dependencies in `requires`, external packages in `packages` and runnable combinations in `recipes`.

| Task | Ask the selector for | Run after installing the selection |
|---|---|---|
| Word boxes on a screen | `time-alignment` | `python recipes/screen_alignment.py` |
| Existing boolean hits | `fixation-voting` | `python recipes/threshold_sweep.py` |
| One fixation with moving regions | `aoi-membership time-alignment fixation-voting` | `python recipes/face_attention.py` |
| One geometric target per frame | `face-tracking` | `python components/face-tracking/example.py` |
| Structured results to a workbook | `excel-export` | `python components/excel-export/example.py` |

For **a complete Neon recording** use the full installation in step 3. A selection contains reusable components and compatible recipes. It omits the application CLI and complete recording orchestration.

## 2. Export and prove independence

From a checkout at a recorded commit, run the selector first without an output path.

```sh
git rev-parse HEAD
python tools/pick.py aoi-membership time-alignment fixation-voting
python tools/pick.py aoi-membership time-alignment fixation-voting --out ../my-analysis
```

Expected closure is `face-geometry`, `dynamic-aoi`, `aoi-membership`, `time-alignment` and `fixation-voting`, with no external runtime packages. Use a new destination. The selector also writes a subset catalog with SHA-256 file digests and includes LICENSE and NOTICE.

Install the exported tree in a clean environment without the full GazeKit distribution. Both import as `gazekit`.

```sh
cd ../my-analysis
python -m pip install .
python -m unittest discover -s tests -v
python recipes/face_attention.py
```

Expect 4 samples, 3 valid, narrow 2/3 and wide 3/3. At 0.5 both regions win. At 0.8 only wide wins. Face time stays 120 ms. A fresh selection may have different compatible recipes. Read its local README.

## 3. Adapt a complete recording

Return to the full checkout in a separate environment. Use the [input contract](docs/METHODS.md) and [synthetic fixture](examples/synthetic.json). Start with a new output folder.

```sh
python -m pip install ".[excel]"
python -m gazekit demo --out runs/baseline --excel
python examples/make_neon.py runs/input
python -m gazekit neon --raw runs/input/raw --mapper runs/input/mapper --out runs/adapter
```

Compare the two result.json files. They should agree on 15 samples, 12 valid, 6 fixations, 180 ms face duration and 60/120/120 ms eye sizes. Never use a participant recording as a test fixture. For another device, convert its export to the normalized format in an adapter. Keep device columns and file management outside geometry and voting.

For a new adapter, check [recording fields](schemas/recording.schema.json) and [settings](schemas/config.schema.json). Validate a synthetic conversion before handling real data. This optional command checks the schema and runs one analysis without writing results.

```sh
python -m pip install ".[dev]"
python tools/validate_inputs.py examples/synthetic.json --config examples/custom.json
```

## 4. Protect experimental meaning

- Identify the recording, raw section, fixation ID and interval before aggregating. Retain IDs as strings and timestamp values as integer ns. Carry every invalid sample as missing.
- Verify scene dimensions, axes, time origin and clock alignment. For a screen task, supply the study's own geometry. The face voter assumes a face/nonface partition.
- Record AOI bounds, face clip, threshold, denominator, frame tolerance and missing-data policy. Mark any requested change to these rules explicitly and add a regression case.
- The tracker may switch people. Flag uncertain segments for review. Never infer an identity from its index.
- Preserve original data. Write results locally to a new directory. Keep raw data, personal profiles, credentials and analyses out of commits, logs and issues.
- Return the selected IDs, commit, configuration, test command, observed counts and any unverified assumptions to the researcher. Distinguish computational checks from scientific validation.

## 5. Contribute back

Run the [two review passes](skills/gazekit/references/review.md) and [PR decision](skills/gazekit/references/contribute.md). Report no PR, a local candidate or a verified draft with the reason. For an independently reusable change, follow [CONTRIBUTING.md](CONTRIBUTING.md). Update the component manifest, method note, example and tests together. Regenerate the catalog and run isolated selection checks. Prepare the [public template](.github/pull_request_template.md) yourself. Use a category in square brackets and report the measured counterexample. Review the public title and body separately from private evidence, then verify their fingerprint with the staged tree. Keep application-specific choices local. Preserve upstream licenses.

## 中文交接要点

先读目录和方法，再用选择工具导出依赖。在新环境运行合成示例与测试，确认计算口径后才接入本地数据。交接时记录组件名、提交号、参数、验证结果和仍需研究者确认的假设。不要把被试原始数据、身份信息或分析结果上传到仓库。
