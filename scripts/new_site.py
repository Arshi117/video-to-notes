"""Create a new notes-site folder from the skill's template.

Usage:
  python new_site.py <site dir> --project <pages-project-name> --title "<site title>"
         [--sub "<line under the title>"] [--filter-hint "筛选，如 …"] [--start first|latest]
         [--public | --password-file <file holding the chosen password>]

Private is the default. Without --password-file a random password is generated.
The password goes only into <site dir>/build/password.txt and is never printed.
Refuses to touch a folder that already holds a site.json.

Creates:
  site.json      title, project, visibility, start lesson ("first" for a series, "latest" for a running course)
  lessons.json   {"course": title, "grades": []}: add groups and lessons with Python's json module
  lessons/       one <id>.md per lesson, in notes-format.md's site format
  index.html     the page template (placeholders are filled at build time from site.json)
  build/         build.mjs, vendor/marked.min.js, password.txt (private only)
"""
import argparse
import json
import os
import secrets
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
tpl = os.path.join(here, "..", "assets", "site")

ap = argparse.ArgumentParser()
ap.add_argument("site_dir")
ap.add_argument("--project", required=True, help="Cloudflare Pages project name: lowercase letters, digits, hyphens")
ap.add_argument("--title", required=True)
ap.add_argument("--sub", default="")
ap.add_argument("--filter-hint", default="筛选知识点")
ap.add_argument("--start", choices=["first", "latest"], default="first")
g = ap.add_mutually_exclusive_group()
g.add_argument("--public", action="store_true")
g.add_argument("--password-file")
a = ap.parse_args()

import re
if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,56}[a-z0-9])?", a.project):
    sys.exit("project name: 1-58 lowercase letters, digits or hyphens, not starting or ending with a hyphen")
d = a.site_dir
if os.path.exists(os.path.join(d, "site.json")):
    sys.exit(f"{d} already holds a site.json: edit that site instead of scaffolding over it")

os.makedirs(os.path.join(d, "lessons"), exist_ok=True)
shutil.copyfile(os.path.join(tpl, "index.html"), os.path.join(d, "index.html"))
shutil.copytree(os.path.join(tpl, "build"), os.path.join(d, "build"), dirs_exist_ok=True)

site = {"title": a.title, "brand": a.title, "sub": a.sub, "filterHint": a.filter_hint, "start": a.start,
        "visibility": "public" if a.public else "private", "project": a.project}
with open(os.path.join(d, "site.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(site, f, ensure_ascii=False, indent=2)
    f.write("\n")
with open(os.path.join(d, "lessons.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump({"course": a.title, "grades": []}, f, ensure_ascii=False, indent=2)
    f.write("\n")

if not a.public:
    if a.password_file:
        pw = open(a.password_file, encoding="utf-8-sig").read().strip()
        if not pw:
            sys.exit("the password file is empty")
    else:
        alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
        pw = "-".join("".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(4))
    with open(os.path.join(d, "build", "password.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(pw + "\n")

print("site created:", os.path.abspath(d), "|", site["visibility"], "| project", a.project)
