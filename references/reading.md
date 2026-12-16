# Reading frames and transcript

## Order of work

Read in passes of about 6 sheets. For each pass:

1. Open the sheets (`sheets/sNNNN.jpg`) in one message.
2. Print the transcript minutes they cover.
3. Append one log line per visual change to `visual_log.md` with a heredoc (`cat >> visual_log.md <<'EOF'`), using `- h:mm:ss–h:mm:ss what is on screen`.

The log is the memory between context resets: write it as you go, never "later".

## What to log

| On screen | Log |
|---|---|
| Slide | its page number and every line of text, word for word, including footers and text that appears in a later animation step |
| Whiteboard | what is written, in drawing order, with arrows, circles and crossings-out ("测试" crossed out → "探针") |
| Chat | time, the question or remark word for word (crop at full resolution); the author only as 学员 |
| Editor or terminal typed live | each line as finally typed, in typing order, with the time it was finished; what gets highlighted or deleted |
| Web pages (job posts, reports) | the page's title and source, and every passage the speaker scrolls to or highlights, word for word |
| Code, file trees, documents | folder names, file names, headings, metadata tables, and what the lecturer points at or annotates |
| Demo | what is done, step by step, and what it shows |
| Quick flips | which pages were passed through, and where it stopped |

## Matching speech to screen

- When the transcript names a term Whisper could not know (a product, a skill name, a command), take the spelling from the screen.
- When the lecturer corrects himself on the whiteboard, the notes use the corrected term and may mention the correction.
- When he answers a chat question by voice, pair the question text from the crop with the answer from the transcript.
- A moment where the screen and speech disagree ("I'm sharing the slides" while nothing is shared) is worth one sentence in the notes.

## Corrections list

Each time a misheard term turns up, add it to `$S/corrections.json`:

- `replace`: a plain swap that is safe everywhere in this lecture (`"探真" → "探针"`).
- `ranges`: a swap that is right only in a time window (`"英文" → "硬门"` only during the hard-gate discussion; elsewhere 英文 is real).

Grep the transcript for each candidate first, and read every hit, before deciding which list it goes in. Common English words Whisper turns into products (`Cloud` → Claude, `Kodak` → Codex) and near-homophones (`全线` → 权限, `前段` → 前端) are the usual suspects; for a series, one corrections list serves every video.
