# Run log template

Copy this to `local/run-logs/<date>.md` after a run (`docs/evidence.md`). Filled logs name real videos and sites, so they stay in `local/`; only anonymized findings go back into the skill.

```yaml
date:
evidence_type: "forward-test | real-run"
skill_version:            # from VERSION
scenario:                 # a heading in examples/dry-runs.md, or "new"
recording:
  kind: "slides | whiteboard | typed live | demo | mixed"
  duration:
  resolution:
  parts:
pipeline:
  transcribe_device: "cuda | cpu"
  transcribe_minutes:
  frames_thr:
  end_state: "yes | no"
  sheets:
  corrections_added:
cost:
  tokens:                 # from /usage or the app, if known
  wall_clock:
notes:
  sections:
  characters:
score:                    # examples/benchmark.md, per criterion and total
found_later:              # anything missed or wrong, found after the run
follow_up_changes:        # what to change in the skill, anonymized
```
