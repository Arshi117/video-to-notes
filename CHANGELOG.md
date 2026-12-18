# Changelog

## 0.2.0 - 2026-12-18

Added a maintainer layer, so changes to the skill can be checked instead of judged by feel (owner decision, 2026-12-18).

- `AGENTS.md` (and `CLAUDE.md` pointing to it): rules for agents that change the skill: privacy of `local/`, where detail goes, when a script is justified, README parity, the pre-commit checks.
- `docs/agents/project-profile.md`: commands, locations and vocabulary for maintainers.
- `docs/evidence.md`: evidence labels (designed-dry-run, forward-test, real-run), how to forward-test, and how real runs feed anonymized findings back into the defaults.
- `docs/release-checklist.md`: steps before tagging a release.
- `examples/dry-runs.md`: twelve scenarios with expected behavior; `examples/benchmark.md`: a 10-criterion rubric with hard zeros on completeness, privacy and publishing safety; `examples/run-log-template.md`: a run log kept in `local/run-logs/`.
- `tools/validate.py`: a standard-library validator with `--self-test`, which plants each fault it checks for in a temporary copy and confirms it is caught.

## 0.1.0 - 2026-12-16

- First version: subtitles, frame-by-frame notes and a notes website per series, with private settings in a git-ignored `local/` folder and a site register in `local/sites.md`.
