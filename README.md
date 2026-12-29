**English** | [简体中文](README.zh-CN.md)

# video-to-notes

A [Claude Code](https://claude.com/claude-code) skill that turns lecture, course or talk recordings into:

- **Chinese subtitles**: a corrected `.srt`, and optionally a new video with soft or burned-in subtitles (the original is never changed);
- **very detailed notes**, in time order, written by reading the video frame by frame against the transcript, so nothing said or shown is missed; what is left out on purpose (small talk, politics) is named in a separate list with its time;
- **a notes website** on Cloudflare Pages, public or password-protected, one site per series.

It is made for videos you would otherwise rewatch: courses, technical talks, experience sharing. Each section of the notes carries its time range, so you can jump back to the exact moment in the video.

> **Built for Claude Code.** It has only been used there. Other agents, such as Codex or Gemini CLI, have not been tested, and some steps use Claude Code's own tools, so they may not work as written.

## What the notes look like

Each section has up to three blocks, so you always know whose words you are reading:

- 🖥️ **On screen**: slides word for word, whiteboard drawings, typed code, web pages, demos;
- 🎙️ **What the speaker said**: in order, with examples and numbers;
- 🔍 **Explanations**: background, corrections and answers added by the note-taker (the AI), kept apart from the speaker's words, with still or step-by-step figures where a picture explains it better.

Every episode ends with a summary diagram, a glossary, a worked example, ready-to-use prompt templates and a self-check list.

## How it works

1. Probe the video and ask all questions up front (subtitled video? site name? public or private? password?), so the long work never stops to wait.
2. Transcribe locally with Whisper (`large-v3-turbo`): on an NVIDIA GPU if there is one, otherwise on the CPU.
3. Extract one frame per second, drop near-duplicates, and tile the rest into 2×2 contact sheets with timestamps.
4. Read every sheet in order against the transcript; text on screen corrects words Whisper misheard.
5. Build the subtitles (and the subtitled video if asked for).
6. Write the notes, check them, build the site, deploy it and verify the live page.

## Requirements

| For | Needs |
|---|---|
| Running the skill | Claude Code |
| Audio, frames, subtitles | [ffmpeg](https://ffmpeg.org/) (with `ffprobe`) on `PATH` |
| Transcription | Python 3, `openai-whisper`, `torch`, `numpy`, `Pillow` |
| Building the site | Node.js 18+ |
| Publishing (optional) | A Cloudflare account; run `npx wrangler@4 login` once |

```bash
pip install -U openai-whisper numpy Pillow
```

**GPU or CPU.** With an NVIDIA GPU, install the CUDA build of PyTorch (see [pytorch.org](https://pytorch.org/get-started/locally/)); an RTX 4070 transcribes 3 hours of audio in about 10–15 minutes. Without one, the script falls back to the CPU automatically, which works but is slow (often slower than the video's own length). For a quick CPU run you can pick a smaller model with the `WHISPER_MODEL` environment variable, e.g. `WHISPER_MODEL=small`, at some cost in accuracy.

## Install

### Automatic (recommended)

Copy this prompt into Claude Code, and Claude installs the skill and what it needs:

```text
Install the video-to-notes skill for me from https://github.com/Arshi117/video-to-notes

1. Put it at ~/.claude/skills/video-to-notes (on Windows: .claude\skills\video-to-notes in my user folder) with git clone. If that folder already exists and is this repository, update it with git pull instead; if it is anything else, stop and ask me. Never delete or overwrite its local/ folder.
2. Read the Requirements section of its README.md and check what this computer already has: ffmpeg and ffprobe, Python 3, openai-whisper, torch, numpy, Pillow, Node.js 18+.
3. Show me what is missing and how you would install it, and wait for my yes before installing anything. If I have an NVIDIA GPU, use the CUDA build of PyTorch, with the command from pytorch.org.
4. Check the result: SKILL.md is in place, ffmpeg, ffprobe and node run, Python can import whisper, torch, numpy and PIL, and tell me whether torch can use the GPU.
5. Do not log in to Cloudflare for me. Tell me that publishing a notes website needs a Cloudflare account and that I run `npx wrangler@4 login` once myself.
6. Finish with a short summary: what you installed, what is still missing, that I should restart Claude Code, and how to run the skill.
```

To update later, paste the same prompt again.

### Manual

Install what [Requirements](#requirements) lists, then put this folder at `~/.claude/skills/video-to-notes` (on Windows: `C:\Users\<you>\.claude\skills\video-to-notes`).

With git:

```bash
git clone https://github.com/Arshi117/video-to-notes.git ~/.claude/skills/video-to-notes
```

Update later with `git pull` inside that folder. Or download the ZIP and unzip it there. Restart Claude Code afterwards.

## Use

The skill only runs when you call it:

```
/video-to-notes <video path, several paths, or a folder> [lesson id]
```

Examples:

```
/video-to-notes "D:\videos\lecture-01.mp4"
/video-to-notes "D:\videos\my-series"
```

Claude asks its questions once at the start, then runs the whole pipeline. At the end it reports the site address, where the subtitle files and site folder are, and how to rebuild and redeploy after editing a lesson.

## Your own settings (optional)

Put anything that only applies to your machine in a `local/` folder inside the skill folder. Git ignores it, so `git pull` never overwrites it and it is never pushed.

- `local/local.md`: series that already have a site of their own (where it is, how to name lessons, how to deploy), your own output folders, other house rules. The skill reads it first; for anything it does not mention, the defaults apply.
- `local/corrections.json`: your growing list of words Whisper mishears. The skill starts from it and adds new ones.
- `local/sites.md`: created by the skill. A table of every notes site you published: series, address, password (`public` for a public site) and site folder (the site's source files, needed to add a video later). When you run the skill on a new video, it compares the video's title and folder with the series names; if the video looks like part of a series you already published, it asks whether to add it to that site instead of making a new one.
- `local/sites/<site name>/`: where the skill puts each new site's source folder (plaintext notes and password). It survives the session and is never uploaded.

`local/sites.md` and `local/sites/` hold plaintext passwords and notes, so they stay on your machine: the skill checks that git ignores them, never shows the passwords in chat and never copies them anywhere else.

Without a `local/` folder the skill simply uses its defaults.

## Token cost

It uses **a lot** of tokens, mainly because:

- **it looks at many images**: to catch slides and whiteboards, the model reads every contact sheet, and images cost far more than text. A 20-minute video means roughly 30–40 sheets; a 3-hour lecture means several hundred, adding up to hundreds of thousands of tokens;
- it reads the full transcript next to the frames;
- the notes are long by design (a 20-minute video gives over ten thousand Chinese characters);
- there are many steps and tool calls.

What it already does to save tokens: transcription runs locally (no tokens), near-duplicate frames are dropped, and four frames share one image.

## Privacy and safety

- Working files (audio, frames) go to Claude Code's scratchpad, not next to your videos.
- Only the built `dist` folder is deployed. The site folder holds the plaintext notes and `build/password.txt`: keep it out of git repositories and shared drives.
- A private site encrypts its content, but the page itself is public: a short password only stops casual visitors, because the page can be downloaded and guessed offline.
- Names of students and accounts seen on screen are left out of the notes.

## Folder layout

```
SKILL.md                 the skill's instructions for Claude
references/              step details: pipeline, reading, notes format, figures, publishing, corrections
scripts/                 transcribe.py, minutes.py, frames.py, make_srt.py, new_site.py
assets/site/             the notes-site template and its build script
AGENTS.md                rules for agents that change the skill
docs/                    maintainer docs: project profile, evidence rules, release checklist
examples/                dry-run scenarios, scoring rubric, run-log template
tools/validate.py        repository checks; run before every commit
CHANGELOG.md, VERSION    what changed in each version, and why
```

`assets/site/build/vendor/marked.min.js` is [marked](https://github.com/markedjs/marked) (MIT license).

## Contributing

This skill is still being polished, and ideas are welcome:

- try it on a course or video you need to rewatch, and open an Issue when something does not work well;
- discuss the notes themselves: format, level of detail, what to keep or drop, what makes review easier;
- suggest ways to **save tokens without losing quality**.

Pull requests are welcome too.
