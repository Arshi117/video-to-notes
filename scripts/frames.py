"""Extract 1 fps frames, drop near-duplicates and build 2x2 contact sheets.

Usage:
  python frames.py <video> <workdir> --count [--thr 2.0]   # report how many frames are kept
  python frames.py <video> <workdir> [--thr 2.0]           # build sheets
Optional: --start SEC --duration SEC to work on part of the video.
  --end-state  also keep the last frame before each big change. Use it for screens where text is
               typed live (an editor, a terminal): each second differs a little, and the frame just
               before the switch is the one that holds the finished text. Pair it with --thr 8.

Writes <workdir>/frames/fNNNNN.jpg (frame N = second N-1 of the window),
<workdir>/sheets/sNNNN.jpg and <workdir>/sheets/index.json.
Each tile is labelled with its timestamp in the video.
"""
import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("workdir")
ap.add_argument("--thr", type=float, default=2.0, help="percent of pixels that must change")
ap.add_argument("--count", action="store_true")
ap.add_argument("--start", type=float, default=0.0)
ap.add_argument("--duration", type=float, default=None)
ap.add_argument("--end-state", action="store_true", help="also keep the last frame before each jump")
a = ap.parse_args()

fdir = os.path.join(a.workdir, "frames")
os.makedirs(fdir, exist_ok=True)
if not any(f.endswith(".jpg") for f in os.listdir(fdir)):
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.start)]
    if a.duration:
        cmd += ["-t", str(a.duration)]
    cmd += ["-i", a.video, "-vf", "fps=1,scale=1600:-2", "-q:v", "3", os.path.join(fdir, "f%05d.jpg")]
    print("extracting frames ...", flush=True)
    subprocess.run(cmd, check=True)

files = sorted(f for f in os.listdir(fdir) if f.endswith(".jpg"))


def small(p):
    return np.asarray(Image.open(p).convert("L").resize((320, 180)), dtype=np.int16)


def changed(x, y):
    return (np.abs(x - y) > 24).mean() * 100 > a.thr


keep, last, prev = set(), None, None
for i, f in enumerate(files):
    cur = small(os.path.join(fdir, f))
    if a.end_state and prev is not None and changed(cur, prev):
        keep.add(i - 1)  # the finished state just before the jump
    if last is None or changed(cur, last):
        keep.add(i)
        last = cur
    prev = cur
if a.end_state and files:
    keep.add(len(files) - 1)
kept = sorted(keep)
print("frames", len(files), "kept", len(kept), "sheets", (len(kept) + 3) // 4)
if a.count:
    raise SystemExit


def ts(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


sdir = os.path.join(a.workdir, "sheets")
os.makedirs(sdir, exist_ok=True)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
except OSError:
    font = ImageFont.load_default()
TW, TH = 800, 450
index = []
for n in range(0, len(kept), 4):
    group = kept[n:n + 4]
    sheet = Image.new("RGB", (TW * 2, TH * 2), "black")
    labels = []
    for k, i in enumerate(group):
        im = Image.open(os.path.join(fdir, files[i])).convert("RGB").resize((TW, TH))
        label = ts(a.start + i)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 120, 32], fill="yellow")
        d.text((6, 2), label, fill="black", font=font)
        sheet.paste(im, ((k % 2) * TW, (k // 2) * TH))
        labels.append(label)
    name = f"s{n // 4:04d}.jpg"
    sheet.save(os.path.join(sdir, name), quality=88)
    index.append({"sheet": name, "times": labels, "frames": [files[i] for i in group]})
with open(os.path.join(sdir, "index.json"), "w", encoding="utf-8") as f:
    json.dump(index, f, indent=0)
print("sheets written to", sdir)
