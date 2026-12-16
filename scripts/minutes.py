"""Merge Whisper segments into one transcript line per minute, and report gaps.

Usage: python minutes.py <segments.json> <transcript_min.txt> [gap_seconds=20]
Each line: "[h:mm:00] text text ..."; read a stretch with grep "^\\[1:2[0-9]".
"""
import json
import sys
from collections import OrderedDict

segs = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
gap = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0

by_min = OrderedDict()
prev_end = 0.0
for s in segs:
    text = s["text"].strip()
    if not text:
        continue
    if s["start"] - prev_end > gap:
        print(f"gap {prev_end:.0f}s -> {s['start']:.0f}s ({s['start'] - prev_end:.0f}s without speech)")
    prev_end = s["end"]
    m = int(s["start"] // 60)
    by_min.setdefault(m, []).append(text)

with open(out, "w", encoding="utf-8") as f:
    for m, texts in by_min.items():
        f.write(f"[{m // 60}:{m % 60:02d}:00] {' '.join(texts)}\n")
print(len(by_min), "minutes written")
