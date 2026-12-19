# Figures in 🔍 blocks

A picture explains some things faster than a paragraph: a flow, parts that fit together, two ways side by side, a thing that changes over time. Draw one in the 🔍 block where it helps the reader; leave it out where a sentence or a table already does the job. The site template draws both kinds below in the page's own colours, light and dark.

## When

| What the text explains | Figure |
|---|---|
| A flow, a structure, a comparison, a mapping | still SVG |
| Something that happens in steps: order of work, a state that changes, a conflict and its fix, a message passed along | step-by-step figure (`class="steps"`) |
| One definition, a short list, a table's worth of facts | none |

A one-hour video usually earns 3–6 figures, a 3-hour lesson 10–15, about half of them step-by-step. Each one shows one idea.

- A figure is the note-taker's, so it goes in 🔍 or an appendix, never in 🖥️ or 🎙️. Redrawing a speaker's whiteboard is allowed in 🔍; the 🖥️ block still says in words what was on the board.
- The facts in it come from the section around it. Examples the note-taker invents are neutral; names, projects and accounts seen on screen stay out, as in the text.
- The text must still make sense without the figure: introduce it with a line, such as 按讲师的例子走一遍：.

## Still figure

```html
<figure><svg viewBox="0 0 640 130" role="img" aria-label="写、检查、合并三步">
<rect class="box" x="20" y="30" width="140" height="60" rx="8"/><text class="b mid" x="90" y="57">写</text><text class="s mut mid" x="90" y="78">在分支上</text>
<path class="ln-a" d="M160 60 H250"/>
<rect class="box-a" x="250" y="30" width="140" height="60" rx="8"/><text class="b mid" x="320" y="66">检查</text>
<path class="ln" d="M390 60 H480"/>
<rect class="box" x="480" y="30" width="140" height="60" rx="8"/><text class="b mid" x="550" y="66">合并</text>
</svg><figcaption>橙色是本节讲的一步。</figcaption></figure>
```

## Step-by-step figure

One svg, plus `<ol class="fig-cap">` with one `<li>` per step: the number of `<li>` is the number of steps. The site adds ‹ 播放/暂停 › buttons, plays the figure only while it is on screen, and does not autoplay for readers who turned animation off.

```html
<figure class="steps" data-ms="3000"><svg viewBox="0 0 640 130" role="img" aria-label="任务从待办移到完成">
<rect class="box" x="20" y="30" width="260" height="80" rx="8"/><text class="s mut" x="34" y="52">待办</text>
<rect class="box" x="360" y="30" width="260" height="80" rx="8"/><text class="s mut" x="374" y="52">完成</text>
<g data-move="0,0;340,0;340,0"><rect class="box-a" x="90" y="60" width="120" height="36" rx="6"/><text class="s mid" x="150" y="83">登录页</text></g>
<g data-s="3"><path class="ok" d="M576 76 l7 8 l14 -17"/></g>
</svg><ol class="fig-cap"><li>任务在待办里。</li><li>做完，移到完成。</li><li>检查通过，打勾。</li></ol></figure>
```

- `data-ms`: time per step, 2600 by default; 3000–3400 when the captions are long.
- `data-s` on an element says when it shows: `2` from step 2 on, `2-3` only in steps 2 to 3, `4-4` only in step 4, `1,4` in the steps listed. Without it the element always shows.
- `data-move="x,y;x,y;…"`: the element's offset in each step; the last one holds.
- The last step shows the whole result, so a reader who pauses there has the full picture.

## Classes

| Class | Use |
|---|---|
| `box`, `box-a` | box; highlighted box |
| `ln`, `ln-a`, `dash` | line; highlighted line; add `dash` for dashed |
| `dot`, `dot-a` | filled circle; highlighted |
| `ok`, `no` | green tick or red cross drawn as a path |
| `b`, `s`, `mono`, `mid` | text: bold, small, code font, centred on `x` |
| `mut`, `acc`, `t-ok`, `t-no` | text colour: grey, accent, green, red |

Use these instead of `fill`, `stroke` or `style`: a fixed colour looks wrong in one of the two themes.

## Drawing rules

- `viewBox` 640 wide (up to 720). A wide figure scrolls sideways on a phone, so put what matters first on the left.
- One Chinese character takes about 15 units at normal size and 13 at `s`; check that each text fits its box and no line crosses a text.
- **No blank line anywhere between `<figure>` and `</figure>`**: Markdown ends the HTML block there and the rest shows up as text. The build stops on this.
- Inside a figure Markdown does not work: write `<b>`, not `**`, and escape `<`, `>` and `&`.
- Leave a blank line before `<figure` and after `</figure>`.
- Draw with inline SVG. Use a raster image only for what cannot be drawn, small (under 200 KB) and embedded as `<img src="data:image/webp;base64,…" alt="…">`. A separate image file is never copied into `dist`, and on a private site it would be readable without the password. Crop out every name and account.

## Check

In the layout preview (publish.md § New site, step 5), look at every figure, and at every step of the step-by-step ones: text inside its box, nothing overlapping, arrows pointing where the caption says. Look once in dark mode and once at phone width.
