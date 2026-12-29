# GazeKit pull requests

**English** · [简体中文](#简体中文) · [PR template](.github/pull_request_template.md) · [Agent instructions](skills/gazekit/references/contribute.md)

A pull request (PR) is a proposal for review. Researchers can describe their idea and let the agent prepare the evidence. Installing GazeKit grants no permission to publish.

## Decide before sharing

| Decision | Example and action |
|---|---|
| No PR | A lab-specific threshold, a local-only request, an existing feature or someone else's matching PR. Stop. |
| Local candidate | A useful idea has only one use, a test failed, the method is unresolved or rights, privacy or consent to publish are unclear. Keep it private. |
| Draft PR | A verified gap, evidence of reuse or a reproduced fault, compatible behavior, explicit permission, rights, privacy, tests and both review passes are all documented. Recheck the exact files and public wording before sending. |

Propose one independently reviewable improvement at a time. Search the catalog, current main and open PRs first. Update your matching authorized draft if the change adds something new. Keep other work separate. Never open a duplicate, change someone else's PR, push to main or merge automatically.

## Write a reviewable proposal

Use a neutral `contrib/short-name` branch in an isolated checkout. Start the title with the category in square brackets and a short action, for example `[fix] Keep missing gaze samples out of the valid count`. Use `component`, `adapter`, `recipe`, `fix`, `clarification` or `skill`. Reserve `skill` for explicitly requested maintenance. English is the default. A Chinese version or summary is welcome.

Fill in the [six sections](.github/pull_request_template.md) and remove the comments. Use only public information and invented inputs.

1. **Purpose and scope**. Name the gap, affected component and closest existing alternative. Explain what stays unchanged.
2. **Reuse or reproduction**. Give two different uses on separate bullet lines for new work, such as tracking words and marking search phases. For a fix or clarification, give one bullet with the smallest example of the old problem.
3. **Method and compatibility**. Give sources and assumptions, old and new behavior, units, timing, missing values, default changes and any migration. Preserve prespecified research decisions. Identify exploratory changes.
4. **Counterexample**. Before implementation, predict one outcome and a plausible error. Run the real path and read its output independently. Use the same representation on all three lines. Keep disagreements local until resolved.
5. **Verification and limits**. List commands, environment, versions, actual results and untested conditions. A synthetic test cannot establish scientific validity or hardware accuracy.
6. **Rights and privacy**. State provenance, notices, license compatibility, authority to publish and exclusions. Keep the private assessment, identifiers, paths, credentials, recordings, real outputs, unpublished methods and study history out of the branch and discussion.

For example, suppose the chosen measure is the share of valid samples on a word. Two hit the word, two land elsewhere and one is missing. If the export actually returns the predicted value, the three lines would be

```markdown
- **Expected** 2/4 = 50%
- **Rival** 2/5 = 40%
- **Observed** 2/4 = 50%
```

Never copy the prediction into the observed field. If the export shows 40% or any other unexpected result, keep the failure and investigate. If there are no valid samples, the share is undefined. A true zero requires valid observations.

## Review and handoff

Agents run the [local decision procedure](skills/gazekit/references/contribute.md). It checks the form, actual staged tree and wording. A maintainer still needs to confirm that the uses differ, the method fits, the evidence is accurate and publication is allowed. Check all required CI jobs and document failures or skips. Any change to scope, base, files, title or body requires another review. Only a maintainer decides whether to merge.

## 简体中文

PR 是一份供维护者审查的改动建议。研究者描述需求即可，Agent 负责准备证据。安装 Skill 不代表同意公开。

- **不提 PR**。仅适合本项目、明确要求只在本地处理、现有组件已覆盖，或别人已提交相同改动。
- **只留本地候选**。有复用价值，但第二个用途、方法、权属、隐私、公开授权、兼容性或测试仍有疑问。
- **提交草稿 PR**。确认存在缺口，满足复用或复现条件，所有检查和两轮对抗性审查均通过。提交前逐项核对文件和公开文案。

一份草稿只解决一个可独立审查的问题。先查目录、主分支和在审 PR。自己的对应草稿有新内容才更新。不要重复提交、修改他人的 PR、直推主分支或自动合并。

在独立仓库使用 `contrib/sample-count` 形式的分支。标题示例为 `[fix] 保留缺失值与真实零值的区别`。类别固定为 `component`（组件）、`adapter`（适配器）、`recipe`（组合示例）、`fix`（修复）、`clarification`（澄清）或 `skill`（明确授权的维护）。默认英文，可以提供中文正文或摘要。

按[模板](.github/pull_request_template.md)填写以下六部分。删去提示注释，只写可以公开的内容。

1. **目的与范围**。说明缺口、涉及的组件、最相近的现有方案和保持不变的部分。
2. **复用或复现**。新功能分两条列出真正不同的用途，例如跟踪阅读中的词、标记搜索任务的阶段。仅改阈值不算第二个用途。修复或澄清用一条列出最小复现。
3. **方法与兼容性**。说明来源、假设、改动前后行为、单位、时序、缺失值、默认值和迁移影响。保留预设方案，标注探索性变更。
4. **反例审查**。开发前写出预期和一个可能的错误预测。开发后独立读取实际导出，按相同格式核对。三项示例为「预期 2/4 = 50%」「错误预测 2/5 = 40%」「实测 2/4 = 50%」。不能用预期代填实测。没有有效点时，比例应为缺失。
5. **验证与局限**。列出可复跑命令、环境、版本、实际结果和未测范围。模拟测试不能证明科学有效性或硬件精度。
6. **权属与隐私**。说明来源、许可、可公开范围和已排除的材料。不得放入私有评估、身份信息、本机路径、密钥、录像、真实输出、未公开方案或研究项目历史。

Agent 执行[本地检查](skills/gazekit/references/contribute.md)。公开文案、文件、范围或基础版本有变化就重新审查。维护者仍需核实方法、证据、权限与各平台检查结果，决定是否合并。

## Component implementation checklist

For the agent workflow follow [the contribution decision](skills/gazekit/references/contribute.md). Check the catalog, implementation and open pull requests first. Demonstrate two different uses for a new capability or reproduce a specific problem for a fix. Keep local choices and duplicates out of PRs. If evidence, verification, rights, privacy or authorization are unresolved, retain the candidate locally. Use an isolated checkout and only synthetic fixtures. Do not carry unpublished experimental details or commit history into a public contribution.

Start from an experiment that needs the behavior. Isolate the numerical method from device formats, user interfaces and personal data. Add an adapter for new inputs or a recipe for study-specific choices.

1. Create `src/gazekit/<module>.py` with explicit units, errors and a small public API. Keep optional imports local. Use relative imports for component dependencies.
2. Add `components/<hyphenated-id>/` with README.md, METHOD.md, component.yaml and example.py. Use [time-alignment](components/time-alignment/) as a template. List direct component dependencies, optional packages, scientific assumptions and limitations.
3. Include deterministic tests in `tests/test_<module>.py`. Cover a known answer, missing input and a boundary. Tests for a component must run using only its declared dependencies.
4. Add reusable combinations to [recipes/index.json](recipes/index.json). Test in a minimal export. Keep GUI code and real study inputs outside the component library.
5. Regenerate the catalog. Explain changes to measurement rules and preserve method history in the release notes.

```sh
python -m pip install -e ".[dev,excel,video]"
python tools/catalog.py
python tools/catalog.py --check
python -m ruff check .
python -m unittest discover -s tests -v
python tools/check_selections.py
```

Keep the version synchronized across pyproject.toml, src/gazekit/__init__.py and component manifests. For a release use one Git commit for both native CLI archives. Run `python tools/build_bundle.py` on Windows and macOS with PyInstaller 6.12 or later in the 6.x series and the Excel extra installed. Inspect the extracted demo results on both platforms before release.

Only include synthetic fixtures. Do not upload participant files, sensitive paths, images, profiles, or analysis results in commits or issues. Preserve LICENSE and NOTICE and identify the origin of contributed methods.
