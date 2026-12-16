# Pipeline commands

All scripts are in `<skill dir>/scripts/`. Run them with `python -I`. `$S` is the scratchpad, `$V` the video.

- `-I` ignores `PYTHONIOENCODING`, so a script of your own that prints Chinese starts with `sys.stdout.reconfigure(encoding="utf-8")`; otherwise it dies on the first character with a cp1252 `UnicodeEncodeError`.
- A JSON file written by PowerShell (`Out-File`, `Set-Content -Encoding utf8`) starts with a BOM: open it with `encoding="utf-8-sig"`.

## Several videos

Give each video its own work folder (`$S/v1`, `$S/v2`, … in the order the owner listed them) and keep a `videos.json` that maps each id to its path and display name. Run every step for all videos before the next step, so the GPU and the reading are batched: one Whisper model load for all transcripts (`transcribe.py --jobs`), then all frames, then all reading.

## 1. Probe

```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,width,height:format=duration -of compact "$V"
```

A subtitle stream already present: `ffmpeg -v error -i "$V" -map 0:s:0 "$S/existing.srt"`, then read it instead of transcribing (still correct its terms).

## 2. Transcribe

```bash
ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 16000 "$S/audio.wav"
python scripts/transcribe.py "$S/audio.wav" "$S/segments.json" "<comma-separated course terms>"
# several videos, one model load: jobs.json = [["$S/v1/audio.wav", "$S/v1/segments.json"], ...]
python scripts/transcribe.py --jobs "$S/jobs.json" "<terms>"
```

- Model `large-v3-turbo`, on CUDA when an NVIDIA GPU is present (an RTX 4070 does 3 h of audio in about 10–15 min; needs the CUDA build of torch, not the CPU wheel), else on the CPU (works, but expect it to take longer than the video itself). Run it in the background.
- The third argument goes into Whisper's initial prompt: product names and course terms (Claude Code, Codex, AGENTS.md, skill, 探针…) cut the misheard-term list a lot. Take them from the previous lesson's glossary and the first slides.
- `condition_on_previous_text=False` is set on purpose: with it on, Whisper repeats one line for minutes.
- Check the result: segment count, any gap longer than 20 s (`scripts/minutes.py` prints them), and no Traditional characters.

## 3. Minutes file

```bash
python scripts/minutes.py "$S/segments.json" "$S/transcript_min.txt"
grep "^\[1:2[0-9]" "$S/transcript_min.txt"     # read 1:20–1:29
```

## 4. Frames and contact sheets

```bash
python scripts/frames.py "$V" "$S" --count            # extract + report how many frames a threshold keeps
python scripts/frames.py "$V" "$S" --thr 2.0          # build sheets/sNNNN.jpg + sheets/index.json
```

- Extraction is 1 fps scaled to 1600 px wide (`frames/fNNNNN.jpg`; a 4K AV1 recording of 3 h takes about 10–20 min, so run it in the background). Re-runs reuse existing frames.
- `--thr` is the percentage of pixels that must change for a frame to count as new. 2.0 kept about 1 in 7 frames for a slide + whiteboard + Discord lecture (≈350 sheets for 2:42). Raise it if the sheet count is far above 400; lower it if whiteboard strokes are being dropped.
- `sheets/index.json` lists each sheet's four timestamps: use it to find the sheet for a given time.
- **Text typed live** (an editor or terminal filling up line by line): every second differs a little, so a plain threshold keeps a frame per keystroke burst and still misses the finished line. Use `--thr 8 --end-state`, which also keeps the last frame before each jump; for a 35-minute typed talk that is about 96 sheets.
- **Low-resolution source** (under 1280 px wide): the 1600 px frames are already larger than the source, so read `frames/fNNNNN.jpg` directly (file N is second N-1) instead of cropping.

## 5. Full-resolution crop

The timestamp on a tile is the frame's second. ffmpeg's `-ss T` lands one frame early, so seek to the tile's second **+ 1**:

```bash
ffmpeg -v error -y -ss 2763 -i "$V" -frames:v 1 \
  -vf "crop=iw*0.24:ih*0.92:iw*0.76:ih*0.04,scale=iw*0.6:-1" "$S/crops/hi_2763.png"
```

The crop above is the right-hand Discord chat column; change `crop=w:h:x:y` (fractions of the frame) for other regions.

## 6. Subtitles

Write the corrections you collected into `$S/corrections.json` (start from `local/corrections.json` when it exists, else `references/corrections.json`), then:

```bash
python scripts/make_srt.py "$S/segments.json" "$S/corrections.json" "<out dir>/<name>_中文字幕.srt"
ffmpeg -v error -y -i "$V" -i "<srt>" -map 0 -map 1 -c copy -c:s mov_text \
  -metadata:s:s:0 language=zho -metadata:s:s:0 title="中文字幕" "<out dir>/<name>_中文字幕.mp4"
ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of compact "<mp4>"
```

`-c copy` keeps the original video and audio untouched (no re-encode, takes seconds). Expect video + audio + `mov_text` with `language=zho`, and a `format=duration` equal to the original's. Write to the scratchpad first and move the file into place only when ffmpeg exits 0, so a failed run never leaves a broken video behind.

- **Several parts** (p1, p2, …): one SRT and one subtitled video per part, each from its own transcript.
- **Source is not MP4** (`.mkv`, `.mov`) or ffmpeg refuses a stream in MP4: output `.mkv` with `-c:s srt` instead of `mov_text`.
- **Burned-in subtitles** (硬字幕, when the owner chose it in step 1; for players and phones that ignore soft tracks): this re-encodes, so it takes about as long as the video plays or longer at 4K. Run it in the background:
  ```bash
  ffmpeg -v error -y -i "$V" -vf "subtitles='<srt with / and escaped :>':force_style='FontName=Microsoft YaHei,FontSize=20'" \
    -c:v libx264 -crf 20 -preset medium -c:a copy "<out dir>/<name>_中文字幕_硬字幕.mp4"
  ```
  On Windows, write the SRT path in the filter as `D\:/videos/…/x.srt` (escape the drive colon).
