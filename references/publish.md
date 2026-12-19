# Publishing the notes as a website

The notes are delivered as a website, not as loose `.md` files or a claude.ai artifact: the site's `lessons/*.md` are the only copy of the notes, so there is one place to edit. Make a claude.ai artifact or a separate `_笔记.md` only when the owner asks for one.

Each series (a course, a video series, a single talk) gets its own site, made from the skill's template (§ New site); a later video of the same series is added to that site (§ Later changes).

## Find the series' site

Run this in step 1, before any question, for every new video:

1. **Collect clues**: the video's file name, its folder name, and the title in its metadata (`ffprobe -show_entries format_tags=title`).
2. **Compare** them with, in this order:
   - the series in `local/local.md` (follow its instructions for a series it covers);
   - the 系列 column of `local/sites.md`;
   - a folder with a `site.json` next to the videos (`<video dir>/*-site/site.json`), and its `title`.
   A match is a series name that appears in the clues, allowing for small differences (spacing, 系列/第 N 集 suffixes, full-width punctuation). Judge it, do not just string-match: two different series can share a word.
3. **Ask, never assume** (SKILL.md step 1, Series match). Several candidates: offer each as an option. No match: treat it as a new series.
4. **The owner chose an existing site**: its folder is the 网站文件夹 in its `local/sites.md` row (or the folder `local/local.md` gives for that series); check it holds `site.json`, `lessons.json` and `build/password.txt` (private sites). Then skip the site questions and add the video as in § Later changes, using the next free lesson id and the previous lesson as the style model.
5. **The site folder is missing** (moved, deleted, or a temporary folder that is gone): stop and tell the owner that the earlier lessons' source files are not there, so adding to the live site would replace it with only the new lesson. Ask where the folder is, or offer 新建一个网站; never deploy over the existing site without its earlier lessons.

## Questions for a new site

Ask these in step 1, in the same AskUserQuestion call as the subtitle question, so the long work after it never stops to wait. Write them in Chinese and skip any the owner already answered.

1. **Site name.** "网站地址用什么名字？" Offer 2–3 names made from the series: lowercase ASCII, digits and hyphens, at most 58 characters (pinyin or short English, such as `my-course-notes`), the first marked 推荐. The owner can type their own through Other. The address becomes `https://<name>.pages.dev`.
2. **Visibility.** "网站公开还是私密？" Options: 私密，需要密码（推荐） / 公开，任何人都能看.

When the answer is private, ask one more question right away, still before any long step: "密码设成什么？" Options: 随机生成一个（推荐） / the owner's own password, typed through Other.

- A random password is written to `build/password.txt` and never printed: the report says where the file is.
- When the owner's own password is short or common (`123456`, a birthday, under 8 characters), say once in one line why it is weak. The page is public and only its content is encrypted, so anyone can download it and guess offline; such a password stops casual visitors and nothing more. Then use it: the choice is theirs.
- A custom domain of their own (`notes.example.com`) is not set up here; they add it in the Cloudflare dashboard later.

## New site

`$K` is the skill folder, `$D` the site folder: `$K/local/sites/<project>/`. Keeping it inside the git-ignored `local/` means it survives the session, is never uploaded, and step 1 can find it again. Before creating it, run the privacy check of § Site register step 1. Use another folder only when the owner names one.

1. **Scaffold** (refuses a folder that already has a `site.json`):
   ```bash
   python -I "$K/scripts/new_site.py" "$D" --project <name> --title "<site title>" \
     --sub "<讲者 · N 集 · 逐集整理>" --filter-hint "筛选，如 <two terms from the notes>" \
     [--public | --password-file "$S/pw.txt"]
   ```
   For the owner's own password, write it to `$S/pw.txt` with a quoted heredoc (`cat > "$S/pw.txt" <<'EOF'`), pass `--password-file`, then delete `$S/pw.txt`. With neither flag, a random password is generated. `--start latest` opens the newest lesson (a course still running); the default `first` opens lesson 1 (a finished series).
2. **Lessons**: one `lessons/<id>.md` per video, in the site format of [notes-format.md](notes-format.md).
3. **`lessons.json`**: write it with Python's `json` module (`ensure_ascii=False, indent=2`), never by hand:
   ```json
   {"course": "<site title>", "grades": [
     {"name": "第一部分 · 认清变化", "lessons": [
       {"id": "e1", "no": "第 1 集", "title": "先做岗位证据表",
        "subtitle": "招聘原文 · 三个问题 · 岗位证据表", "duration": "35:21",
        "summary": "<the notes' one-line summary, without ** marks>", "file": "lessons/e1.md"}]}]}
   ```
   - `grades` are the groups in the left rail. A series of more than five videos gets groups of about three, each named by what that stretch does. A single video gets one group.
   - `title`: the video's own title, shortened to its main claim (drop the part after ：or ？ when it only restates it).
   - `subtitle`: 3–5 key terms of the episode joined by ` · `.
   - `duration` from ffprobe (`m:ss` or `h:mm:ss`). Add `date` (`YYYY-MM-DD`) only when the recording has a real date, such as a lesson.
4. **Build** from `$D`: `node build/build.mjs`. It stops with an error if a placeholder is unfilled, if the password does not decrypt what it just sealed, or if any lesson text appears in the clear in a private page.
5. **Look at the layout on localhost** (skip this step when no browser preview tool is available). This is the only check of how the page looks: the build checks the content, not the layout, and a private page's gate hides the layout entirely.
   - Build an unencrypted preview into the scratchpad, never into the site folder: `node build/build.mjs --preview "$S/site-preview"`. The preview pane shows a local file as a `data:` snapshot where scripts cannot fetch, so serve that folder with `python -I -m http.server <port> --bind 127.0.0.1 --directory "$S/site-preview"` through a `.claude/launch.json` entry and `preview_start`.
   - Check, and fix the page before deploying if any fails:
     - **Short window** (`resize_window` 1300×480): scroll with the mouse over the lesson list on the left until the last lesson is fully visible. A sticky column that cannot scroll hides every lesson below the window, which is easy to miss in a tall window with few lessons. Do the same over the 本课知识点 list on the right.
     - **Phone** (`resize_window` preset mobile): the lessons sit in a row of tabs that scrolls sideways, and the 本课知识点 button opens the list.
     - **Content**: click two lessons; headings, tables and code blocks render, and no literal `**` is left in the text.
     - **Figures**: look at each one, and at each step of the step-by-step ones, as in [figures.md](figures.md) § Check.
   - Afterwards reset the size (preset desktop), stop the server, and delete `$S/site-preview`: it holds the lessons unencrypted.
6. **Create the Pages project, once.** Needs a Cloudflare account and a one-time `npx wrangler@4 login` by the owner; if wrangler is not logged in, stop and ask the owner to run it.
   ```bash
   export WRANGLER_HIDE_BANNER=true
   npx --yes wrangler@4 pages project create <name> --production-branch main --force
   ```
   `--force` is needed here and only here: without it wrangler 4 hands the call to Workers, which fails for a static folder. Read the real address from the output: if the name was taken, Cloudflare may give a different subdomain.
7. **Deploy** only `dist`, then verify:
   ```bash
   npx --yes wrangler@4 pages deploy dist --project-name <name> --branch main --commit-dirty=true
   sha256sum dist/index.html
   curl -s -H "Cache-Control: no-cache" "https://<name>.pages.dev/?v=$RANDOM" | sha256sum
   ```
   The two hashes must match; retry the curl a few times over a minute while the CDN catches up. A private site also serves a `robots.txt` that disallows everything.
8. **Record the site** in the register: § Site register.

## Site register

`local/sites.md` (in the skill folder) is the owner's one table of every notes site, so no address or password is lost. It holds plaintext passwords, so it stays private:

1. **Check it is private first.** If the skill folder is a git repository, run `git check-ignore -q local/sites.md` there; if it is not ignored, do not write the file: tell the owner to add `local/` to `.gitignore`. Create `local/` when it does not exist.
2. **Add or update one row** per site (match on the address; update the row instead of adding a second one). Create the file with this header when it does not exist:
   ```markdown
   # Notes sites

   Private: never share, commit or upload this file.

   | 系列 | 网站 | 密码 | 网站文件夹 |
   |---|---|---|---|
   ```
   - 系列: the series name as it appears in the videos' titles (step 1 matches new videos on it).
   - 网站: `https://<project>.pages.dev`.
   - 密码: the site's password, read from `build/password.txt` by a script that writes it into the file without printing it; `public` for a public site.
   - 网站文件夹: the absolute path of the site folder (its plaintext lessons, `lessons.json` and password), which is needed to add a lesson later. When the folder is moved, update this cell.
   - **Build the row from the file's own header, read in the same script that writes it**: the owner may have changed the columns since the session started, and a row written from memory lands one cell off (the address under 密码, the password under 网站文件夹). Map each value to its header name, fill an unknown column with `—`, then check that every table row has as many cells as the header.
3. **Keep it out of everything else**: never print its passwords in chat or logs, never copy the file or its rows into the notes, the site, a commit, an issue or any other file. The report names its path only.

When a site's password or visibility changes (§ Later changes), update its row too.

### Later changes

- Add a video to an existing site: write `lessons/<id>.md`, add its entry to `lessons.json` with Python's `json` module, then build and deploy (steps 4 and 7).
- Edit a lesson: change `lessons/<id>.md`, then build and deploy (steps 4 and 7).
- Change the password: rewrite `build/password.txt`, then build and deploy, and update the site's row in `local/sites.md`. The old password stops working, and devices that remembered it ask again.
- Public ↔ private: set `"visibility"` in `site.json` (add `build/password.txt` when going private), then build and deploy, and update the site's row in `local/sites.md`.
- Title, line under it, search hint: `site.json`.
- **A fix to the site template** (`assets/site/index.html` or `assets/site/build/build.mjs`) does not reach sites already made: each site folder has its own copy of both. After changing the template, list every site in `local/sites.md`, tell the owner which ones still have the old copy, and with their yes copy the changed file into each site folder (only those two files: never `site.json`, `lessons*` or `build/password.txt`), then for each run step 5 on one site and steps 4 and 7 on all. A site whose folder is missing is reported, not rebuilt.

## Never

- Deploy a site folder itself: it holds the plaintext lessons and `build/password.txt`. Only `dist` goes out, and the site folder stays out of git repos and shared drives.
- Type a site password into the live site, or print a password the owner did not choose themselves.
- Pass `--force` to `pages deploy`.
