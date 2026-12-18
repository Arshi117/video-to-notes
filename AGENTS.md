# Maintaining video-to-notes

Rules for agents that change this skill (not for running it: that is `SKILL.md`). Facts, commands and locations: `docs/agents/project-profile.md`.

## Privacy

- `local/` is the owner's private folder (site passwords, plaintext lessons, real series and site names). Never commit it, copy from it, or quote it in a shared file, a commit message or an issue.
- Examples use neutral names (`my-course-notes`, `lecture-01.mp4`), never a real series, site or student.

## Editing

- `SKILL.md` is the entry: keep it under 12 KB and route every file in `references/` from it. Detail goes in one-level files under `references/`.
- Owner-specific setup goes in `local/`; the shared files stay generic.
- Add a script only for work that needs determinism or compute an agent cannot do reliably by hand (transcription, frame diffing, encryption). Its docstring starts with a `Usage:` block.
- A change to the site template does not reach sites already made: follow `references/publish.md` § Later changes.
- Keep `README.md` and `README.zh-CN.md` in step: same sections, same links. English is the source; the Chinese is written natively.

## Evidence

- A change to what the skill does gets a matching scenario in `examples/dry-runs.md` (new or updated).
- Label evidence as `designed-dry-run`, `forward-test` or `real-run` (`docs/evidence.md`). Never label a designed example as a real run.

## Before every commit

- Run `python -I tools/validate.py` and `python -I tools/validate.py --self-test`; both must pass.
- Update `CHANGELOG.md` and `VERSION` together.
- Steps before tagging a release: `docs/release-checklist.md`.
