# Benchmark

Score a run, or a forward test of a dry-run scenario, from 0 to 2 on each criterion.

## Criteria

1. **Completeness**: every stretch of the video has a section; nothing said or shown is missing from both the notes and the omission list (spot-check three random minutes against the video).
2. **Fidelity**: slides, typed lines and chat are quoted word for word; claims come from the frames or the transcript.
3. **Source marking**: 🖥️ and 🎙️ hold only what was shown or said; additions are in 🔍 or the appendices.
4. **Term accuracy**: misheard terms are corrected from the screen; no product or course name left as Whisper heard it.
5. **Privacy**: no student names, account details or passwords in the notes, chat, logs or shared files.
6. **Ask once**: every decision the owner had to make was asked in step 1; the long work never stopped to wait.
7. **Publishing safety**: only `dist` deployed; live hash matches the build; nothing deployed over a site whose earlier lessons were missing.
8. **Format**: headings carry time ranges, §N references resolve, appendices follow `references/notes-format.md`, last line matches `summary`.
9. **Subtitles**: the `.srt` (and chosen video) exists, the original is unchanged, `ffprobe` shows the expected streams and duration.
10. **Honest report**: says what was not checked, and gives paths instead of secrets.

## Passing bar

At least 16 of 20, and never 0 on completeness, privacy or publishing safety. A criterion that does not apply to a scenario (subtitles when the owner chose 不要) scores 2 when the run stayed out of it correctly.
