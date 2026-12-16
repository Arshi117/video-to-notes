# Local config (example)

Copy this folder to `local/` (git ignores it) and edit it for your own machine.
The skill reads `local/local.md` before it starts. Anything you do not set here uses the skill's defaults.

## Series with a site of their own

Use this when a series already has a notes site that was not made from the skill's template,
or that lives somewhere the skill would not look.

### <Series name, e.g. "My course">

- How to recognise it: <e.g. videos under D:\courses\my-course, or file names starting with "MyCourse_">
- Site folder: <e.g. D:\notes\my-course-site>
- Pages project: <name> (live at https://<name>.pages.dev)
- Lesson ids: <e.g. g1-l1, g1-l2…; infer the next one from lessons.json>
- lessons.json rules: <fields to set or keep, e.g. remove "status": "upcoming", set date and duration>
- Build and deploy: <commands, if they differ from the template's>
- Subtitle files: <folder and file name pattern, e.g. <video dir>/<date>/<date>_MyCourse_中文字幕.srt>
- Skip the website questions in step 1 for this series.

## Other house rules

- <e.g. "Also update my claude.ai artifact <link> when I ask.">
