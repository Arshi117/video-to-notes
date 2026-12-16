"""Build an SRT from Whisper segments, applying term corrections.

Usage: python make_srt.py <segments.json> <corrections.json> <out.srt>

corrections.json:
{
  "replace": [["探真", "探针"], ...],                        # safe everywhere, applied in order
  "ranges":  [{"from": "英文", "to": "硬门", "start": 1795, "end": 4560}, ...]  # seconds
}
Put longer phrases before shorter ones that they contain.
"""
import json
import sys

segs = json.load(open(sys.argv[1], encoding="utf-8"))
corr = json.load(open(sys.argv[2], encoding="utf-8"))
replace = corr.get("replace", [])
ranges = corr.get("ranges", [])


def tsec(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


out, n = [], 0
for s in segs:
    t = s["text"].strip()
    if not t:
        continue
    st, en = s["start"], s["end"]
    for a, b in replace:
        t = t.replace(a, b)
    for r in ranges:
        if r["start"] <= st <= r["end"]:
            t = t.replace(r["from"], r["to"])
    # Whisper sometimes stretches a segment over a long silence: cap how long a cue stays up
    en = min(en, st + max(8, len(t) * 0.3))
    n += 1
    out.append(f"{n}\n{tsec(st)} --> {tsec(en)}\n{t}\n")

with open(sys.argv[3], "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print(n, "cues written")
