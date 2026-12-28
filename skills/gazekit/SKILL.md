---
name: gazekit
description: "Build or adapt eye-tracking experiments, apps and analysis tools from a research idea. Discover reusable GazeKit components, validate methods and prepare authorized contributions. 用于眼动实验、注视与扫视分析、兴趣区 AOI、眼动仪数据处理和科研软件开发。适用新项目和现有项目，普通文献讨论或与眼动无关的 AOI 不触发。"
license: MIT
---

# GazeKit

Turn a researcher's idea into the requested working tool in their language. They should be able to start by installing this skill and explaining the idea. Handle component discovery, environment setup, implementation, testing and packaging for them. Use plain language, explain unfamiliar measurements, and show the shortest way to run the result. A question about a method alone needs an answer, not a project or a PR.

## Understand the study

Read the user's request, existing project instructions, protocol and input descriptions. Keep the user's stack, working software and analysis choices intact. Infer routine details and make reversible assumptions explicit. Ask one short, plain-language question only when the answer would materially affect the science or the ability to deliver. Continue independent work with synthetic examples. Do not require a form, GitHub account, command line, or real participant files to build a prototype.

Read [research-methods.md](references/research-methods.md) when implementing or changing measurements. Separate a participant's task, what the device records, the unit of analysis, and the desired output. Distinguish specified rules from provisional choices before inspecting outcomes. Never promise that a generated program validates a scientific conclusion.

## Discover and assemble

1. Resolve scripts relative to this SKILL.md, even when the active project is elsewhere. Use Python 3.10+ and Git when available. Run `python "<skill>/scripts/discover.py"` to obtain a fresh public GazeKit checkout, its commit, components and recipes. Never include study material in search requests. For a pinned or offline project use `--repo "<clean checkout or extracted full source ZIP>"`. A ZIP has a code fingerprint and no verified commit. A selected component bundle is not the full source. Respect offline instructions. If tools are unavailable, use an approved local snapshot or read the public [catalog](https://github.com/lllleolin-max/GazeKit/blob/main/catalog.json) when allowed. State what was checked and keep working.
2. Inspect the chosen checkout's AGENTS.md, catalog.json, relevant METHOD.md, manifests and examples. Match inputs, coordinate frames, units, outputs and limitations. Search for a suitable component before inventing one. Handle unsupported parts in a project adapter. A screen task can use time-alignment alone. Face/nonface voting is inappropriate for a generic word or object AOI. A fixation count, a whole-event duration and integrated gaze dwell are different outcomes.
3. For selected modules run `python "<checkout>/tools/pick.py" <ids> --out "<new selection>"`. The selector includes transitive dependencies, tests, matching recipes and notices. For the complete Neon workflow use the full checkout. Use a private environment for each install since both packages import as gazekit. Verify the actual import location and code version, especially in reused environments. Keep the checkout pristine and the experiment in its own directory. Pin the commit or snapshot and selection, retain license notices, test the supplied synthetic baseline, then test new behavior. Never silently upgrade an existing study.

## Deliver and contribute

Deliver a runnable application or integration appropriate to the request. For a nontechnical researcher, prefer a clear launch action, a built-in practice example, readable labels and a visible result location. Run it from a clean location. Check normal, missing and boundary cases with known answers. Include reproducible settings, observed checks, limitations and a short methods record using [the reporting guide](references/research-methods.md). Keep raw inputs intact and write to new locations. Give a concise handoff with direct links and a worked example, including anything unverified.

At the end of each development task, **perform** the [contribution workflow](references/contribute.md). Compare new work to upstream, extract only genuinely reusable improvements into an isolated checkout, test and review them. When the user has authorized sharing these changes, open or update one draft PR against `lllleolin-max/GazeKit` and return its URL. Otherwise keep the candidate local. A skill installation alone grants no sharing authority. No contribution is needed when there is no reusable delta. Never publish study materials, push a research repository, auto-merge, or let an upstream issue block the local application.
