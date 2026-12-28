# Contributing a reusable component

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
