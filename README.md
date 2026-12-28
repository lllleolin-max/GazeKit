# GazeKit

**An eye-tracking research tool starts with two things. Give your coding assistant the skill once, then describe your idea.**

**[中文研究者入口 · 复制两段话就能开始](README.zh-CN.md)**　·　[Skill download](https://github.com/lllleolin-max/GazeKit/releases/download/skill-v1.0.0/gazekit-skill.zip)　·　[For agents](AGENTS.md)　·　[For developers](docs/PYTHON.md)

Imagine you want to know which word people look at while reading. You can ask for a small app that opens with practice data, counts the looks and saves a table. Your assistant finds suitable components, writes the missing parts and checks the answers. You do not need to choose a programming language or install the analysis library yourself.

## 1. Give your assistant the skill

A **skill** is a set of instructions and tools for an AI assistant that can create files and run programs on your computer. In a compatible coding assistant such as Codex, **copy this message into the chat**. If GazeKit is already installed, skip ahead.

```text
Install the GazeKit skill for my account across projects.
Use https://github.com/lllleolin-max/GazeKit/tree/main/skills/gazekit
Enable automatic matching for eye-tracking development and check that the catalog loads.
Preserve local edits if it is already installed. Do not access study data or publish anything.
```

The assistant should confirm installation and report which components it can read. If prompted, start a new conversation to load the skill. You do not need to give the assistant access to participant data or a GitHub account for this step.

<details>
<summary>My assistant accepts files instead of links</summary>

Use the [skill ZIP](https://github.com/lllleolin-max/GazeKit/releases/download/skill-v1.0.0/gazekit-skill.zip) if your assistant supports skill imports. If it needs a folder, extract the archive and select the `gazekit` folder containing SKILL.md. The [source folder](skills/gazekit/) is available for inspection.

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

<details>
<summary>中文示例 · 第一次安装和日常使用</summary>

**首次安装**，把下面这段发给编程助手。

```text
请把 GazeKit 安装成跨项目可用的个人 Skill，并开启眼动项目的自动匹配。
来源是 https://github.com/lllleolin-max/GazeKit/tree/main/skills/gazekit
请检查安装结果，确认能读到组件目录。已有同名 Skill 时先比较版本，保留我的修改。
不需要连接我的研究数据，也不需要替我公开任何内容。
```

**之后直接讲你的研究想法。** 例如，下面是一个阅读任务。

```text
我想研究阅读时人们更常看左边的词还是右边的词。
两边的词会换位置。我想按每一轮看左右各有多少个有效视线点，分别占多少。
请先用模拟数据做一个能点开试用的小工具，给我一个表格，
再用一个例子说明没追踪到的点是怎么处理的。
```

[打开完整中文指南](README.zh-CN.md)，查看面对面互动、批量处理和实验设计示例。

</details>

## What should you get back?

| You receive | What to check |
|---|---|
| A working tool | You can launch it and run a practice case before using participant data. |
| A readable output | Each row, unit and missing value is explained. |
| A methods note | You can tell your own decisions apart from trial assumptions and observations. |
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

At the end, the assistant considers which improvements could help other projects. A public installation keeps contributions local by default. With explicit authorization and a rights and privacy review, the assistant can propose a tested generic change in a draft pull request for the maintainers to review. It never merges automatically.

## Explore the toolkit

Already have a project? Use the [11-component map](docs/PYTHON.md#choose-a-component), [agent catalog](catalog.json), [data formats and methods](docs/METHODS.md), [validation record](docs/VALIDATION.md) or [contribution guide](CONTRIBUTING.md). The core uses Python 3.10+ with optional Excel and video packages.

Prefer to try the existing command-line program? [Download GazeKit 0.1.0](https://github.com/lllleolin-max/GazeKit/releases/tag/v0.1.0) for Windows x64 or Apple silicon and follow the [launch instructions](docs/CLI.md). These packages run one analysis workflow. The skill above helps an assistant develop your own.

## Origin and license

Adapted from the independent AOI workflow of Step C+ AOI Studio 4.0.0 with upstream work by [Pupil Labs](https://github.com/pupil-labs/gaze-on-facial-landmarks). Distributed under the [MIT license](LICENSE). Retain the [notices](NOTICE) with copied code.

[![Verify GazeKit](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml/badge.svg)](https://github.com/lllleolin-max/GazeKit/actions/workflows/verify.yml)
