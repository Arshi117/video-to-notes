# Changelog

## 0.3.1 - 2026-12-29

- `README.md` and `README.zh-CN.md` say that the skill is built for Claude Code and has not been tested on other agents, such as Codex or Gemini CLI (owner decision, 2026-12-29).
- Install section: an automatic install comes first, a prompt to paste into Claude Code that clones or updates the skill, checks the requirements, asks before installing anything and leaves the Cloudflare login to the user. The manual steps follow it (owner request, 2026-12-29).

## 0.3.0 - 2026-12-19

Figures in the 🔍 blocks, and a check that nothing is dropped silently (owner requests, from a real run on 2026-12-18). Figures: some ideas, such as a branch conflict or the order of tasks, are clearer drawn than described.

- `references/figures.md`: when a figure helps, the markup for still and step-by-step figures, the drawing rules and the check.
- Site template: styles for figures in light and dark, sideways scrolling on a phone, and a step player (autoplay while visible, pause, back and forward; no autoplay when the reader turned animation off).
- `build.mjs` stops on a figure that is not closed, holds a blank line or has steps without captions, because Markdown then shows its source as text.
- `references/notes-format.md`: how to write bold next to Chinese punctuation. The same run left 15 paragraphs with literal `**`.
- Omission list (owner decision, 2026-12-19): `<video name>_省略清单.md` beside the `.srt` names what the notes leave out on purpose. In the same run two spoken remarks were dropped without a trace, and the owner found them, not the check: step 8 looked only at form, and "nothing skipped" spoke only of the frames. Step 8 now goes through the transcript minute by minute, and remarks that have nothing to do with the subject go on the list instead of into the notes.
- Sites already made keep their old copy of the template: `references/publish.md` § Later changes.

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
