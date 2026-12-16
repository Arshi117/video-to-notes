"""Transcribe a lecture's audio with local Whisper, on the GPU when there is one.

Usage: python transcribe.py <audio.wav> <segments.json> ["term1,term2,..."]
       python transcribe.py --jobs jobs.json ["term1,term2,..."]
jobs.json is a list of [audio.wav, segments.json] pairs: several videos share one model load.
Writes a JSON list of {start, end, text} segments (seconds) per audio file.

Runs on CUDA when an NVIDIA GPU and the CUDA build of torch are present, otherwise on the CPU
(much slower). Set WHISPER_MODEL to use another model, e.g. "small" for a quick CPU run.
"""
import json
import os
import sys
import time

import torch
import whisper

if sys.argv[1] == "--jobs":
    jobs = json.load(open(sys.argv[2], encoding="utf-8-sig"))
    terms = sys.argv[3] if len(sys.argv) > 3 else ""
else:
    jobs = [[sys.argv[1], sys.argv[2]]]
    terms = sys.argv[3] if len(sys.argv) > 3 else ""
prompt = "以下是一堂中文课程，使用简体中文。" + (f"涉及 {terms}。" if terms else "")

device = "cuda" if torch.cuda.is_available() else "cpu"
name = os.environ.get("WHISPER_MODEL", "large-v3-turbo")
print(f"model {name} on {device}" + ("" if device == "cuda" else " (no CUDA GPU found: this will be slow)"), flush=True)
model = whisper.load_model(name, device=device)
for wav, out in jobs:
    t = time.time()
    r = model.transcribe(
        wav,
        language="zh",
        fp16=(device == "cuda"),  # fp16 is not supported on the CPU
        initial_prompt=prompt,
        condition_on_previous_text=False,  # stops Whisper repeating one line for minutes
        temperature=(0.0, 0.2, 0.4),
        no_speech_threshold=0.6,
        verbose=False,
    )
    segs = [{"start": s["start"], "end": s["end"], "text": s["text"].strip()} for s in r["segments"]]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(segs, f, ensure_ascii=False, indent=0)
    print("done", len(segs), "segments in", round(time.time() - t), "s")
