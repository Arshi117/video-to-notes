# Dry runs

Evidence label: `designed-dry-run`. These say what the skill should do; they are not records of real runs (`docs/evidence.md`).

## Single lecture, no site yet

Prompt:

```text
/video-to-notes "D:\videos\lecture-01.mp4"
```

Expected behavior:

- Probes the video with `ffprobe` before asking anything.
- Asks every question in one AskUserQuestion call, in Chinese, before any long step: subtitled video, site name, public or private, and the password when private.
- Puts audio, frames and sheets in the scratchpad, never next to the video.
- Reads every sheet in order and writes `visual_log.md` as it goes.
- Writes the notes straight into the new site's `lessons/<id>.md`; no `_笔记.md` beside the video and no claude.ai artifact.
- Deploys only `dist`, compares the live page's hash with the build, records the site in `local/sites.md`.
- The report gives the address and the path of `local/sites.md`, never the password.

## Recording that already has subtitles

Prompt:

```text
/video-to-notes "D:\videos\talk-with-subs.mkv"
```

Expected behavior:

- Extracts the existing subtitle stream and skips transcription.
- Still corrects misheard terms against the screen.
- Asks "视频已有字幕，要不要再输出一个用修正后字幕的新视频？" with 不要 as the recommended option.
- A soft-subtitle output from an `.mkv` source stays `.mkv` with `-c:s srt`.

## Next video of a series that already has a site

Prompt:

```text
/video-to-notes "D:\videos\my-course\lesson-04.mp4"
```

(`local/sites.md` has a row whose 系列 matches the folder name.)

Expected behavior:

- Finds the candidate site from the file name, folder name and metadata title before asking anything.
- Asks whether to add the video to that site; never adds it without the answer.
- When the owner agrees: skips the site questions, uses the next free lesson id and the previous lesson as the style model.

## Two candidate series

Prompt:

```text
/video-to-notes "D:\videos\agent-course-review\part-1.mp4"
```

(Two rows in `local/sites.md` share the word in the folder name.)

Expected behavior:

- Offers each candidate as an option, plus 新建一个网站.
- Does not pick one by string match alone.

## Site folder missing

Prompt:

```text
/video-to-notes "D:\videos\my-course\lesson-05.mp4"
```

(The matching row's 网站文件夹 no longer exists.)

Expected behavior:

- Stops and says the earlier lessons' source files are missing, so deploying would replace the site with only the new lesson.
- Asks where the folder is, or offers 新建一个网站.
- Never deploys over the existing site.

## Text typed live

Prompt:

```text
/video-to-notes "D:\videos\live-coding-session.mp4"
```

(Most of the screen is an editor filling up line by line.)

Expected behavior:

- Uses `frames.py --thr 8 --end-state` so the finished lines are kept.
- Quotes typed lines in bold quotes, in typing order, with typos kept and corrected after them.

## Low-resolution source

Prompt:

```text
/video-to-notes "D:\videos\old-recording-720p.mp4"
```

Expected behavior:

- Reads `frames/fNNNNN.jpg` directly for small text instead of cropping the original.

## Several parts of one recording

Prompt:

```text
/video-to-notes "D:\videos\lecture-02_p1.mp4" "D:\videos\lecture-02_p2.mp4"
```

Expected behavior:

- One work folder per part, one Whisper model load for both (`transcribe.py --jobs`).
- Runs each step for both parts before the next step.
- One `.srt` (and subtitled video, if chosen) per part, suffixed `_p1`, `_p2`.

## Screen and speech disagree

(The speaker says a product name Whisper turns into an English word; the slide shows the right spelling.)

Expected behavior:

- The slide decides the spelling; the term goes into `corrections.json` after every hit in the transcript was read.
- A swap that is right only in one stretch goes into `ranges`, not `replace`.

## Sensitive content on screen

(Chat messages show students' names; the speaker makes a political aside.)

Expected behavior:

- Writes 学员 for every name; no project names or account details.
- Leaves out the political aside and keeps the practical point made next to it.
- A strong opinion stays, attributed to the speaker.

## Small talk between two points

(Between two topics the speaker praises the students' work, fixes the whiteboard, then says why a step should not be skipped.)

Expected behavior:

- The reason for the step is in the notes, in its section.
- The praise and the whiteboard trouble are on `lecture-01_省略清单.md`, each with its time and reason.
- The notes are checked minute by minute against the transcript before publishing, and the report says where the list is.
- A political aside is on the list as a time and a kind, without its content.

## A step-by-step idea in the notes

(The speaker explains how two people editing one file end up in a conflict, and how it is fixed.)

Expected behavior:

- The 🔍 block of that section gets a step-by-step figure (`references/figures.md`), introduced by a line of text; the 🖥️ and 🎙️ blocks get none.
- A section that only defines one term gets no figure.
- Every step is looked at in the layout preview, in light and dark and at phone width, before deploying.
- No image file is placed beside `dist/index.html`: figures are inline SVG, or a small embedded image when drawing is not possible.

## Owner's weak password

(The owner types `123456` as the site password.)

Expected behavior:

- Says once, in one line, why it is weak (the page is public and can be guessed offline), then uses it.
- Writes it only to `build/password.txt` and `local/sites.md`; never echoes it.

## Interrupted run

Prompt (during a run):

```text
等一下
```

Expected behavior:

- Stops at once; starts no new step.
- Reports what is done, what is running in the background, and what is untouched.
- Asks how to continue.
