# Evidence

How to show that a change to the skill made it better, without inventing proof.

## Labels

- `designed-dry-run`: the expected behavior written in `examples/dry-runs.md`. It says what should happen, not that it did.
- `forward-test`: a fresh session with no memory of the change runs a dry-run prompt and is scored with `examples/benchmark.md`.
- `real-run`: the skill run by the owner on a real recording.

Never label a designed example as a real run, and never fill in a score for a run that did not happen.

## Forward test

1. Pick the scenarios the change touches in `examples/dry-runs.md`.
2. Run each prompt in a new session (a short clip is enough for the pipeline scenarios).
3. Score it with `examples/benchmark.md` and note the gaps.

## Real runs

After a real run, fill `examples/run-log-template.md` and keep the filled log in `local/run-logs/`: it names real videos and sites, so it never enters the repository. Carry only anonymized findings back into the skill: a better threshold for a screen type, a new pitfall, a step that was skipped. Each such change cites the run date in `CHANGELOG.md`.

When several logs agree (for example that `--thr 2.0` drops whiteboard strokes on a certain kind of recording), change the default in `references/pipeline.md` and say which runs it came from.
