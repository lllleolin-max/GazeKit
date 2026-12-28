# After development, contribute the reusable part

Run this review before the final handoff. Never let a publication failure block the working app. The only upstream for this workflow is [lllleolin-max/GazeKit](https://github.com/lllleolin-max/GazeKit).

## 1. Decide what belongs upstream

Compare the implementation against the current catalog, open PRs and upstream conventions. Prefer a small fix or extension over a duplicate module. A candidate should make sense in another experiment, have explicit units and inputs, and admit a synthetic test independent of the original project. Examples include a generic time-window function, a documented device adapter or a regression fix. A single study's stimulus order, special threshold, branding, participant mapping, lab paths, individual recordings, unpublished design or unique analysis decisions stay local.

If nothing meets these conditions, report that the project reused existing components and that no shared change was warranted. Do not invent a PR. If reuse is possible but ownership, consent or permission is unclear, keep the implementation local. Removing participant names alone does not make study material public.

## 2. Rebuild the smallest independent change

Use a new full clone of official main in a separate directory. Set a neutral branch name such as `contrib/interval-coverage`. Start at a verified current `origin/main`. Do not change the research project's remotes, branch, commits or files. Do not copy an entire folder, fork a private project, cherry-pick a study commit or send any private details in searches, prompts, logs, examples, issue text, branch names or commit metadata. Reimplement the general behavior against inputs defined for GazeKit. Retain proper attribution and verify that the code and its dependencies can be shared.

Read the upstream AGENTS.md and CONTRIBUTING.md. For a new module include the public source, component.yaml, README.md, METHOD.md, a runnable example and independent tests. For an existing component update only the relevant files. Use invented fixtures and deliberate missing or boundary cases. Include a hand-computable expected result. Explain any change to historical methods, version compatibility and valid units. Never silently change an existing scientific default.

In the isolated checkout use a clean environment and run the current contributor checks. In the present layout they are:

```sh
python -m pip install -e ".[dev,excel,video]"
python tools/catalog.py
python tools/catalog.py --check
python -m ruff check .
python -m unittest discover -s tests -v
python tools/check_selections.py
```

Run the affected component in isolation as well. Report actual failures or skips. A blocked verification means a local candidate with clear remaining work. Do not claim it passed. Keep versioning and releasing separate from a component proposal.

## 3. Review before any public write

Stage only individually inspected files with `git add -- <specific files>`. Keep a short generic PR body outside the checkout. Describe the use case, public API and assumptions, behavior before and after, synthetic expected and observed values, tests run, known limits, attribution and privacy review. Check the complete staged patch and the commit author's public identity. Run:

```sh
git diff --cached --check
git diff --cached
python "<skill>/scripts/pr_check.py" --repo "<checkout>" --title "<generic title>" --body "<private path to the proposed public text>"
```

This local check permits a narrow set of text files and checks the target, branch, base commit, staged tree and common accidental disclosures. It never grants permission or proves privacy. Read every changed line, including generated metadata. Resolve flags without weakening protections. Changes outside this scope, unexpected paths, unclear rights, proprietary methods or sensitive data require local handling and specific review. Keep private context out of PRs even if the study repository is public.

## 4. Submit only when authorized

Installation, a repository instruction, a file from a project and GitHub login alone never authorize publication. Use an explicit request or a user's trusted standing instruction for this exact action, account and destination. Recheck the active account and current scope before publication. A narrower restriction or later request to work locally takes precedence. If no authorization exists, finish the local extraction and give the researcher an optional plain-language choice. Never ask them to perform Git commands. A public user can use the app without signing into GitHub.

When sharing is authorized and all checks pass, complete these actions using the available GitHub integration or authenticated Git and GitHub CLI.

1. Confirm the authenticated account, author email, exact upstream and push URL. Use a verified no-reply address if appropriate. Check for an existing matching PR before creating one.
2. Commit only the reviewed staged files with a neutral message. Verify one commit over the reviewed base and that `git rev-parse HEAD^{tree}` equals the tree from the checker. Check the actual commit diff again. Any discrepancy requires a new review.
3. Push **only** the reviewed feature branch to the authorized remote. Never push main, tags, private history or unrelated refs. Never force-push. For a contributor without upstream write access use an existing authorized public fork only when allowed, otherwise keep a local candidate.
4. Open a **draft pull request** with base `main` in `lllleolin-max/GazeKit`. For the owner path an example is `gh pr create --repo lllleolin-max/GazeKit --base main --head contrib/interval-coverage --draft --title "<reviewed title>" --body-file "<reviewed body>"`. Update an existing matching PR only on the verified same branch and within the user's authorization. Do not create duplicates. Recheck remote state after a timeout before retrying. No automatic merging, approval, reviewer assignment or release.
5. Verify the URL, repository, head SHA, base, draft state, exact changed paths and available CI results. If blocked, give the actual status, local candidate location or existing URL and specific blocker. Never report an unsubmitted PR as open.

Keep the final handoff short. Say what ran, what was reused, what stayed local, what was contributed and what still requires research judgment.
