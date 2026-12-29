# GazeKit

**English** · [简体中文](README.zh-CN.md)　·　[Copy the two messages](https://lllleolin-max.github.io/GazeKit/)　·　[Current skill](skills/gazekit/)　·　[For agents](AGENTS.md)　·　[For developers](docs/PYTHON.md)

**Install the skill once. Then describe the eye-tracking tool you want.**

Imagine you want to know which word people look at while reading. You can ask for a small app that opens with practice data, counts the looks and saves a table. Your assistant finds suitable components, writes the missing parts and checks the answers. You do not need to choose a programming language or install the analysis library yourself.

## 1. Give your assistant the skill

A **skill** is a set of instructions and tools for an AI assistant that can create files and run programs on your computer. In a compatible coding assistant such as Codex, **copy this message into the chat** to install or update the skill. If you already have the version with bilingual reports, adversarial review and PR decisions, skip ahead.

```text
Install the GazeKit skill for my account across projects.
Use skills/gazekit in https://github.com/lllleolin-max/GazeKit on main.
If main lacks bilingual reports, use the verified head of draft PR #1 in this same repository.
Enable automatic matching for eye-tracking development and check that the catalog loads.
Verify English and Chinese reports, adversarial review and PR decisions using synthetic data.
Preserve local edits if it is already installed. Do not access study data or publish anything.
```

The assistant should confirm installation and report which components it can read. If prompted, start a new conversation to load the skill. You do not need to give the assistant access to participant data or a GitHub account for this step.

<details>
<summary>My assistant accepts files instead of links</summary>

For bilingual reports, the two review passes and PR decision described here, ask your assistant to package the current [skill folder](skills/gazekit/) as a ZIP. Import just the `gazekit` folder containing SKILL.md. The [earlier 1.0 ZIP](https://github.com/lllleolin-max/GazeKit/releases/download/skill-v1.0.0/gazekit-skill.zip) predates these checks.

If permanent installation is unavailable, ask your assistant to read [SKILL.md](skills/gazekit/SKILL.md) and its supporting files for this project. A chat assistant without file access or code execution can discuss the idea but needs a coding environment to build it.

</details>

## 2. Describe the application you want

Start in a folder where the assistant may build your project. A few sentences are enough. Try this example or use your own.

```text
I want to compare how often readers look at the word on the left and the word on the right.
The words swap positions. Show the count and percentage of valid gaze samples on each side per trial.
Make a tool I can open and try with invented data. Give me a table and show how tracking loss affects it.
```

You can start without a device or data. If you have a protocol, say which rules must stay fixed. If the assistant misses the skill, add `$gazekit` before your request.

**Before building**, the assistant asks one to three questions at a time about choices that change the result. For example, when words swap places, should the table follow the word or the screen position? Already answered questions can be skipped. If you are unsure, ask to see both choices on practice data. Open choices remain provisional.

**After building**, the assistant tries to catch a plausible mistake. For a word that changes at 100 ms, it should predict which word appears at 99 and 100 ms, run the program and check the exported table. A test should detect an implementation that shows the new word too early.

### Can I use Chinese?

Yes. Ask in Chinese to discuss your study in Chinese. New interfaces and reports start in English. Switch the interface with **English / 简体中文** or tell the assistant what you need. For example, “Ask me in Chinese and give me both versions of the report.” You can switch languages without changing trial IDs, units, raw data or analysis rules. The experiment stimuli stay as designed.

[简体中文使用说明](README.zh-CN.md) · 可以直接说「用中文问我，报告给中英文两版」。

## What should you get back?

| You receive | What to check |
|---|---|
| A working tool | You can launch it and run a practice case before using participant data. |
| A readable output | Each row, unit and missing value is explained. |
| A methods note | You can tell your own decisions apart from trial assumptions and observations. |
| A short review | You know what could mislead you, which predictions matched and which limits remain. |
| Repeatable settings | You can apply the same rules again while keeping the original files intact. |

**Check a percentage by hand.** Suppose 2 gaze samples land on the left word, 1 on the right word, 1 outside both and 1 is lost. The left word gets 2 of 4 valid samples, or 50%. Counting only points on words gives 2 of 3, or about 67%. Ask your assistant to name the denominator and report the missing sample separately.

<details>
<summary>More ideas you can give the assistant</summary>

**Face-to-face conversation**

> I have one Neon recording and Face Mapper exports. Make a preview so I can check the eye and mouth regions as the face moves. Explain how overlap and short periods without a detected face affect duration.

**An existing app**

> Please keep my current scoring method. Combine participant tables into one Excel workbook and keep leading zeros in IDs such as 007. Show that a known example gets the same score before and after the change.

**An experiment in planning**

> Build a practice task with a random sequence of pictures, trial start and end markers, and a simulated gaze replay. Explain what we still need to test on the laboratory computer.

These are example requests. The built-in CSV reader handles Neon and Face Mapper. Other devices need an adapter. Collection timing, calibration and hardware accuracy require checks in your actual setting.

</details>

## Protect your study

Start with invented data. Keep recordings, identity keys, gaze traces and unpublished results out of public repositories and unapproved chat environments. Confirm that your agent and storage meet your study's data-use requirements.

The skill asks for documented methods, explicit assumptions, quality checks and reproducible settings. Its reporting guidance draws on [Dunn et al. (2024)](https://doi.org/10.3758/s13428-023-02187-1). A passing example tests the implementation. The researcher still needs to evaluate whether the measure answers the scientific question.

### Will my project go on GitHub?

Installing the skill grants no publishing rights. The project, recordings and actual results stay local. For each possible improvement the assistant gives one [contribution decision](skills/gazekit/references/contribute.md) and a reason.

| Decision | Example |
|---|---|
| No PR | A lab-specific layout, an existing feature, a duplicate pull request or a local-only instruction. |
| Local candidate | A promising improvement still lacks a second use, test evidence, a reliable method or permission. |
| Draft pull request | A distinct change works in two settings, or fixes a reproducible problem. Rights, privacy, authorization, compatibility, tests and both reviews are verified. |

Synthetic examples can demonstrate a second use. A bug fix needs only a reproducible problem and a verified correction. The assistant updates a matching authorized draft instead of creating a duplicate. It never merges automatically. Your app works regardless of the contribution decision.

The assistant fills out the [PR template](.github/pull_request_template.md) for you. The [review guide](CONTRIBUTING.md) shows how to check the evidence and keep study records private. [Copy the template online](https://lllleolin-max.github.io/GazeKit/pr/).

## Explore the toolkit

Already have a project? Use the [11-component map](docs/PYTHON.md#choose-a-component), [agent catalog](catalog.json), [data formats and methods](docs/METHODS.md), [validation record](docs/VALIDATION.md) or [contribution guide](CONTRIBUTING.md). The core uses Python 3.10+ with optional Excel and video packages.

Prefer to try the existing command-line program? [Download GazeKit 0.1.0](https://github.com/lllleolin-max/GazeKit/releases/tag/v0.1.0) for Windows x64 or Apple silicon and follow the [launch instructions](docs/CLI.md). These packages run one analysis workflow. The skill above helps an assistant develop your own.

## Origin and license

Adapted from the independent AOI workflow of Step C+ AOI Studio 4.0.0 with upstream work by [Pupil Labs](https://github.com/pupil-labs/gaze-on-facial-landmarks). Distributed under the [MIT license](LICENSE). Retain the [notices](NOTICE) with copied code.

[![Verify GazeKit](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml/badge.svg)](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml)
