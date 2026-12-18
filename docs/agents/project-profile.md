# Project profile

Sourced facts for agents working on this repository. `AGENTS.md` rules outrank this file.

## Purpose

A Claude Code skill that turns lecture, course or talk recordings into corrected Chinese subtitles, very detailed chronological notes (read frame by frame against the transcript) and a notes website on Cloudflare Pages, one site per series. It runs only when the owner calls `/video-to-notes`.

## Commands

| Task | Command |
| --- | --- |
| Validate the repository | `python -I tools/validate.py` |
| Check that the validator catches planted faults | `python -I tools/validate.py --self-test` |
| Build a notes site (from a site folder) | `node build/build.mjs` |
| Unencrypted layout preview | `node build/build.mjs --preview <folder outside the site>` |

The validator uses only the Python standard library. It checks required files, `SKILL.md` frontmatter and size, that every reference and script is routed and every routed path exists, that scripts compile and document their usage, `VERSION` against `CHANGELOG.md`, README parity, that JSON parses, that `local/` is ignored and nothing private is tracked, and privacy patterns in tracked files (emails, user-profile paths, concrete `pages.dev` addresses, and any series, site or password listed in the owner's `local/sites.md`, read locally and never printed).

There is no CI: these local runs are the gate.

## Locations

| Artifact | Location |
| --- | --- |
| Skill entry | `SKILL.md` |
| Step details (source of truth) | `references/*.md`, `references/corrections.json` |
| Pipeline scripts | `scripts/*.py` (run with `python -I`) |
| Site template | `assets/site/index.html`, `assets/site/build/build.mjs`; each site folder keeps its own copy |
| READMEs | `README.md` (English, source), `README.zh-CN.md` |
| Scenarios, rubric, run log | `examples/dry-runs.md`, `examples/benchmark.md`, `examples/run-log-template.md` |
| Evidence rules, release steps | `docs/evidence.md`, `docs/release-checklist.md` |
| Maintainer tool | `tools/validate.py` |
| Version and release notes | `VERSION`, `CHANGELOG.md`; releases are git tags `v<VERSION>` |
| Owner's private config and sites | `local/` (git-ignored; never read into shared files) |

## Vocabulary

- **Sheet**: a 2×2 contact sheet of de-duplicated frames, each tile labelled with its second in the video.
- **Minutes file**: the transcript merged into one line per minute.
- **Visual log**: `visual_log.md`, the running record of what each sheet shows; it survives a context reset.
- **Blocks**: 🖥️ shown on screen, 🎙️ said by the speaker, 🔍 added by the note-taker.
- **Site folder**: a site's plaintext lessons, `lessons.json`, `site.json` and `build/password.txt`. Only its `dist/` is deployed.
- **Site register**: `local/sites.md`, the owner's table of every site.
- **Evidence labels**: designed-dry-run, forward-test, real-run.

## Not applicable

- Cross-agent portability: the skill relies on Claude Code tools (AskUserQuestion, the scratchpad, the browser preview) by design.
- Automatic triggering: the skill is manual only (`disable-model-invocation: true`), so there is no trigger tuning.
- Long human guides: the notes site is the product people read.
