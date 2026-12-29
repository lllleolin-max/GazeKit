---
name: gazekit
description: "Build and test eye-tracking tools for experiments and analysis. Clarify research choices, check counterexamples, reuse GazeKit and assess contributions. English by default, Simplified Chinese supported. 眼动实验与分析软件、兴趣区 AOI、注视和扫视分析。单纯讨论论文与非眼动 AOI 不触发。"
license: MIT
---

# GazeKit

Researchers should only need to install the skill and describe their idea. Handle setup, component discovery, testing and packaging for them. Use plain words and concrete examples. Answer a method-only question directly.

## Language · English / 简体中文

- Default to English. Follow explicit language requests first. If the researcher chats in Chinese, ask follow-up questions and explain results in Simplified Chinese. Keep a requested report or interface language independent of the conversation. A Chinese request for an English report gets Chinese questions and an English report. Do not ask for a language choice just to get started.
- New researcher-facing apps open in English with a visible **English / 简体中文** switch. Respect explicit preferences and existing project settings. Localize controls, instructions, warnings, empty states and help. Preserve the active trial, settings and data when switching. Never translate experiment stimuli, approved participant instructions, identifiers, raw values, export keys, units or measurement rules without explicit study approval.
- New reports default to English. Use `--lang zh` for Chinese or `--lang both` for linked English and Chinese copies. Use [review.py](scripts/review.py) for `methods` and `verify`, and [pr_decision.py](scripts/pr_decision.py) with `--out` for a readable decision. Follow [report languages](references/research-methods.md#report-language) to complete any `zh-text.pending.json` yourself. Check that both views give identical numeric results, missing values and verdicts.
- 研究者用中文表达时，用简体中文追问和解释。可直接说「报告用中文」「界面用英文」或「请给我中英两版」。不要求研究者填写表格或配置语言参数。

## 1. Clarify before deciding

**Read [the interview and adversarial review guide](references/review.md) before choosing a method or implementing the request. Both review passes are mandatory.** For measurement work also read [research-methods.md](references/research-methods.md). Inspect the user's request, project instructions, protocol, input descriptions and existing behavior first. Preserve the chosen stack and prespecified rules.

- Restate the intended comparison, what a row will mean, and what the researcher expects to see. Separate known requirements, contradictions and open choices. Identify the most consequential alternative explanation or interpretation.
- If a consequential choice is open, **ask the researcher directly**. Ask one to three linked questions per round with examples and consequences. Follow up until the material ambiguity is resolved. Do not just list uncertainties, bury questions in a file, force a questionnaire, ask what was already answered, or choose a definition because a component exists. If everything material is explicit, reflect it back and proceed.
- Use the researcher's response to update the agreed rule and one tiny worked example. Correct misunderstandings before proceeding. Silence, a request to hurry and an agent's suggestion are not agreement. If questions are declined or unanswered, work on safe parts and a clearly marked synthetic prototype. Do not apply unresolved rules to real data or claim a study-ready result. A user who only wants a prototype can get one without supplying more information.

## 2. Challenge the design, then assemble

Before looking at outcomes, run the **design challenge** in [review.md](references/review.md). Try to disprove the proposed interpretation. State a credible rival, identify missing evidence, and predict different answers on an invented example. If the protocol conflicts with the request, ask which rule governs. Keep confirmatory and exploratory work separate. Fix the expected results independently of the implementation.

1. Resolve paths relative to this SKILL.md. With Python 3.10+ and Git run `python "<skill>/scripts/discover.py"` for a fresh public GazeKit checkout. If Windows maps `python` to a store shortcut, try `py -3` or an installed interpreter. For pinned or offline work add `--repo "<clean checkout or unpacked full source ZIP>"`. A ZIP has a code fingerprint and no verified commit. Use approved local sources when offline. If tools are unavailable use the [public catalog](https://github.com/lllleolin-max/GazeKit/blob/main/catalog.json) when allowed. Never send private study material to search or repository services.
2. Inspect the checkout's AGENTS.md, catalog, relevant methods, manifests and examples. Verify units, axes, clocks, limitations and outputs. For a screen task distinguish sampled frames from a stimulus change log. Never impose face voting on word regions. Build missing pieces in the research project.
3. Run `python "<checkout>/tools/pick.py" <ids> --out "<new selection>"` for selected components or install the full checkout for the complete Neon workflow. Keep full and minimal installations in separate environments. Verify import location, version, commit or fingerprint, selection and notices. Test the supplied example first. Never silently upgrade a study.

## 3. Challenge the actual result

Perform the **implementation challenge** in [review.md](references/review.md). Run the real path through calculation, interface and export on discriminating synthetic inputs. Check a plausible wrong implementation would fail. Reopen the requirements if a finding changes what the researcher would conclude. Preserve a failing case, fix the cause and rerun. A counterexample, missing evidence or unresolved requirement must remain visible. Do not invent observations or independent reviewers.

For numerical work use the bundled [review helper](scripts/review.py) when possible to bind predictions to observations. Its checks supplement the scientific review. For other stacks or isolated UI edits keep an equivalent recorded adversarial check scoped to the change.

## 4. Deliver and consider reuse

Provide the requested runnable tool, clear launch action, practice example and visible output location. Preserve raw inputs. Include repeatable settings, a short [methods record](references/research-methods.md) and a plain-language review note. Tell the researcher what was agreed, what might have been misleading, what actually passed and what remains uncertain. Reduce the handoff to the decisions and results they need.

At the end, **perform** the [contribution decision](references/contribute.md) for each distinct improvement. First try to show why no PR is needed. Check main and open PRs when permitted. A new capability needs two genuinely different uses. A fix or correction needs a reproducible problem. An explicit local-only restriction ends the public workflow immediately.

For eligible work prepare the [public PR form](references/contribute.md#4-prepare-the-public-pr-separately) yourself with `pr_decision.py --template`. Verify the two uses or minimal reproduction, actual counterexample and public wording separately from private evidence. Record the text fingerprint with `--check-text`, then run the full decision again if the wording or files change.

Use [pr_decision.py](scripts/pr_decision.py) and report **no PR**, **local candidate** or **draft PR** with one decisive reason. Only a verified gap with rights, privacy, explicit authorization, compatibility, tests, both adversarial passes and the exact reviewed files can proceed. Open or update one authorized draft against `lllleolin-max/GazeKit` and verify its URL. Installation grants no sharing authority. Never publish study material, push a research repository, auto-merge or let an upstream issue block the working local app.
