---
name: video-to-notes
description: "Turns one or more lecture, course or talk recordings into Chinese subtitles (and, if the owner wants, new subtitled videos) and very detailed chronological notes, read frame by frame against the transcript, then publishes the notes as a public or password-protected website, one site per series. Manual only: run it with /video-to-notes <video paths or folder> [lesson id]. (视频转笔记, 加字幕, 整理课程笔记, 笔记网站)"
disable-model-invocation: true
argument-hint: "<video paths or folder> [lesson id, e.g. e3]"
---

# Video to notes

Turn recordings into three things: Chinese subtitles (and new subtitled videos if the owner wants them), notes that miss nothing said or shown, and a live notes website. The owner reads the notes instead of rewatching, so a skipped minute is a lost lesson: completeness beats brevity, and every claim in the notes must come from the frames or the transcript.

## Inputs and outputs

- **Inputs**: one or more video paths, or a folder of videos (in the order the owner gave them, or by filename); optionally a lesson id (second argument; otherwise use the next free id in the site's `lessons.json`); the previous lesson of the same site, if there is one, as the style model.
- **Outputs**:
  - the `.srt` for every video, always (the notes need the transcript anyway). If the owner wants them (asked in step 1), a **new** subtitled video too. Originals are never changed. A recording split into parts (p1, p2, …) gets one file per part, suffixed `_p1`, `_p2`. They go in a folder `<video dir>/<series>_字幕/` holding `<video name>_中文字幕.srt` / `.mp4`, where the video name drops any prefix all the videos share. If that folder cannot be written (a sandbox or read-only drive), write them to the working directory and tell the owner.
  - the omission list: `<video name>_省略清单.md` beside the `.srt`, naming what was left out of the notes on purpose, when and why.
  - the notes: one `lessons/<id>.md` per video in the site folder, plus its entry in that site's `lessons.json`, built and deployed. There is no other copy of the notes (no `_笔记.md` beside the videos, no claude.ai artifact) unless the owner asks for one, so there is only one place to edit.
- **Working files** (audio, frames, sheets, logs) go in the session scratchpad, never next to the videos.

## Local config

The owner's own setup lives in `local/` inside this skill folder, which git ignores, so the shared skill stays generic. Before step 1, check for it:

- `local/local.md`: read it first when it exists. It can name series that already have a site of their own (where it lives, its project name, its `lessons.json` rules), output folders and file names for a series, and any other house rules. For a series it covers, its instructions replace the matching defaults in this skill and its references; everything it does not mention follows the defaults.
- `local/corrections.json`: the owner's own misheard-terms list (same format as `references/corrections.json`); start from it instead of the example when it exists, and add the new terms you confirm to it at the end.
- `local/sites.md`: the owner's private register of every notes site: 系列, 网站, 密码, 网站文件夹. Step 1 uses it to recognise a series that already has a site; step 9 updates it (publish.md § Site register).
- `local/sites/<project>/`: where new site folders go, named after the Pages project (publish.md § New site).

No `local/` folder: run everything with the defaults. Never copy anything from `local/` into the shared files, a commit or the notes.

## Flow

Keep a task list with these steps. Each step's details are in the reference named; read it when you reach that step. With several videos, run each step for all of them before the next step (see pipeline.md, "Several videos").

1. **Probe, then ask once.** `ffprobe` each video: duration, streams, resolution. A recording that already has a subtitle stream: extract it (`-map 0:s:0`) and skip transcription. Then, before any long step starts, ask everything the owner needs to decide in one AskUserQuestion call, in Chinese, so the hours of work after it never stop to wait. Skip any question the owner already answered in the request.
   - **Subtitled video.** No subtitle stream: "要不要输出带中文字幕的新视频？" Options: 软字幕（推荐，可开关，几分钟，画质不变）/ 硬字幕（烧进画面，任何播放器都显示，要重新编码，4K 约需数小时）/ 都要 / 不要，只要笔记和 .srt. Already has subtitles: "视频已有字幕，要不要再输出一个用修正后字幕的新视频？" Options: 不要（推荐）/ 软字幕 / 硬字幕.
   - **Series match.** First look for an existing site of this series (publish.md § Find the series' site). When one matches, ask: "这个视频看起来属于「<系列>」，已有网站 <address>，要整理进这个网站吗？" Options: 加到已有网站（推荐）/ 新建一个网站. Never add to an existing site without this answer.
   - **The website**, only when no site matched or the owner chose 新建一个网站 (then ask right after, still before any long step): the site name and 公开/私密, and right after that the password when the answer is 私密. The questions, suggested names and the weak-password warning are in [references/publish.md](references/publish.md).

   Record the answers in the task list; steps 6 and 9 follow them.
2. **Transcribe.** Extract 16 kHz mono audio and run `scripts/transcribe.py` (local Whisper, on the NVIDIA GPU when there is one, else on the CPU, which is several times slower; `--jobs` for several videos with one model load). Long runs go in the background. → [references/pipeline.md](references/pipeline.md)
3. **Minutes file.** `scripts/minutes.py` merges segments into one line per minute, the unit you read the transcript in.
4. **Frames.** `scripts/frames.py` extracts 1 frame per second, drops near-duplicates and builds 2×2 contact sheets with a timestamp on each tile. Screens where text is typed live need `--thr 8 --end-state`. → [references/pipeline.md](references/pipeline.md)
5. **Read everything, in order.** Every sheet, from the first to the last, together with the matching minutes of the transcript. Append what each sheet shows to `visual_log.md` as you go (slides word for word, typed lines, whiteboard contents, code, web pages, chat questions, demos), so the log survives a context reset. Small text you cannot read on a sheet: crop the original frame at full resolution. Collect misheard terms into a corrections list as you meet them. → [references/reading.md](references/reading.md)
6. **Subtitles.** `scripts/make_srt.py` builds the SRT from the segments with your corrections. Then do what the owner chose in step 1:
   - **软字幕**: mux the SRT into a new video as a Chinese track (streams copied, so minutes not hours, picture untouched);
   - **硬字幕**: burn it into the picture, in the background (re-encodes the whole video);
   - **不要**: stop at the SRT.

   Check every new video with `ffprobe`: video and audio present (plus a `zho` subtitle stream for 软字幕), same duration as the original. → [references/pipeline.md](references/pipeline.md)
7. **Write the notes** straight into the site's `lessons/<id>.md` (scaffold a new site first, publish.md § New site, steps 1–3), in chunks of about 30 minutes, re-reading that stretch of the transcript before each chunk, in the format of [references/notes-format.md](references/notes-format.md). Where a 🔍 block explains a flow, a comparison or a change over time, add a still or step-by-step figure: [references/figures.md](references/figures.md). Then the closing summary and appendices.
8. **Check the notes against the transcript**, then their form. Go through the minutes file from the first minute to the last: every remark is either in the notes or on the omission list ([references/notes-format.md](references/notes-format.md) § Omission list). The frames cannot catch a spoken remark that was dropped; only this pass does. Then the form: code fences balanced, every section heading carries its time range, no student names, cross-references (§N) point at the right sections, the last line is the one-line summary and matches `summary` in `lessons.json`.
9. **Publish.** Build, check the layout and every figure on localhost (short window and phone), deploy only `dist`, compare the live page's hash with the build, then record the site in `local/sites.md`. → [references/publish.md](references/publish.md)
10. **Report** in Chinese: the site address; where the subtitle files are; where the site folder is, and that the password is in `local/sites.md` (give the path, not the password); the commands to rebuild and redeploy after an edit; what the notes cover; where the omission list is and what kinds of things are on it; and what was not checked.

## Rules

- **Two sources, one truth.** The transcript says what was said; the frames say what was shown. Where Whisper is unsure, the slide, typed line or whiteboard on screen at that second decides the word.
- **Nothing skipped.** Read every sheet even when the screen looks static: a slide that stays up for ten minutes is still read once, and a quick flip through slides still gets logged. Speech counts as much as the screen: a remark is written up, or left out on purpose and put on the omission list. Never drop one silently.
- **Leave out**, and put on the omission list: remarks that have nothing to do with the subject (your judgement; when in doubt, write it up), political tangents, profanity, private remarks about students, and remarks that run down a group of people. Students' names, project names and account details seen on screen never appear: write 学员. Strong opinions stay, attributed to the speaker.
- **Mark what is yours.** 🖥️ and 🎙️ blocks hold only what was shown or said. Background knowledge, corrections, worked answers and templates you add go in 🔍 blocks or the appendices, so a reader always knows which is the speaker's.
- **Publishing**: deploy only the built `dist` folder (a site folder holds the plaintext lessons and the password); never type a site password into the live site; passwords are written only to `build/password.txt` and `local/sites.md`, never into chat, the notes, a commit or any shared file; `--force` only when creating a Pages project, never on deploy.
- **Windows**: `python -I` ignores `PYTHONIOENCODING`, so your own scripts that print Chinese call `sys.stdout.reconfigure(encoding="utf-8")`. The Bash tool's working directory resets after each call, so start each command with `cd` or use absolute paths.
