# Notes format

Simplified Chinese, one file per video: `lessons/<id>.md` in the site folder. The site draws the page header (title, key terms, duration, one-line summary) from `lessons.json`, so the file holds only the body. When an earlier lesson of the same site differs from this page, follow that lesson.

## Words

- The person speaking is 讲师 in a lesson and 讲者 in a talk or video series. The 🎙️ block's bold label says which: `🎙️ **讲师说了什么**` or `🎙️ **讲者说了什么**`. Lessons say 本课; series episodes say 本集.
- People seen on screen (students, chat authors) are 学员; their names, project names and account details never appear.

## The file

No `#` title and no info block: the first line is the first section.

```markdown
## 1. 标题：一句话说清这一节讲什么（0:00 – 1:00）

🖥️ **画面**：第 8 页"…"（课件原文，表格照搬）；编辑器里打出 **"…"**；白板依次写下……

🎙️ **讲者说了什么**
- 按讲的顺序逐条整理；保留例子、比喻、数字和他回答的原问题。
- 口误和识别错误按上下文和屏幕改正，不加注释。

🔍 **拓展解释**
- 术语的意思、背后的通用概念（英文名）、和前几集的联系、怎么用到自己的项目里。
- 课件里出了题却没讲答案的，在这里给参考答案并注明"整理者"。

---
```

- One section per point, in time order, separated by `---`. Number them `## 1.`, `## 2.` (a lesson that opens with housekeeping may start at `## 0.`). Every heading ends with its time range in full-width brackets, `（12:30 – 14:05）`: the site's index strips it, and the reader uses it to find the moment in the video.
- Each of the three markers starts its own paragraph, followed by its bold label. The site turns them into styled blocks (🖥️ dashed border, 🎙️ plain, 🔍 tinted) and uses the bold text as the block's label. Leave a block out when there is nothing for it (speech with no screen change has no 🖥️).
- 🖥️ quotes what appears on screen word for word. Text typed live in an editor or terminal goes in bold quotes, in the order it was typed. A typo on screen is quoted as typed, with the right word after it ("保修"，应为"报修").
- Q&A: each chat question in 🖥️ (word for word, author 学员), the answer in 🎙️.
- A tangent that teaches something (the speaker's own projects, tools, how they work, a story with a point) gets one short section ("闲聊与彩蛋"). One that has nothing to do with the subject goes on the omission list instead.
- A 🔍 block can hold a figure, still or step-by-step, when a picture explains it better than text: [figures.md](figures.md).
- Bold next to Chinese punctuation: `**` closes only when the character inside it is not punctuation, or a space or punctuation follows. Write `**不要**。接着…`, not `**不要。**接着…`; when the punctuation must be bold, use `<strong>…</strong>`.
- Cross-reference other sections as §N; fix every §N once all sections exist.

## Opinions and sensitive remarks

- Leave out political tangents, profanity, private remarks about students, and remarks that run down a group of people (by school, degree or region); keep the practical point made next to them.
- A strong opinion stays, attributed: "讲者认为……", not stated as fact. Criticism of a policy or an institution is kept to its claim, in neutral words.
- Where the speaker gets a fact or an attribution wrong, the 🎙️ block keeps what he said and the 🔍 block gives the correction.

## Omission list

A separate file, `<video name>_省略清单.md`, beside the `.srt`: what the notes leave out on purpose, so the owner can check the choice and find the moment in the video. Write it while going through the minutes file in step 8 of `SKILL.md`, not from memory.

```markdown
# 省略清单：<视频标题>

## 和知识无关

| 时间 | 大意 | 为什么不写 |
|---|---|---|
| 0:08:30 | 夸学员整理的笔记很厉害 | 夸奖 |

## 不适合写进笔记

| 时间 | 类别 |
|---|---|
| 1:02 | 政治话题 |
```

- **和知识无关**: equipment trouble, timetable, small talk, praise, jokes, sales talk. One line each, neighbouring ones merged; take the time from the `.srt`.
- **不适合写进笔记**: what § Opinions and sensitive remarks leaves out. Give the time and the kind only, never the content, a name or a private detail.
- In doubt whether a remark belongs to the subject: it goes in the notes. Reasons, examples, advice on how to learn or work, and answers to a question always do.
- Anything the pass finds that does belong to the subject is added to its section, not to the list.
- Nothing left out: write the file anyway, saying so.
- The list is for the owner: it never goes into the site folder, the site or a repository.

## End of the notes

1. `## 总结：本集的完整链条` (本课 for a lesson): one code-block diagram of the flow, with `↓` between steps, then "讲者反复强调的几句话" as 4–6 bullets in his own phrasing.
2. `## 附录 A：术语速查表`: table 术语 | 本集含义 | 补充说明.
3. `## 附录 B：…（整理者）`: a worked answer to the episode's task or main example (a filled table, a one-page design, a reference solution), if it had one.
4. `## 附录 C：可直接套用的 prompt 模板`: one code block per template, each built from a method taught in the episode.
5. `## 附录 D：作业与自检清单`: the homework as given ("**讲者布置的作业**：…"), then a `- [ ]` checklist.
6. Last line: `> **一句话总结本集**：…`. It is also the `summary` in `lessons.json` (without the `**` marks), so write it as a sentence that stands on its own.

The site numbers appendices 附A–附D in its index: keep the form `附录 X：标题` exactly.

## Size

About one section per one to two minutes of speech: a 10-minute video comes to 9–13 sections, a 35-minute one to about 20, and a 3-hour lesson to 40–60 sections and 50–100 thousand characters. That is expected: the owner asked for wordy over incomplete.
