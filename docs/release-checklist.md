# Release checklist

- [ ] `python -I tools/validate.py` passes.
- [ ] `python -I tools/validate.py --self-test` passes.
- [ ] `VERSION` and the top `CHANGELOG.md` entry agree, and the entry says why each change was made.
- [ ] Every behavior change has a scenario in `examples/dry-runs.md`; the touched scenarios were forward-tested when the change affects the notes, the questions in step 1 or publishing (`docs/evidence.md`).
- [ ] If the site template changed: one site was built and checked on localhost (short window and phone), and the owner knows which existing sites still hold the old copy (`references/publish.md` § Later changes).
- [ ] `README.md` and `README.zh-CN.md` carry the same sections and links.
- [ ] `git status` shows nothing under `local/`, no `dist/`, no `password.txt`.
- [ ] After the release is merged: tag the merge commit `v<VERSION>` and push the tag (owner approval needed).
