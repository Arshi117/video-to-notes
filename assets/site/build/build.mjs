// Builds dist/index.html: the notes site as one self-contained page.
// Private sites (site.json "visibility": "private") get every lesson AES-GCM encrypted with a key
// derived (PBKDF2-SHA256) from build/password.txt, behind a password gate; public sites embed them as is.
// Usage:  node build/build.mjs                    (run from the site folder)
//         node build/build.mjs --preview <dir>     an unencrypted copy in <dir>, to check the layout on localhost;
//                                                  <dir> must be outside the site folder, and is never deployed
import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { webcrypto as crypto } from 'node:crypto';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const dist = join(root, 'dist');
const ITER = 250000;

const site = JSON.parse(readFileSync(join(root, 'site.json'), 'utf8'));
const pi = process.argv.indexOf('--preview');
const preview = pi > 0 ? resolve(process.argv[pi + 1] || '') : null;
if (preview !== null) {
  if (!process.argv[pi + 1]) throw new Error('--preview needs a folder');
  const r = resolve(root) + sep;
  if ((preview + sep).toLowerCase().startsWith(r.toLowerCase())) throw new Error('--preview folder must be outside the site folder, so it is never deployed');
}
const priv = site.visibility !== 'public' && preview === null;
const password = priv ? readFileSync(join(here, 'password.txt'), 'utf8').trim() : '';
if (priv && !password) throw new Error('private site: build/password.txt is empty');

// ---- collect content ----
const manifestText = readFileSync(join(root, 'lessons.json'), 'utf8');
const manifest = JSON.parse(manifestText);
const files = { 'lessons.json': manifestText };
for (const g of manifest.grades) for (const l of g.lessons) {
  if (l.file) files[l.file] = readFileSync(join(root, l.file), 'utf8');
}

// ---- figures ----
// a blank line ends an HTML block in Markdown, so a figure holding one falls apart on the page
for (const [name, text] of Object.entries(files)) {
  if (name === 'lessons.json') continue;
  const body = text.replace(/\r\n/g, '\n').replace(/^(`{3,}|~{3,})[\s\S]*?^\1/gm, (m) => m.replace(/[^\n]/g, ' '));
  const at = (i) => name + ':' + body.slice(0, i).split('\n').length;
  for (const m of body.matchAll(/^<figure\b/gm)) {
    const end = body.indexOf('</figure>', m.index);
    const fig = end < 0 ? '' : body.slice(m.index, end);
    if (!fig || fig.indexOf('<figure', 1) > 0) throw new Error('build: figure without </figure> at ' + at(m.index));
    if (/\n[ \t]*\n/.test(fig)) throw new Error('build: blank line inside the figure at ' + at(m.index));
    if (/^<figure[^>]*class="steps"/.test(fig) && !/<ol class="fig-cap">\s*<li>/.test(fig)) throw new Error('build: step-by-step figure without captions at ' + at(m.index));
  }
}

// ---- page template ----
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
let page = readFileSync(join(root, 'index.html'), 'utf8').replace(/\r\n/g, '\n');
const fill = { TITLE: site.title, BRAND: site.brand || site.title, SUB: site.sub || '', FILTER_HINT: site.filterHint || '筛选知识点' };
for (const [k, v] of Object.entries(fill)) page = page.split('{{' + k + '}}').join(esc(v));
page = page.split('{{START_EXPR}}').join(site.start === 'latest' ? 'lessons.slice().reverse().find(ready)' : 'lessons.find(ready)');
if (/\{\{[A-Z_]+\}\}/.test(page)) throw new Error('build: unfilled placeholder ' + page.match(/\{\{[A-Z_]+\}\}/)[0]);

function swap(from, to) {
  if (!page.includes(from)) throw new Error('build: pattern not found: ' + from.slice(0, 60));
  page = page.replace(from, () => to);
}
const marked = readFileSync(join(here, 'vendor', 'marked.min.js'), 'utf8');
// fonts: load without blocking first paint (system fonts take over if Google Fonts is unreachable)
swap('<link rel="stylesheet" href="https://fonts.googleapis.com/css2',
  '<link rel="stylesheet" media="print" onload="this.media=\'all\'" href="https://fonts.googleapis.com/css2');
// app: start only once the lessons are available (before inlining marked, so the patterns only match the app script)
swap('<script>\n(function () {', '<script>\nwindow.__startApp = (function () {');
swap('})();\n</script>', '});\n</script>');
swap('<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>',
  '<script>' + marked.replace(/<\/script/gi, '<\\/script') + '</script>');

// serves the embedded files to the app's fetch('lessons.json') / fetch(lesson.file)
const serveJs = `
  function serve(files) {
    var real = window.fetch;
    window.fetch = function (url) {
      var k = String(url);
      if (Object.prototype.hasOwnProperty.call(files, k)) return Promise.resolve(new Response(files[k], { status: 200 }));
      return real.apply(this, arguments);
    };
    window.__startApp();
  }`;

let payload = null;
let tail;
if (priv) {
  const enc = new TextEncoder();
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const base = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveKey']);
  const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt, iterations: ITER, hash: 'SHA-256' }, base,
    { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, enc.encode(JSON.stringify(files))));
  // round trip: the password must open what was just sealed
  const back = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ct)));
  if (Object.keys(back).length !== Object.keys(files).length) throw new Error('build: decrypt round trip failed');
  const b64 = (u8) => Buffer.from(u8).toString('base64');
  payload = { v: 1, iter: ITER, salt: b64(salt), iv: b64(iv), ct: b64(ct) };

  page = page.replace('</style>', `</style>
<style>
.gate { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: 16px; background: var(--bg); }
.gate[hidden] { display: none; }
.gate-card { width: min(380px, 100%); display: grid; gap: 14px; padding: 28px 24px; background: var(--surface); border: 1px solid var(--line); border-radius: 14px; }
.gate-card h1 { margin: 0; font-family: var(--font-display); font-size: 22px; line-height: 1.3; }
.gate-card p { margin: 0; color: var(--muted); font-size: 14px; }
.gate-card input[type=password] { font: inherit; font-size: 16px; padding: 10px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--bg); color: var(--fg); width: 100%; }
.gate-card label.remember { display: flex; gap: 8px; align-items: center; font-size: 14px; color: var(--muted); }
.gate-card button { font: inherit; font-weight: 500; padding: 10px 12px; border-radius: 8px; border: 0; background: var(--accent); color: #fff; cursor: pointer; }
.gate-card button:disabled { opacity: .6; cursor: progress; }
.gate-err { color: #c0392b !important; min-height: 1.4em; }
</style>`);
  // gate markup sits first in body; it starts hidden so a remembered key unlocks without a flash
  swap('<div class="shell">', `<div class="gate" id="gate" hidden>
  <form class="gate-card" id="gateForm" autocomplete="on">
    <h1>${esc(site.title)}</h1>
    <p>请输入访问密码</p>
    <input type="password" id="gatePw" autocomplete="current-password" aria-label="访问密码" required autofocus>
    <label class="remember"><input type="checkbox" id="gateRemember" checked> 在这台设备上记住</label>
    <button type="submit" id="gateBtn">进入</button>
    <p class="gate-err" id="gateErr" role="alert"></p>
  </form>
</div>
<div class="shell">`);
  tail = `<script>
(function () {
  var P = ${JSON.stringify(payload)};
  var KEY = 'notes-key-' + P.salt.slice(0, 8);
  var gate = document.getElementById('gate'), form = document.getElementById('gateForm');
  var pw = document.getElementById('gatePw'), btn = document.getElementById('gateBtn'), err = document.getElementById('gateErr');
  var rem = document.getElementById('gateRemember');
  function u8(b) { return Uint8Array.from(atob(b), function (c) { return c.charCodeAt(0); }); }
  function b64(buf) { return btoa(String.fromCharCode.apply(null, new Uint8Array(buf))); }
  function derive(p) {
    return crypto.subtle.importKey('raw', new TextEncoder().encode(p), 'PBKDF2', false, ['deriveBits']).then(function (k) {
      return crypto.subtle.deriveBits({ name: 'PBKDF2', salt: u8(P.salt), iterations: P.iter, hash: 'SHA-256' }, k, 256);
    });
  }
  function open(raw) {
    return crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']).then(function (k) {
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: u8(P.iv) }, k, u8(P.ct));
    }).then(function (buf) { return JSON.parse(new TextDecoder().decode(buf)); });
  }
  ${serveJs}
  function start(files) { gate.hidden = true; serve(files); }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  if (saved) {
    open(u8(saved)).then(start).catch(function () { try { localStorage.removeItem(KEY); } catch (e) {} gate.hidden = false; });
  } else {
    gate.hidden = false;
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    err.textContent = ''; btn.disabled = true; btn.textContent = '正在解锁…';
    var raw;
    derive(pw.value).then(function (r) { raw = r; return open(r); }).then(function (files) {
      if (rem.checked) { try { localStorage.setItem(KEY, b64(raw)); } catch (e) {} }
      start(files);
    }).catch(function () {
      err.textContent = '密码不对，请再试一次。';
      btn.disabled = false; btn.textContent = '进入'; pw.select();
    });
  });
})();
</script>`;
} else {
  const data = JSON.stringify(files).replace(/</g, '\\u003c');
  tail = `<script>
(function () {
  ${serveJs}
  serve(${data});
})();
</script>`;
}
page = page.trimEnd() + '\n' + tail + '\n';

const head = page.slice(0, page.indexOf('<style>'));
const rest = page.slice(page.indexOf('<style>'));
const metas = '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">' +
  (priv ? '\n<meta name="robots" content="noindex, nofollow">' : '');
const bodyStart = priv ? '<div class="gate"' : '<div class="shell">';
const doc = '<!doctype html>\n<html lang="zh-CN">\n<head>\n' + head.replace('<meta charset="utf-8">', metas) +
  rest.replace(bodyStart, '</head>\n<body>\n' + bodyStart) + '</body>\n</html>\n';

// a private build must not carry lesson text in the clear
if (priv) {
  for (const [name, text] of Object.entries(files)) {
    if (name === 'lessons.json') continue;
    const probe = (text.match(/^## .{6,40}/m) || [''])[0];
    if (probe && doc.includes(probe)) throw new Error('build: plaintext of ' + name + ' found in the page');
  }
}

if (preview !== null) {
  mkdirSync(preview, { recursive: true });
  writeFileSync(join(preview, 'index.html'), doc);
  console.log('preview built in', preview, '(unencrypted: serve it on 127.0.0.1 only, delete it afterwards)');
  process.exit(0);
}
mkdirSync(dist, { recursive: true });
writeFileSync(join(dist, 'index.html'), doc);
const robots = join(dist, 'robots.txt');
if (priv) writeFileSync(robots, 'User-agent: *\nDisallow: /\n');
else if (existsSync(robots)) rmSync(robots);
console.log('built dist/index.html', (doc.length / 1024).toFixed(0) + ' KB,', Object.keys(files).length - 1, 'lessons,',
  priv ? 'private (encrypted)' : 'public');
