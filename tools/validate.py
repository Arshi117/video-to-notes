"""Validate the video-to-notes skill repository. Standard library only.

Usage:
  python -I tools/validate.py [repo dir]     check the repository (default: the folder above tools/)
  python -I tools/validate.py --self-test    plant faults in temporary copies and check each one is caught

Checks: required files; SKILL.md frontmatter and size; every reference and script is routed and every
routed path exists; scripts compile and document their usage; VERSION agrees with CHANGELOG.md; README
parity; JSON parses; local/ is ignored and nothing private is tracked; privacy patterns in tracked files,
including any series, site, password or folder listed in local/sites.md (read locally, never printed).
Exit code 0 when everything passes, 1 otherwise.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")

SKILL_NAME = "video-to-notes"
SKILL_MAX_BYTES = 12000
DESCRIPTION_MAX = 1024
REQUIRED = [
    "SKILL.md", "README.md", "README.zh-CN.md", "AGENTS.md", "CLAUDE.md", "CHANGELOG.md", "VERSION",
    ".gitignore", "references/corrections.json", "docs/agents/project-profile.md", "docs/evidence.md",
    "docs/release-checklist.md", "examples/dry-runs.md", "examples/benchmark.md",
    "examples/run-log-template.md",
]
TEXT_EXT = {".md", ".py", ".mjs", ".js", ".json", ".html", ".txt", ".yml", ".yaml", ".toml", ""}
ROUTED_PREFIXES = ("references", "scripts", "assets", "examples", "docs", "tools")

EMAIL = re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_OK = re.compile(r"^noreply@|@example\.(com|org)$")
USER_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+(?!<)[^\\/\s<>\"'`]+|(?<![\w.])/(?:Users|home)/(?!<)[A-Za-z0-9._-]+")
PAGES = re.compile(r"https?://(?!<)[A-Za-z0-9-]+\.pages\.dev")
PATH_REF = re.compile(r"(?<![\w$/.<-])((?:" + "|".join(ROUTED_PREFIXES) + r")/[\w./-]+\.\w+)")
COMMON_PASSWORDS = {"123456", "12345678", "123456789", "password", "qwerty", "111111", "000000"}
MD_LINK = re.compile(r"\]\(([^)#\s]+)")


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def git(root, *args):
    try:
        return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        return None


def tracked_files(root):
    """Files git would commit: tracked plus untracked-but-not-ignored. Falls back to a walk without git."""
    r = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if r is not None and r.returncode == 0:
        return sorted({p for p in r.stdout.split("\0") if p and os.path.isfile(os.path.join(root, p))})
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "local", "__pycache__", "dist", ".wrangler")]
        out += [os.path.relpath(os.path.join(d, f), root).replace("\\", "/") for f in files]
    return sorted(out)


def is_text(rel):
    if "/vendor/" in rel or rel.endswith(".min.js"):
        return False
    ext = os.path.splitext(rel)[1].lower()
    return ext in TEXT_EXT or os.path.basename(rel).startswith(".")


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def check_required(root, files):
    return [f"missing required file: {p}" for p in REQUIRED if not os.path.isfile(os.path.join(root, p))]


def check_skill(root, files):
    errs = []
    if not os.path.isfile(os.path.join(root, "SKILL.md")):
        return errs
    text = read(root, "SKILL.md")
    size = len(text.encode("utf-8"))
    if size > SKILL_MAX_BYTES:
        errs.append(f"SKILL.md is {size} bytes; keep it under {SKILL_MAX_BYTES} and move detail to references/")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return errs + ["SKILL.md: no frontmatter block"]
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    name = fm.get("name", "")
    if name != SKILL_NAME or not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        errs.append(f"SKILL.md: name must be '{SKILL_NAME}' (lowercase, digits, hyphens, at most 64)")
    desc = fm.get("description", "")
    if not desc:
        errs.append("SKILL.md: description is empty")
    elif len(desc) > DESCRIPTION_MAX:
        errs.append(f"SKILL.md: description is {len(desc)} characters; at most {DESCRIPTION_MAX}")
    return errs


def check_routing(root, files):
    errs = []
    skill = read(root, "SKILL.md") if "SKILL.md" in files else ""
    refs_text = skill + "".join(read(root, p) for p in files if p.startswith("references/") and p.endswith(".md"))
    for p in files:
        if p.startswith("references/") and p.count("/") == 1 and p not in skill:
            errs.append(f"{p} is not routed from SKILL.md")
        if p.startswith("scripts/") and p.endswith(".py") and p not in refs_text:
            errs.append(f"{p} is not named in SKILL.md or references/")
    for p in files:
        if not p.endswith(".md"):
            continue
        text = read(root, p)
        for m in PATH_REF.finditer(text):
            if not os.path.exists(os.path.join(root, m.group(1))):
                errs.append(f"{p}:{line_of(text, m.start())}: names {m.group(1)}, which does not exist")
        for m in MD_LINK.finditer(text):
            target = m.group(1)
            if re.match(r"[a-z]+:", target) or "<" in target:
                continue
            if not os.path.exists(os.path.normpath(os.path.join(root, os.path.dirname(p), target))):
                errs.append(f"{p}:{line_of(text, m.start())}: broken link {target}")
    return errs


def check_scripts(root, files):
    errs = []
    for p in files:
        if not (p.endswith(".py") and p.split("/")[0] in ("scripts", "tools")):
            continue
        src = read(root, p)
        try:
            tree = ast.parse(src, p)
        except SyntaxError as e:
            errs.append(f"{p}:{e.lineno}: does not compile: {e.msg}")
            continue
        doc = ast.get_docstring(tree) or ""
        if "Usage" not in doc:
            errs.append(f"{p}: the module docstring has no Usage block")
    return errs


def check_version(root, files):
    if not ("VERSION" in files and "CHANGELOG.md" in files):
        return []
    version = read(root, "VERSION").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        return [f"VERSION is '{version}', not MAJOR.MINOR.PATCH"]
    m = re.search(r"^## (\S+) - (\d{4}-\d{2}-\d{2})\s*$", read(root, "CHANGELOG.md"), re.M)
    if not m:
        return ["CHANGELOG.md: no entry of the form '## X.Y.Z - YYYY-MM-DD'"]
    if m.group(1) != version:
        return [f"VERSION {version} does not match the top CHANGELOG.md entry {m.group(1)}"]
    return []


def readme_shape(text):
    heads, fence = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
        elif not fence and re.match(r"#{1,3} ", line):
            heads.append(line.split(" ", 1)[0])
    urls = set(re.findall(r"https?://[^\s)>\]`\"']+", text))
    return heads, urls


def check_readmes(root, files):
    if not ("README.md" in files and "README.zh-CN.md" in files):
        return []
    en_h, en_u = readme_shape(read(root, "README.md"))
    zh_h, zh_u = readme_shape(read(root, "README.zh-CN.md"))
    errs = []
    if en_h != zh_h:
        errs.append(f"README.md and README.zh-CN.md differ in section structure ({len(en_h)} vs {len(zh_h)} headings)")
    for u in sorted(en_u ^ zh_u):
        errs.append(f"link only in {'README.md' if u in en_u else 'README.zh-CN.md'}: {u}")
    return errs


def check_json(root, files):
    errs = []
    for p in files:
        if p.endswith(".json"):
            try:
                json.loads(read(root, p))
            except ValueError as e:
                errs.append(f"{p}: invalid JSON: {e}")
    return errs


def check_private_paths(root, files):
    errs = []
    ignore_lines = [l.strip() for l in read(root, ".gitignore").splitlines()] if ".gitignore" in files else []
    if "local/" not in ignore_lines:
        errs.append(".gitignore has no 'local/' line")
    r = git(root, "check-ignore", "-q", "local/sites.md")
    if r is not None and r.returncode == 1:
        errs.append("local/ is not ignored by git: local/sites.md would be committed")
    for p in files:
        parts = p.split("/")
        if parts[0] == "local" or "dist" in parts[:-1] or ".wrangler" in parts or parts[-1] == "password.txt":
            errs.append(f"{p}: private or generated file would be committed")
    return errs


def private_values(root):
    """(row, column, value) for each value in the owner's local/sites.md. Values are never printed."""
    path = os.path.join(root, "local", "sites.md")
    if not os.path.isfile(path):
        return []
    rows = [l for l in read(root, "local/sites.md").splitlines() if l.strip().startswith("|")]
    if len(rows) < 3:
        return []
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    header = cells(rows[0])
    out = []
    for n, line in enumerate(rows[2:], 1):
        for col, val in zip(header, cells(line)):
            if col == "密码" and (val.lower() == "public" or val.lower() in COMMON_PASSWORDS):
                continue  # generic strings the skill itself uses as examples; not a leak
            vals = [val]
            m = re.search(r"https?://([A-Za-z0-9-]+)\.pages\.dev", val)
            if m:
                vals.append(m.group(1))
            out += [(n, col, v) for v in vals if len(v) >= 4 and v not in ("—", "-")]
    return out


def check_privacy(root, files):
    errs = []
    secrets = private_values(root)
    for p in files:
        if not is_text(p):
            continue
        text = read(root, p)
        for m in EMAIL.finditer(text):
            if not EMAIL_OK.search(m.group(0)):
                errs.append(f"{p}:{line_of(text, m.start())}: email address")
        for m in USER_PATH.finditer(text):
            errs.append(f"{p}:{line_of(text, m.start())}: user profile path")
        for m in PAGES.finditer(text):
            errs.append(f"{p}:{line_of(text, m.start())}: concrete pages.dev address (use https://<name>.pages.dev)")
        for row, col, val in secrets:
            i = text.find(val)
            if i >= 0:
                errs.append(f"{p}:{line_of(text, i)}: contains the {col} of row {row} in local/sites.md")
    return errs


CHECKS = [check_required, check_skill, check_routing, check_scripts, check_version, check_readmes,
          check_json, check_private_paths, check_privacy]


def validate(root):
    files = tracked_files(root)
    errs = []
    for check in CHECKS:
        errs += check(root, files)
    return errs


# ---- self-test ----

# Built by concatenation so this file never contains the planted values itself.
FAKE_SERIES, FAKE_PASSWORD, FAKE_PROJECT = "Fake Series " + "Alpha", "pw-zeta-" + "9187", "fake-alpha" + "-notes"


def make_copy(src, tmp):
    dst = os.path.join(tmp, "repo")
    for p in tracked_files(src):
        os.makedirs(os.path.dirname(os.path.join(dst, p)), exist_ok=True)
        shutil.copy2(os.path.join(src, p), os.path.join(dst, p))
    os.makedirs(os.path.join(dst, "local"), exist_ok=True)
    with open(os.path.join(dst, "local", "sites.md"), "w", encoding="utf-8") as f:
        f.write("| 系列 | 网站 | 密码 | 网站文件夹 |\n|---|---|---|---|\n"
                f"| {FAKE_SERIES} | https:" + f"//{FAKE_PROJECT}.pages" + f".dev | {FAKE_PASSWORD} | — |\n")
    git(dst, "init", "-q")
    git(dst, "add", "-A")
    return dst


def edit(root, rel, fn):
    path = os.path.join(root, rel)
    old = read(root, rel) if os.path.exists(path) else ""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(fn(old))


def write(root, rel, text):
    edit(root, rel, lambda _: text)


def track(root, rel):
    git(root, "add", "-f", rel)


at = "@"
FAULTS = [
    ("missing required file", lambda r: os.remove(os.path.join(r, "AGENTS.md")), "AGENTS.md"),
    ("unrouted reference", lambda r: edit(r, "SKILL.md", lambda t: t.replace("references/reading.md", "the reading notes")), "references/reading.md is not routed"),
    ("unnamed script", lambda r: write(r, "scripts/orphan.py", '"""Usage: python orphan.py"""\n'), "scripts/orphan.py is not named"),
    ("path that does not exist", lambda r: edit(r, "references/publish.md", lambda t: t + "\nSee `references/gone.md`.\n"), "references/gone.md"),
    ("broken link", lambda r: edit(r, "references/publish.md", lambda t: t + "\n[x](nowhere.md)\n"), "broken link nowhere.md"),
    ("SKILL.md too large", lambda r: edit(r, "SKILL.md", lambda t: t + "x" * (SKILL_MAX_BYTES + 1)), "bytes"),
    ("wrong skill name", lambda r: edit(r, "SKILL.md", lambda t: t.replace("name: " + SKILL_NAME, "name: Video Notes", 1)), "name must be"),
    ("script that does not compile", lambda r: write(r, "scripts/bad.py", '"""Usage: x"""\ndef (:\n'), "does not compile"),
    ("script without usage", lambda r: write(r, "tools/helper.py", '"""Helper."""\n'), "no Usage block"),
    ("version mismatch", lambda r: write(r, "VERSION", "9.9.9\n"), "does not match"),
    ("README sections differ", lambda r: edit(r, "README.md", lambda t: t + "\n## Extra\n"), "section structure"),
    ("README links differ", lambda r: edit(r, "README.md", lambda t: t + "\nSee https://example.org/only-en.\n"), "link only in README.md"),
    ("invalid JSON", lambda r: write(r, "references/corrections.json", "{ not json"), "invalid JSON"),
    ("local/ not ignored", lambda r: write(r, ".gitignore", "__pycache__/\n"), "local/"),
    ("private file tracked", lambda r: (write(r, "local/notes.md", "x\n"), track(r, "local/notes.md")), "would be committed"),
    ("password file tracked", lambda r: (write(r, "assets/site/build/password.txt", "x\n"), track(r, "assets/site/build/password.txt")), "would be committed"),
    ("email address", lambda r: edit(r, "README.md", lambda t: t + "\nMail someone" + at + "mail-host.net\n"), "email address"),
    ("user profile path", lambda r: edit(r, "references/pipeline.md", lambda t: t + "\nC:" + "\\Users\\" + "alice\\videos\n"), "user profile path"),
    ("concrete pages.dev address", lambda r: edit(r, "references/publish.md", lambda t: t + "\nhttps:" + "//real-site.pages" + ".dev\n"), "concrete pages.dev"),
    ("series name from the register", lambda r: edit(r, "references/notes-format.md", lambda t: t + "\n" + FAKE_SERIES + "\n"), "系列 of row 1"),
    ("password from the register", lambda r: edit(r, "examples/dry-runs.md", lambda t: t + "\n" + FAKE_PASSWORD + "\n"), "密码 of row 1"),
]


def self_test(src):
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = validate(make_copy(src, tmp))
    if base:
        print("FAIL clean copy should pass but reports:")
        for e in base:
            print("     " + e)
        failed += 1
    else:
        print("ok   clean copy passes")
    for name, plant, expect in FAULTS:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_copy(src, tmp)
            plant(root)
            git(root, "add", "-A")
            errs = validate(root)
        if any(expect in e for e in errs):
            print(f"ok   {name}")
        else:
            failed += 1
            print(f"FAIL {name}: expected an error containing '{expect}', got {errs or 'none'}")
    print(f"\n{len(FAULTS) + 1 - failed}/{len(FAULTS) + 1} self-tests passed")
    return failed == 0


def main():
    args = sys.argv[1:]
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if args and args[0] == "--self-test":
        sys.exit(0 if self_test(default_root) else 1)
    root = os.path.abspath(args[0]) if args else default_root
    errs = validate(root)
    for e in errs:
        print("error: " + e)
    print(f"{len(errs)} problem(s)" if errs else "validate: all checks passed")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
