#!/usr/bin/env python3
"""Builds the iConnectSEM static site into ../site
Content lives in ../content/*.json and src/map.json (made by tools/gen_map.mjs)."""
import html
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DIST = os.path.join(ROOT, "site")
SITE = "https://iconnectsem.com"
PREVIEW_SWITCHER = False   # shows the page-transition picker; set False once a style is chosen
DEFAULT_VT = "morph"

e = html.escape


def load(p):
    with open(os.path.join(ROOT, p)) as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# CONTENT
# ---------------------------------------------------------------------------
FORMAT_CHAPTERS = ["00:00 Introduction and learning objectives", "05:00 Anatomy and biomechanics",
                   "15:00 Clinical presentation and examination", "25:00 Imaging findings and interpretation",
                   "35:00 Management, rehabilitation and return to play", "45:00 Interactive clinical and imaging cases",
                   "55:00 Questions and key learning points"]


def yt_id(v):
    v = (v or "").strip()
    m = re.search(r"(?:youtu\.be/|v=|embed/|shorts/|live/)([A-Za-z0-9_-]{11})", v)
    return m.group(1) if m else (v if re.fullmatch(r"[A-Za-z0-9_-]{11}", v) else "")


def parse_chapters(lines):
    out = []
    for ln in lines:
        m = re.match(r"\s*(?:(\d+):)?(\d{1,2}):(\d{2})\s*[-–—]?\s*(.+)", ln)
        if m:
            h, mi, s, t = m.groups()
            secs = int(h or 0) * 3600 + int(mi) * 60 + int(s)
            out.append({"t": secs, "label": t.strip(), "stamp": ln.split()[0]})
    return out


LECTURES = load("content/lectures.json")["lectures"]
for L in LECTURES:
    L["yt"] = yt_id(L.get("youtube"))
    L["chapters_raw"] = list(L.get("chapters") or [])
    L["planned"] = not L.get("chapters")
    L["chapters"] = parse_chapters(L.get("chapters") or FORMAT_CHAPTERS)
    L.pop("youtube", None)
published = sorted([L for L in LECTURES if L["status"] == "published"], key=lambda L: L.get("date") or "", reverse=True)
LATEST = published[0] if published else LECTURES[0]
MAP = load("src/map.json")

# ---------------------------------------------------------------------------
# SHARED PIECES
# ---------------------------------------------------------------------------
BRAND = ('<span class="brand"><span class="brand-word"><span>i</span><span class="c">C</span><span>onnect</span><b>SEM</b></span>'
         '<span class="brand-tag" aria-hidden="true"><span>Connect</span><span>·</span><span>Learn</span><span>·</span><span>Inspire</span></span></span>')
ARROW = '<svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M5 12h14m-6-6 6 6-6 6"/></svg>'
PLAY = '<svg class="w-4 h-4 ml-0.5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
BOOKMARK = '<svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linejoin="round" d="M6 4h12v17l-6-4-6 4V4z"/></svg>'
IMG_ICON = '<svg class="ph-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.8"/><path d="m4 17 5-5 4 4 3-3 4 4"/></svg>'
NAV = [("Lectures", "/lectures/"), ("Conference", "/conference/"), ("Network", "/network/")]


def ph(desc, cls="", vt=None, tag="Image placeholder"):
    vt_attr = f' data-vt-name="{vt}"' if vt else ""
    return f'<div class="ph {cls}"{vt_attr} role="img" aria-label="{e(desc)}">{IMG_ICON}<div class="ph-inner"><span class="ph-tag">{tag}</span><span class="ph-desc">{e(desc)}</span></div></div>'


def head(title, desc, path):
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js" data-vt="{DEFAULT_VT}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{SITE}{path}" />
  <meta name="theme-color" content="#F7F6F2" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="iConnectSEM" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{SITE}{path}" />
  <meta name="twitter:card" content="summary" />
  <link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/fonts/inter-tight.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="/styles.css?v=__ASSET_V__" />
  <script>(function(d){{d.classList.replace("no-js","js");try{{var v=localStorage.getItem("iconnectsem_vt");if(v)d.dataset.vt=v;var r=sessionStorage.getItem("iconnectsem_dir");if(r)d.dataset.dir=r;}}catch(e){{}}}})(document.documentElement)</script>
</head>
<body>
'''


def header(active):
    def link(n, h):
        on = n == active
        return f'<a href="{h}" class="nav-link{" is-active" if on else ""}"{" aria-current=page" if on else ""}>{n}{"<span class=nav-ind aria-hidden=true></span>" if on else ""}</a>'
    links = "".join(link(n, h) for n, h in NAV)
    mlinks = "".join(f'<a href="{h}" class="block py-4 border-b border-ink/10 font-display text-2xl {"text-ink" if n == active else "text-mute"}">{n}</a>' for n, h in NAV + [("My Vault", "/vault/")])
    vault_on = " bg-ink text-white border-ink" if active == "Vault" else ""
    return f'''
<header class="site-header" id="site-header">
  <div class="wrap h-[72px] md:h-20 flex items-center justify-between gap-6">
    <a href="/" aria-label="iConnectSEM home" class="shrink-0">{BRAND}</a>
    <nav class="hidden md:flex items-center gap-10" aria-label="Main">{links}</nav>
    <div class="flex items-center gap-1.5 sm:gap-2.5">
      <a href="/vault/" class="btn btn-sm px-3 sm:px-4 border border-ink/15 hover:bg-ink/5{vault_on}" aria-label="My Vault">
        {BOOKMARK}<span class="hidden sm:inline">My Vault</span><span data-vault-count class="min-w-[18px] h-[18px] px-1 rounded-full bg-ink/10 text-[10px] font-bold flex items-center justify-center">0</span>
      </a>
      <button type="button" data-action="join" data-tab="student" class="btn btn-sm px-3.5 sm:px-4 bg-ink text-white hover:bg-black">Join free</button>
      <button type="button" data-action="menu" class="md:hidden icon-btn w-9 h-9" aria-label="Menu" aria-expanded="false" aria-controls="mobile-nav">
        <svg class="w-4 h-4 pointer-events-none" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" d="M4 8h16M4 16h16"/></svg>
      </button>
    </div>
  </div>
  <nav id="mobile-nav" class="hidden md:hidden wrap pb-6" aria-label="Mobile">{mlinks}</nav>
</header>
<main>
'''


FOOTER = f'''
</main>
<footer class="bg-white border-t border-ink/10">
  <div class="wrap py-16">
    <div class="grid gap-12 md:grid-cols-12">
      <div class="md:col-span-5 space-y-5">
        <a href="/" aria-label="iConnectSEM home">{BRAND}</a>
        <p class="text-sm text-mute leading-relaxed max-w-xs">Inter-university sport and exercise medicine education for medical and physiotherapy students.</p>
      </div>
      <div class="md:col-span-3">
        <div class="kicker">Programme</div>
        <ul class="mt-5 space-y-3 text-sm">
          <li><a class="hover:text-accent" href="/lectures/">Lectures</a></li>
          <li><a class="hover:text-accent" href="/conference/">Conference</a></li>
          <li><a class="hover:text-accent" href="/network/">Network</a></li>
          <li><a class="hover:text-accent" href="/vault/">My Vault</a></li>
        </ul>
      </div>
      <div class="md:col-span-4">
        <div class="kicker">Get involved</div>
        <ul class="mt-5 space-y-3 text-sm">
          <li><button type="button" data-action="join" data-tab="student" class="hover:text-accent">Join as a student</button></li>
          <li><button type="button" data-action="join" data-tab="university" class="hover:text-accent">Represent your university</button></li>
        </ul>
      </div>
    </div>
    <div class="mt-16 pt-6 border-t border-ink/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-dim">
      <p class="max-w-2xl leading-relaxed">iConnectSEM is a proposed programme. Faculty, partners and dates shown are placeholders subject to confirmation. Clinical images used in teaching are anonymised.</p>
      <p class="shrink-0 flex gap-5"><a class="hover:text-ink" href="/privacy/">Privacy</a><span>© 2026 iConnectSEM</span></p>
    </div>
  </div>
</footer>
'''

THEATRE = f'''
<div id="theatre" class="theatre on-dark" role="dialog" aria-modal="true" aria-labelledby="t-title" aria-hidden="true">
  <div class="h-16 shrink-0 px-4 sm:px-6 flex items-center justify-between gap-4 border-b border-white/10">
    <button type="button" data-action="close-theatre" class="t-btn" aria-label="Close lecture">← <span class="hidden sm:inline">Back</span></button>
    <div class="min-w-0 text-center"><div id="t-code" class="text-[11px] tracking-[0.18em] uppercase text-white/50"></div><div id="t-title-bar" class="font-display font-semibold truncate"></div></div>
    <div class="flex items-center gap-2">
      <button type="button" data-action="t-save" id="t-save" class="t-btn" aria-pressed="false">{BOOKMARK}<span class="hidden sm:inline">Save</span></button>
      <button type="button" data-action="t-complete" id="t-complete" class="t-btn hidden sm:inline-flex">Mark complete</button>
    </div>
  </div>
  <div class="t-body flex-1 min-h-0 grid lg:grid-cols-[minmax(0,1fr)_380px] overflow-y-auto lg:overflow-hidden">
    <div class="p-3 sm:p-6 lg:p-8 flex flex-col items-center justify-start lg:justify-center min-h-0">
      <div id="t-stage" class="relative w-full rounded-xl overflow-hidden bg-black" style="aspect-ratio:16/9;max-width:calc((100vh - 13rem) * 16 / 9)">
        <div id="yt-host" class="absolute inset-0"></div>
        <div id="t-placeholder" class="absolute inset-0 flex flex-col items-center justify-center text-center p-6 bg-[repeating-linear-gradient(135deg,rgba(255,255,255,.04)_0_1px,transparent_1px_14px)]">
          <div class="text-[10px] font-bold tracking-[0.18em] uppercase text-white/40">Video placeholder</div>
          <div id="t-ph-msg" class="mt-3 max-w-md text-white/70 text-sm leading-relaxed"></div>
        </div>
      </div>
      <div class="w-full mt-5 flex flex-wrap items-end justify-between gap-4" style="max-width:calc((100vh - 13rem) * 16 / 9)">
        <div class="min-w-0">
          <h2 id="t-title" class="font-display font-semibold text-xl sm:text-3xl tracking-tight"></h2>
          <p id="t-meta" class="mt-1 text-sm text-white/55"></p>
        </div>
        <div class="w-48 shrink-0"><div class="flex justify-between text-[11px] text-white/50 mb-1.5"><span>Progress</span><span id="t-pct">0%</span></div><div class="h-1 rounded-full bg-white/10 overflow-hidden"><div id="t-bar" class="h-full bg-[#6EA8FF] transition-all duration-700" style="width:0%"></div></div></div>
      </div>
    </div>
    <aside class="border-t lg:border-t-0 lg:border-l border-white/10 flex flex-col min-h-0">
      <div class="p-4 flex gap-1 border-b border-white/10" role="tablist">
        <button type="button" class="t-tab" data-action="t-tab" data-tab="chapters">Chapters</button>
        <button type="button" class="t-tab" data-action="t-tab" data-tab="case">Case</button>
        <button type="button" class="t-tab" data-action="t-tab" data-tab="about">About</button>
      </div>
      <div id="t-panel" class="p-3 sm:p-4 overflow-y-auto flex-1"></div>
    </aside>
  </div>
</div>
'''

REG = '''
<div id="reg-modal" class="layer" role="dialog" aria-modal="true" aria-labelledby="reg-title" data-backdrop>
  <div class="layer-panel max-w-lg max-h-[92vh] overflow-y-auto">
    <div class="px-7 pt-7 pb-5 flex items-start justify-between gap-4">
      <div>
        <h2 id="reg-title" class="font-display font-semibold text-2xl tracking-tight">Join iConnectSEM</h2>
        <p class="text-sm text-mute mt-1">Free for medical and physiotherapy students.</p>
      </div>
      <button type="button" data-action="close-reg" class="icon-btn" aria-label="Close">✕</button>
    </div>
    <div class="px-7"><div class="seg w-full grid grid-cols-2">
      <button type="button" data-action="regtab" data-regtab="student">Join as a student</button>
      <button type="button" data-action="regtab" data-regtab="university">Represent a university</button>
    </div></div>
    <div class="p-7">
      <form id="reg-student" data-reg-form data-kind="student" class="space-y-4">
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>Full name</span><input required name="name" maxlength="120" type="text" autocomplete="name" /></label>
          <label class="field"><span>Email</span><input required name="email" maxlength="200" type="email" autocomplete="email" placeholder="name@university.ac.uk" /></label>
        </div>
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>University or organisation</span><input required name="org" maxlength="200" type="text" /></label>
          <label class="field"><span>I am a</span>
            <select name="role"><option>Medical student</option><option>Physiotherapy student</option><option>Sport science or rehabilitation student</option><option>Doctor in training</option><option>Physiotherapist or allied health professional</option><option>Specialist clinician</option></select>
          </label>
        </div>
        <label class="flex items-start gap-3 text-xs text-mute leading-relaxed"><input required name="consent" type="checkbox" class="mt-0.5 w-4 h-4 accent-[#0E0E10]" /><span>I agree to iConnectSEM storing these details to contact me about the programme. You can ask us to delete them at any time. Read our <a href="/privacy/" target="_blank" class="underline hover:text-accent">privacy notice</a>.</span></label>
        <input name="website" type="text" tabindex="-1" autocomplete="off" class="hidden" aria-hidden="true" />
        <button type="submit" class="btn-dark w-full">Register interest</button>
      </form>
      <div id="reg-university" class="hidden space-y-5">
        <p class="text-sm text-mute leading-relaxed">Each participating university appoints medical and physiotherapy student representatives, who promote events locally, work with sports medicine societies and help shape the programme.</p>
        <div class="p-5 rounded-xl bg-paper border border-ink/10">
          <div class="flex items-center justify-between gap-2 mb-3">
            <span class="kicker">Message for your society</span>
            <button type="button" data-action="copy-pitch" class="btn btn-sm border border-ink/15 hover:bg-ink/5 py-1.5">Copy</button>
          </div>
          <p id="pitch-text" class="text-sm text-mute leading-relaxed">I would like our society to join iConnectSEM, an inter-university sports medicine education programme for medical and physiotherapy students. It offers a free online specialist lecture every two months, led by Professor Waqar A. Bhatti, and an annual conference. I would act as our university representative and promote the programme locally. Would the committee support our participation?</p>
        </div>
        <form data-reg-form data-kind="university" class="space-y-4">
          <div class="grid sm:grid-cols-2 gap-4">
            <label class="field"><span>Your name</span><input required name="name" maxlength="120" type="text" autocomplete="name" /></label>
            <label class="field"><span>University or society</span><input required name="org" maxlength="200" type="text" /></label>
          </div>
          <label class="field"><span>Email</span><input required name="email" maxlength="200" type="email" autocomplete="email" /></label>
        <label class="flex items-start gap-3 text-xs text-mute leading-relaxed"><input required name="consent" type="checkbox" class="mt-0.5 w-4 h-4 accent-[#0E0E10]" /><span>I agree to iConnectSEM storing these details to contact me about the programme. You can ask us to delete them at any time. Read our <a href="/privacy/" target="_blank" class="underline hover:text-accent">privacy notice</a>.</span></label>
        <input name="website" type="text" tabindex="-1" autocomplete="off" class="hidden" aria-hidden="true" />
          <button type="submit" class="btn-dark w-full">Express interest</button>
        </form>
      </div>
    </div>
  </div>
</div>
<div id="toast-container" class="fixed bottom-6 left-1/2 -translate-x-1/2 z-[80] flex flex-col items-center gap-2 pointer-events-none" aria-live="polite"></div>
'''

SWITCHER = '''
<div id="vt-switcher" class="fixed bottom-3 left-3 z-[45] bg-white/90 backdrop-blur border border-ink/10 rounded-2xl shadow-xl p-2.5 sm:p-3 text-xs">
  <div class="flex items-center justify-between gap-3 mb-2"><span class="font-semibold">Page transition <span class="text-dim font-normal">· preview only</span></span><button type="button" data-action="vt-hide" class="text-dim hover:text-ink px-1" aria-label="Hide transition picker">✕</button></div>
  <div class="flex gap-1.5 [&>button]:px-2.5 sm:[&>button]:px-3.5">
    <button type="button" class="chip" data-action="vt" data-vt="fade">Fade</button>
    <button type="button" class="chip" data-action="vt" data-vt="slide">Slide</button>
    <button type="button" class="chip" data-action="vt" data-vt="curtain">Curtain</button>
    <button type="button" class="chip" data-action="vt" data-vt="morph">Morph</button>
  </div>
</div>
'''


def scripts(extra=""):
    data = json.dumps({"lectures": LECTURES}, ensure_ascii=False).replace("</", "<\\/")
    return f'''{THEATRE}{REG}{SWITCHER if PREVIEW_SWITCHER else ""}
<script id="site-data" type="application/json">{data}</script>{extra}
<script src="/app.js?v=__ASSET_V__" defer></script>
</body>
</html>
'''


def sec_head(kicker, title, lead="", right=""):
    lead_html = f'<p class="lead mt-5 max-w-xl" data-reveal style="--d:120ms">{lead}</p>' if lead else ""
    return f'''<div class="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
      <div><div class="kicker" data-reveal>{kicker}</div><h2 class="h2 mt-4 max-w-3xl" data-reveal style="--d:60ms">{title}</h2>{lead_html}</div>{right}</div>'''


def rule_list(items, cls=""):
    return f'<ul class="rule-list {cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def page_top(kicker, title, lead, extra=""):
    return f'''
<section class="pt-36 sm:pt-44 pb-12 sm:pb-16">
  <div class="wrap">
    <div class="kicker" data-reveal>{kicker}</div>
    <h1 class="vt-title display mt-5 text-[2.8rem] sm:text-7xl lg:text-[5.6rem] max-w-5xl" data-reveal style="--d:60ms">{title}</h1>
    <p class="lead mt-6 max-w-2xl" data-reveal style="--d:120ms">{lead}</p>
    {extra}
  </div>
</section>'''


def lcard(L):
    media = (f'<img src="https://i.ytimg.com/vi/{L["yt"]}/hqdefault.jpg" alt="" loading="lazy" decoding="async" />' if L["yt"]
             else ph(L["image_note"], tag="Thumbnail placeholder"))
    badge = '<span class="badge bg-accentSoft text-accent">Upcoming</span>' if L["status"] != "published" else '<span class="badge bg-ink text-white">Watch now</span>'
    return f'''<article class="lcard group" data-lid="{L["id"]}">
      <div class="lcard-media">{media}
        <button type="button" class="absolute inset-0" data-action="play" data-id="{L["id"]}" aria-label="Open {e(L["title"])}"></button>
        <span class="lcard-play pointer-events-none">{PLAY}</span>
        <button type="button" class="save-btn" data-action="save" data-id="{L["id"]}" data-save-btn="{L["id"]}" aria-label="Save {e(L["title"])}">{BOOKMARK}</button>
        <div class="lcard-progress" data-progress="{L["id"]}"><span style="width:0%"></span></div>
      </div>
      <div class="pt-4">
        <div class="flex items-center gap-2 text-xs text-mute"><span class="font-semibold tracking-wider uppercase">{L["code"]}</span><span>·</span><span>60 min</span><span class="ml-auto">{badge}</span></div>
        <h3 class="mt-2 font-display font-semibold text-xl tracking-tight leading-snug"><button type="button" data-action="play" data-id="{L["id"]}" class="text-left hover:text-accent transition">{e(L["title"])}</button></h3>
        <p class="mt-1.5 text-sm text-mute">{e(L["focus"])}</p>
      </div>
    </article>'''


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
def branch(n, title, text, href, desc, vt, d):
    return f'''<a href="{href}" class="group block" data-reveal style="--d:{d}ms">
      <div class="tile aspect-[4/5] rounded-2xl">{ph(desc, "absolute inset-0", vt=vt)}</div>
      <div class="pt-5 flex items-start justify-between gap-4">
        <div><span class="font-mono text-xs text-dim">{n}</span><h3 class="mt-1 h3">{title}</h3><p class="mt-2 text-[15px] text-mute leading-relaxed max-w-sm">{text}</p></div>
        <span class="tile-arrow mt-8 shrink-0 w-10 h-10 rounded-full border border-ink/15 flex items-center justify-center group-hover:bg-ink group-hover:text-white transition">{ARROW}</span>
      </div>
    </a>'''


L = LATEST
latest_media = (f'<img src="https://i.ytimg.com/vi/{L["yt"]}/maxresdefault.jpg" alt="" class="absolute inset-0 w-full h-full object-cover" />' if L["yt"]
                else ph("Video thumbnail: the newest lecture recording. Uses the YouTube thumbnail automatically once a video link is added.", "absolute inset-0", tag="Latest video placeholder"))
latest_chapters = "".join(f'<li><button type="button" data-action="play" data-id="{L["id"]}" data-at="{c["t"]}" class="w-full text-left py-3 border-b border-ink/10 flex gap-5 hover:text-accent transition"><span class="font-mono text-xs text-accent w-12 pt-0.5">{c["stamp"]}</span><span class="text-[15px]">{e(c["label"])}</span></button></li>' for c in L["chapters"][:5])

HOME = f'''
<section class="pt-36 sm:pt-44 pb-16 sm:pb-24">
  <div class="wrap grid lg:grid-cols-12 gap-12 lg:gap-16 items-end">
    <div class="lg:col-span-7">
      <div class="kicker" data-reveal>Inter-university sports medicine education</div>
      <h1 class="vt-title display mt-5 text-[2.9rem] sm:text-7xl lg:text-[5.4rem]" data-reveal style="--d:60ms">Specialist sports medicine teaching, shared across universities.</h1>
      <p class="lead mt-7 max-w-xl" data-reveal style="--d:120ms">Free online lectures, an annual conference and a national network connecting students with clinicians from elite sport, academic medicine and the NHS.</p>
      <div class="mt-10 flex flex-wrap gap-3" data-reveal style="--d:180ms">
        <button type="button" data-action="play" data-id="{L["id"]}" class="btn-dark">{PLAY} Watch the latest lecture</button>
        <button type="button" data-action="join" data-tab="student" class="btn-line">Join free</button>
      </div>
    </div>
    <div class="lg:col-span-5" data-reveal style="--d:200ms">
      <div class="tile aspect-[4/5] rounded-2xl">{ph("Photo: specialist teaching a small group of students at a clinical examination station. Natural light, candid, 4:5.", "absolute inset-0")}</div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10" id="latest-section">
  <div class="wrap">
    {sec_head("Latest lecture", "Now showing.", right='<a href="/lectures/" class="btn-line btn-sm" data-reveal>All lectures</a>')}
    <div class="grid lg:grid-cols-12 gap-10" id="latest-lecture">
      <div class="lg:col-span-8" data-reveal>
        <div class="lcard group">
          <div class="lcard-media rounded-2xl">{latest_media}
            <button type="button" class="absolute inset-0" data-action="play" data-id="{L["id"]}" aria-label="Play {e(L["title"])}"></button>
            <span class="lcard-play w-16 h-16 bottom-6 left-6 pointer-events-none">{PLAY}</span>
            <div class="lcard-progress" data-progress="{L["id"]}"><span style="width:0%"></span></div>
          </div>
        </div>
      </div>
      <div class="lg:col-span-4 flex flex-col" data-reveal style="--d:120ms">
        <div class="text-xs font-semibold tracking-wider uppercase text-mute">{L["code"]} · 60 min</div>
        <h3 class="mt-3 h3">{e(L["title"])}</h3>
        <p class="mt-2 text-sm text-mute">{e(L["date_label"])}<br/>{e(L["speakers"])}</p>
        <div class="mt-6 kicker">Chapters</div>
        <ol class="mt-2">{latest_chapters}</ol>
        <button type="button" data-action="play" data-id="{L["id"]}" class="btn-dark mt-6 self-start">{PLAY} Watch now</button>
      </div>
    </div>
  </div>
</section>

<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("The programme", "Three branches. One network.")}
    <div class="grid md:grid-cols-3 gap-8">
      {branch("01", "Lectures", "Six 60-minute online sessions a year, built around real clinical and imaging cases.", "/lectures/", "Photo: a live online lecture in progress, presenter and slides, 4:5", "branch-lectures", 0)}
      {branch("02", "Conference", "An annual in-person meeting with keynotes, live ultrasound and practical workshops.", "/conference/", "Photo: delegates in a lecture theatre during a keynote, 4:5", "branch-conference", 120)}
      {branch("03", "Network", "Representatives across UK universities, working with a multidisciplinary faculty.", "/network/", "Photo: students from different universities working together at a workshop, 4:5", "branch-network", 240)}
    </div>
  </div>
</section>

<section class="py-24 sm:py-32 bg-white border-y border-ink/10">
  <div class="wrap grid md:grid-cols-2 gap-14">
    <div data-reveal>
      <div class="kicker">For students</div>
      <h3 class="mt-4 h3">Learn from the people doing the work.</h3>
      {rule_list(["Direct access to experienced specialist clinicians", "Stronger MRI and ultrasound interpretation", "Clinical reasoning, rehabilitation and return-to-play decisions", "Mentorship and research opportunities", "Certificates of participation"], "mt-8")}
    </div>
    <div data-reveal style="--d:120ms">
      <div class="kicker">For faculty</div>
      <h3 class="mt-4 h3">Teach nationally, from anywhere.</h3>
      {rule_list(["A professional profile and recognition of teaching", "A national educational presence", "Attendance data and student feedback", "Supporting evidence for appraisal", "Collaboration across specialties"], "mt-8")}
    </div>
  </div>
</section>

<section class="py-28 sm:py-36 bg-ink text-white">
  <div class="wrap grid lg:grid-cols-12 gap-10 items-end">
    <div class="lg:col-span-8"><h2 class="h2" data-reveal>Bring iConnectSEM to your university.</h2>
      <p class="mt-5 text-lg text-white/60 max-w-lg" data-reveal style="--d:80ms">We welcome student representatives, specialist clinicians and partners.</p></div>
    <div class="lg:col-span-4 flex flex-wrap gap-3 lg:justify-end" data-reveal style="--d:160ms">
      <button type="button" data-action="join" data-tab="university" class="btn bg-white text-ink px-6 py-3.5 hover:scale-[1.02]">Represent your university</button>
    </div>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# LECTURES
# ---------------------------------------------------------------------------
TOPICS = ["Bone stress injuries in athletes", "Muscle injury classification and prognosis", "Ultrasound-guided tendon interventions",
          "Platelet-rich plasma and orthobiologics", "Pre-signing medical assessments in professional football", "Drugs in sport and anti-doping",
          "Injury prevention and rehabilitation", "Return-to-play decision-making", "The multidisciplinary team in elite sport",
          "Sports injuries in female athletes", "Paediatric and adolescent sports injuries", "Career pathways in sport and exercise medicine"]
fmt_rows = "".join(f'<li class="grid grid-cols-[5rem_1fr] gap-6 items-baseline"><span class="font-mono text-sm text-accent">{c.split()[0]}</span><span>{c.split(" ", 1)[1]}</span></li>' for c in FORMAT_CHAPTERS)

LECTURES_PAGE = page_top("Lectures", "Online specialist lectures, every two months.",
    "Six 60-minute sessions a year, taught jointly by clinicians from across the multidisciplinary team. Watch recordings with chapters, save them to your Vault and track your progress.") + f'''
<section class="pb-16">
  <div class="wrap"><div class="tile aspect-[21/9] rounded-2xl" data-reveal>{ph("Photo: lecture theatre during a live iConnectSEM session, wide, 21:9", "absolute inset-0", vt="branch-lectures")}</div></div>
</section>

<section class="py-20 sm:py-24">
  <div class="wrap">
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-5 mb-10" data-reveal>
      <div class="flex flex-wrap gap-2" role="tablist" aria-label="Filter lectures">
        <button type="button" class="chip" data-action="lfilter" data-f="all">All</button>
        <button type="button" class="chip" data-action="lfilter" data-f="saved">Saved</button>
        <button type="button" class="chip" data-action="lfilter" data-f="progress">In progress</button>
        <button type="button" class="chip" data-action="lfilter" data-f="done">Completed</button>
      </div>
      <label class="relative"><span class="sr-only">Search lectures</span>
        <input id="library-search" type="search" placeholder="Search topics" class="w-full lg:w-72 px-4 py-2.5 rounded-full bg-white border border-ink/15 text-sm placeholder:text-dim focus:outline-none focus:border-accent" /></label>
    </div>
    <h2 class="h3 mb-8" data-reveal>Year one: overuse injuries</h2>
    <div id="library-grid" class="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-12">{"".join(lcard(x) for x in LECTURES)}</div>
    <p id="library-empty" class="hidden py-16 text-center text-mute border-y border-ink/10">No lectures match this view.</p>
  </div>
</section>

<section class="py-24 sm:py-32 bg-white border-y border-ink/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-5">
      <div class="kicker" data-reveal>Lecture format</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">The same clear structure, every session.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Each chapter is timestamped in the recording, so you can jump straight to imaging, management or the cases.</p>
    </div>
    <ol class="lg:col-span-7 rule-list" data-reveal style="--d:120ms">{fmt_rows}</ol>
  </div>
</section>

<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("In development", "Future topics.", "Further sessions will build on the core curriculum.")}
    <ul class="rule-list grid md:grid-cols-2 md:gap-x-14" data-reveal>{"".join(f'<li class="flex gap-5"><span class="font-mono text-xs text-dim pt-1 w-6">{i:02d}</span><span>{t}</span></li>' for i, t in enumerate(TOPICS, 1))}</ul>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# VAULT
# ---------------------------------------------------------------------------
def vault_section(key, title, empty):
    return f'''<section class="py-14 border-t border-ink/10" data-vsec="{key}">
      <div class="flex items-baseline justify-between gap-4 mb-8"><h2 class="h3">{title}</h2><span class="text-sm text-mute" data-vcount="{key}"></span></div>
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-12" data-vgrid="{key}"></div>
      <p class="hidden text-mute" data-vempty="{key}">{empty}</p>
    </section>'''


VAULT = page_top("My Vault", "Your lectures, in one place.",
    "Pick up where you left off, keep the sessions you want to revisit and see your progress through the curriculum. Your Vault is saved on this device until member accounts launch.") + f'''
<section class="pb-8">
  <div class="wrap grid grid-cols-2 lg:grid-cols-4 border-y border-ink/10" data-reveal>
    <div class="py-7 pr-6"><div class="kicker">Completed</div><div class="mt-2 font-display text-4xl font-semibold" data-stat="done">0</div><div class="text-xs text-mute mt-1">of {len(LECTURES)} sessions</div></div>
    <div class="py-7 px-6 border-l border-ink/10"><div class="kicker">In progress</div><div class="mt-2 font-display text-4xl font-semibold" data-stat="progress">0</div></div>
    <div class="py-7 px-6 lg:border-l border-ink/10 border-t lg:border-t-0"><div class="kicker">Saved</div><div class="mt-2 font-display text-4xl font-semibold" data-stat="saved">0</div></div>
    <div class="py-7 px-6 border-l border-ink/10 border-t lg:border-t-0"><div class="kicker">Cases answered</div><div class="mt-2 font-display text-4xl font-semibold" data-stat="cases">0</div></div>
  </div>
</section>
<div class="wrap">
  {vault_section("progress", "Continue watching", "Nothing in progress. Start any lecture and it will appear here.")}
  {vault_section("saved", "Saved", "Use the bookmark on any lecture to save it here.")}
  {vault_section("done", "Completed", "Lectures you finish, or mark complete, appear here.")}
  <section class="py-14 border-t border-ink/10">
    <h2 class="h3">Coming with member accounts</h2>
    <div class="mt-8 grid md:grid-cols-3 gap-6">
      <div class="p-6 rounded-2xl bg-white border border-ink/10"><span class="tbc">Planned</span><h3 class="mt-4 font-display font-semibold text-lg">Sync across devices</h3><p class="mt-2 text-sm text-mute">Sign in once and your Vault follows you from phone to laptop.</p></div>
      <div class="p-6 rounded-2xl bg-white border border-ink/10"><span class="tbc">Planned</span><h3 class="mt-4 font-display font-semibold text-lg">Certificates</h3><p class="mt-2 text-sm text-mute">Download a certificate of participation for each completed lecture.</p></div>
      <div class="p-6 rounded-2xl bg-white border border-ink/10"><span class="tbc">Planned</span><h3 class="mt-4 font-display font-semibold text-lg">Learning record</h3><p class="mt-2 text-sm text-mute">A printable record of sessions and cases for your portfolio.</p></div>
    </div>
  </section>
</div>
<div class="h-16"></div>
'''

# ---------------------------------------------------------------------------
# CONFERENCE (modelled on the structure of established SEM conference sites)
# ---------------------------------------------------------------------------
PROGRAMME = [
    ("08:30", "Registration and coffee", "Foyer", "connect", ""),
    ("09:15", "Welcome and opening remarks", "Main hall", "learn", "Programme leadership"),
    ("09:30", "Keynote: The multidisciplinary team in elite sport", "Main hall", "learn", "Keynote speaker TBC"),
    ("10:30", "Shoulder and elbow: from examination to imaging", "Main hall", "learn", "Faculty TBC"),
    ("10:30", "Live ultrasound demonstration: shoulder", "Room 2", "practise", "Faculty TBC"),
    ("11:30", "Clinical examination workshop: knee and hip", "Skills lab", "practise", "Faculty TBC"),
    ("12:30", "Lunch and exhibition", "Exhibition hall", "connect", ""),
    ("13:30", "MRI interpretation workshop", "Room 2", "practise", "Faculty TBC"),
    ("13:30", "Bone stress injuries and the female athlete", "Main hall", "learn", "Faculty TBC"),
    ("14:30", "Rehabilitation and return to play workshop", "Skills lab", "practise", "Faculty TBC"),
    ("15:30", "Careers in sport and exercise medicine: panel", "Main hall", "connect", "Panel TBC"),
    ("16:30", "Closing keynote", "Main hall", "learn", "Keynote speaker TBC"),
    ("17:15", "Networking reception", "Foyer", "connect", ""),
]
STREAM = {"learn": ("Learn", "bg-accentSoft text-accent"), "practise": ("Practise", "bg-[#E9F6EE] text-[#1E7A46]"), "connect": ("Connect", "bg-[#F6EFE4] text-[#94601B]")}
prog_html = "".join(f'''<li class="grid grid-cols-[4.5rem_1fr] sm:grid-cols-[6rem_1fr_auto] gap-x-6 gap-y-1 py-5 border-t border-ink/10" data-stream="{s}">
  <span class="font-mono text-sm pt-0.5">{t}</span>
  <div><div class="font-medium text-[16px]">{e(title)}</div><div class="text-sm text-mute mt-0.5">{e(room)}{(" · " + e(who)) if who else ""}</div></div>
  <span class="col-start-2 sm:col-start-3 justify-self-start sm:justify-self-end badge {STREAM[s][1]}">{STREAM[s][0]}</span></li>''' for t, title, room, s, who in PROGRAMME)

AUDIENCE = ["Medical students", "Physiotherapy students", "Sport science and rehabilitation students", "Foundation and specialty doctors",
            "GPs with an interest in sport", "Sport and exercise medicine physicians", "Musculoskeletal radiologists", "Orthopaedic surgeons",
            "Physiotherapists", "Sports rehabilitators and sports scientists"]
FAQ = [("Who can attend?", "All healthcare professionals and students with an interest in sport and exercise medicine."),
       ("When will registration open?", "Registration opens once the date and venue are confirmed. Register your interest to be told first."),
       ("Will the conference carry CPD?", "CPD accreditation will be applied for. Details to be confirmed."),
       ("Is lunch included?", "Refreshments and lunch are planned to be provided. To be confirmed."),
       ("Will sessions be recorded?", "Selected keynotes may be recorded and added to the lecture library for members. To be confirmed."),
       ("Is the venue accessible?", "We will choose a fully accessible venue and publish access information with the venue details."),
       ("How can my organisation sponsor or exhibit?", "Sponsorship and exhibition packages will be available. Sponsors have no influence on educational content.")]
faq_html = "".join(f'<details class="faq border-t border-ink/10"><summary>{e(q)}</summary><p class="pb-6 -mt-1 text-mute leading-relaxed max-w-2xl">{e(a)}</p></details>' for q, a in FAQ)
speakers = "".join(f'''<div data-reveal style="--d:{i * 60}ms"><div class="tile aspect-[4/5] rounded-2xl">{ph("Speaker portrait, 4:5", "absolute inset-0")}</div>
  <div class="mt-4 font-display font-semibold text-lg">Speaker to be announced</div><div class="text-sm text-mute">{role}</div></div>''' for i, role in enumerate(
    ["Keynote · Sport and exercise medicine", "Keynote · Musculoskeletal radiology", "Orthopaedic surgery", "Physiotherapy and rehabilitation"]))

CONFERENCE = f'''
<section class="pt-36 sm:pt-44 pb-12">
  <div class="wrap">
    <div class="flex flex-wrap items-center gap-3" data-reveal><span class="kicker">Annual conference</span><span class="tbc">Details to be confirmed</span></div>
    <h1 class="vt-title display mt-5 text-[2.8rem] sm:text-7xl lg:text-[5.6rem] max-w-5xl" data-reveal style="--d:60ms">1st Annual iConnectSEM Conference 2027</h1>
    <div class="mt-8 flex flex-wrap gap-x-10 gap-y-3 text-lg" data-reveal style="--d:120ms">
      <span><span class="text-mute">Date</span> &nbsp;Saturday 12 June 2027 <span class="tbc">TBC</span></span>
      <span><span class="text-mute">Venue</span> &nbsp;Manchester <span class="tbc">TBC</span></span>
    </div>
    <div class="mt-10 flex flex-wrap gap-3" data-reveal style="--d:180ms">
      <button type="button" data-action="join" data-tab="student" class="btn-dark">Register interest</button>
      <a href="#programme" class="btn-line">View draft programme</a>
    </div>
  </div>
</section>
<section class="pb-20"><div class="wrap"><div class="tile aspect-[21/9] rounded-2xl" data-reveal>{ph("Video or photo: conference showreel, auditorium and workshops, wide 21:9", "absolute inset-0", vt="branch-conference", tag="Showreel placeholder")}</div></div></section>

<section class="py-20 sm:py-28 border-t border-ink/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-5"><div class="kicker" data-reveal>What to expect</div><h2 class="h2 mt-4" data-reveal style="--d:60ms">One day. Learn, practise and connect.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">A face-to-face meeting for healthcare professionals and students interested in sport and exercise medicine, built around keynotes, hands-on workshops and time to meet the people shaping the field.</p></div>
    <div class="lg:col-span-6 lg:col-start-7 grid sm:grid-cols-2 gap-8" data-reveal style="--d:120ms">
      <div><div class="font-display font-semibold text-xl">Keynotes</div><p class="mt-2 text-sm text-mute">Leaders in sport and exercise medicine, radiology and surgery.</p></div>
      <div><div class="font-display font-semibold text-xl">Live ultrasound</div><p class="mt-2 text-sm text-mute">Demonstrations of dynamic musculoskeletal scanning.</p></div>
      <div><div class="font-display font-semibold text-xl">Workshops</div><p class="mt-2 text-sm text-mute">Examination, MRI interpretation and rehabilitation in small groups.</p></div>
      <div><div class="font-display font-semibold text-xl">Careers and networking</div><p class="mt-2 text-sm text-mute">Meet faculty and peers across universities and professions.</p></div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-5"><div class="kicker" data-reveal>Who it's for</div><h2 class="h2 mt-4" data-reveal style="--d:60ms">Open to all healthcare professionals and students.</h2></div>
    <ul class="lg:col-span-6 lg:col-start-7 rule-list grid sm:grid-cols-2 sm:gap-x-10" data-reveal style="--d:120ms">{"".join(f"<li>{a}</li>" for a in AUDIENCE)}</ul>
  </div>
</section>

<section class="py-16 border-b border-ink/10">
  <div class="wrap grid grid-cols-2 lg:grid-cols-4" data-reveal>
    <div class="py-6 pr-6"><div class="font-display font-semibold text-5xl">250</div><div class="text-sm text-mute mt-1">Delegates (target)</div></div>
    <div class="py-6 px-6 border-l border-ink/10"><div class="font-display font-semibold text-5xl">20+</div><div class="text-sm text-mute mt-1">Speakers</div></div>
    <div class="py-6 px-6 lg:border-l border-ink/10"><div class="font-display font-semibold text-5xl">8</div><div class="text-sm text-mute mt-1">Workshops</div></div>
    <div class="py-6 px-6 border-l border-ink/10"><div class="font-display font-semibold text-5xl">1</div><div class="text-sm text-mute mt-1">Day</div></div>
  </div>
</section>

<section id="programme" class="py-20 sm:py-28 scroll-mt-24">
  <div class="wrap">
    {sec_head("Draft programme", "Programme.", "Indicative timings and sessions. The final programme will be published once faculty are confirmed.", right='<div class="flex flex-wrap gap-2" data-reveal><button class="chip" data-action="stream" data-s="all">All</button><button class="chip" data-action="stream" data-s="learn">Learn</button><button class="chip" data-action="stream" data-s="practise">Practise</button><button class="chip" data-action="stream" data-s="connect">Connect</button></div>')}
    <ol id="programme-list" class="border-b border-ink/10" data-reveal>{prog_html}</ol>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10">
  <div class="wrap">
    {sec_head("Speakers", "Learn from leading experts.", "Speakers are invited by the programme committee and will be announced in stages.")}
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-6">{speakers}</div>
  </div>
</section>

<section class="py-20 sm:py-28">
  <div class="wrap grid lg:grid-cols-12 gap-12">
    <div class="lg:col-span-6" data-reveal><div class="tile aspect-[4/3] rounded-2xl">{ph("Photo: venue exterior or main hall, 4:3", "absolute inset-0")}</div></div>
    <div class="lg:col-span-5 lg:col-start-8">
      <div class="kicker" data-reveal>Venue and travel</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">Manchester <span class="tbc">TBC</span></h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Venue name and address to be confirmed: a participating university or conference centre with good rail links.</p>
      <ul class="rule-list mt-8" data-reveal style="--d:160ms">
        <li><span class="font-medium">Rail</span> <span class="text-mute">· Nearest station and walking time TBC</span></li>
        <li><span class="font-medium">Tram and bus</span> <span class="text-mute">· Local routes TBC</span></li>
        <li><span class="font-medium">Air</span> <span class="text-mute">· Nearest airport and transfer TBC</span></li>
        <li><span class="font-medium">Accommodation</span> <span class="text-mute">· Partner hotels and any delegate rate TBC</span></li>
      </ul>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-ink text-white">
  <div class="wrap grid md:grid-cols-2 gap-14">
    <div data-reveal><div class="text-[11px] font-semibold tracking-[0.2em] uppercase text-white/50">Evening</div><h3 class="mt-4 font-display font-semibold text-3xl tracking-tight">Networking reception</h3>
      <p class="mt-4 text-white/65 leading-relaxed">Drinks and conversation with faculty, representatives and delegates from across the network. 17:15 onwards. Details TBC.</p></div>
    <div data-reveal style="--d:120ms"><div class="text-[11px] font-semibold tracking-[0.2em] uppercase text-white/50">Morning</div><h3 class="mt-4 font-display font-semibold text-3xl tracking-tight">Conference 5k run</h3>
      <p class="mt-4 text-white/65 leading-relaxed">An optional, free 5k before registration opens. Route and timing TBC.</p></div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10">
  <div class="wrap">
    {sec_head("Partners", "Sponsors and exhibitors.", "Sponsorship helps keep student places free or affordable. Sponsors have no influence on educational content, clinical recommendations or faculty independence.")}
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4" data-reveal>{"".join(f'<div class="tile aspect-[3/2] rounded-xl">{ph("Sponsor logo", "absolute inset-0", tag="Logo")}</div>' for _ in range(4))}</div>
    <button type="button" data-action="join" data-tab="university" class="btn-line mt-10">Sponsorship enquiries</button>
  </div>
</section>

<section class="py-20 sm:py-28">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-4"><div class="kicker" data-reveal>FAQs</div><h2 class="h2 mt-4" data-reveal style="--d:60ms">Questions.</h2>
      <p class="lead mt-5" data-reveal>The programme is reviewed by Dr Sam Kim with the programme leadership and student representatives.</p></div>
    <div class="lg:col-span-7 lg:col-start-6 border-b border-ink/10" data-reveal style="--d:120ms">{faq_html}</div>
  </div>
</section>

<section class="py-28 sm:py-36 bg-ink text-white text-center">
  <div class="wrap">
    <h2 class="h2" data-reveal>Book your place.</h2>
    <p class="mt-5 text-lg text-white/60 max-w-md mx-auto" data-reveal style="--d:80ms">Registration opens once details are confirmed. Register your interest to hear first about dates and keynote announcements.</p>
    <div class="mt-10" data-reveal style="--d:160ms"><button type="button" data-action="join" data-tab="student" class="btn bg-white text-ink px-6 py-3.5 hover:scale-[1.02]">Register interest</button></div>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# NETWORK
# ---------------------------------------------------------------------------
def course_tags(u):
    return " ".join(k for k in ("med", "physio", "sport", "rehab") if u.get(k)) + (" rep" if u.get("rep") else "")


dots = []
for i, u in enumerate(MAP["universities"]):
    is_rep = bool(u.get("rep"))
    halo = f'<circle cx="{u["x"]}" cy="{u["y"]}" r="11" fill="#2F6FE0" fill-opacity=".14" class="pointer-events-none"><animate attributeName="r" values="7;13;7" dur="2.6s" repeatCount="indefinite"/><animate attributeName="fill-opacity" values=".22;0;.22" dur="2.6s" repeatCount="indefinite"/></circle>' if is_rep else ""
    dots.append(f'{halo}<circle class="map-dot" data-i="{i}" data-tags="{course_tags(u)}" cx="{u["x"]}" cy="{u["y"]}" r="{6 if is_rep else 4.2}" fill="{"#2F6FE0" if is_rep else "#0E0E10"}" fill-opacity="{1 if is_rep else .55}" tabindex="0" role="button" aria-label="{e(u["name"])}"/>')
MAP_SVG = f'''<svg viewBox="0 0 {MAP["width"]} {MAP["height"]}" class="w-full h-auto" id="uk-map" aria-label="Map of UK universities">
  <path d="{MAP["ie"]}" fill="#ECEAE3"/>
  <path d="{MAP["uk"]}" fill="#FFFFFF" stroke="#D9D6CD" stroke-width="1"/>
  {"".join(dots)}
</svg>'''
UNI_LIST = "".join(f'<li class="flex justify-between gap-4 py-2.5 border-t border-ink/10 text-sm break-inside-avoid" data-tags="{course_tags(u)}"><span>{e(u["name"])}</span><span class="text-mute text-right">{e(u["city"])}</span></li>' for u in sorted(MAP["universities"], key=lambda u: u["name"]))

# Specialist web: discipline hubs with placeholder roles, cross-linked like a multidisciplinary team
WEB = [("MSK & Sports Radiology", ["Consultant MSK radiologist", "Sports imaging fellow"]),
       ("Sport & Exercise Medicine", ["SEM consultant", "Team physician", "SEM registrar"]),
       ("Orthopaedic Surgery", ["Shoulder & elbow surgeon", "Hip & knee surgeon", "Foot & ankle surgeon"]),
       ("Physiotherapy", ["MSK physiotherapist", "Sports physiotherapist"]),
       ("Sports Science", ["Strength & conditioning coach", "Sport scientist"]),
       ("Rehabilitation", ["Sports rehabilitator", "Rehabilitation consultant"])]
CROSS = [("Consultant MSK radiologist", "SEM consultant"), ("Consultant MSK radiologist", "Shoulder & elbow surgeon"), ("Sports imaging fellow", "Hip & knee surgeon"),
         ("SEM consultant", "Sports physiotherapist"), ("Team physician", "Strength & conditioning coach"), ("Team physician", "Sports rehabilitator"),
         ("Hip & knee surgeon", "MSK physiotherapist"), ("Foot & ankle surgeon", "Rehabilitation consultant"), ("Sports physiotherapist", "Sports rehabilitator"),
         ("Sport scientist", "Rehabilitation consultant"), ("SEM registrar", "Consultant MSK radiologist"), ("Shoulder & elbow surgeon", "Sports physiotherapist"),
         ("Strength & conditioning coach", "Sports physiotherapist"), ("Sport scientist", "SEM consultant")]
nodes, edges = {"iConnectSEM": (0, 0, 0)}, []
R1, R2 = 150, 300
roles_total = sum(len(r) for _, r in WEB)
k = 0
for j, (disc, roles) in enumerate(WEB):
    a0 = (k + (len(roles) - 1) / 2) / roles_total * 2 * math.pi - math.pi / 2
    nodes[disc] = (R1 * math.cos(a0), R1 * math.sin(a0), 1)
    edges.append(("iConnectSEM", disc))
    for r in roles:
        a = k / roles_total * 2 * math.pi - math.pi / 2
        nodes[r] = (R2 * math.cos(a), R2 * math.sin(a), 2)
        edges.append((disc, r))
        k += 1
edges += CROSS
nid = {n: i for i, n in enumerate(nodes)}


def web_node(name):
    x, y, lvl = nodes[name]
    i = nid[name]
    head = f'<g class="web-node" data-n="{i}" transform="translate({x:.1f},{y:.1f})" tabindex="0" role="button" aria-label="{e(name)}">'
    if lvl == 0:
        return head + '<circle r="46" fill="#0E0E10"/><text y="5" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">iConnectSEM</text></g>'
    ang = math.atan2(y, x)
    c, s_ = math.cos(ang), math.sin(ang)
    if lvl == 1:
        anchor = "start" if c > .2 else "end" if c < -.2 else "middle"
        return head + f'<circle r="16" fill="transparent"/><circle r="9" fill="#2F6FE0"/><text x="{14 * c:.1f}" y="{14 * s_ + 4:.1f}" text-anchor="{anchor}" font-size="12.5" font-weight="650" fill="#0E0E10">{e(name)}</text></g>'
    anchor = "start" if c > .15 else "end" if c < -.15 else "middle"
    tx = 12 * c
    if s_ < -.75:
        ly, ty = -26, -13
    elif s_ > .75:
        ly, ty = 22, 35
    else:
        ly, ty = 4, 17
    return head + f'<circle r="14" fill="transparent"/><circle r="6" fill="#fff" stroke="#0E0E10" stroke-width="1.5"/><text x="{tx:.1f}" y="{ly}" text-anchor="{anchor}" font-size="11.5" fill="#5E5E66">{e(name)}</text><text x="{tx:.1f}" y="{ty}" text-anchor="{anchor}" font-size="9.5" fill="#2F6FE0" font-weight="700">TBC</text></g>'


web_edges = "".join(f'<path class="web-edge" data-a="{nid[a]}" data-b="{nid[b]}" fill="none" stroke="#0E0E10" stroke-opacity="{.14 if (a, b) in CROSS else .35}" stroke-width="1"/>' for a, b in edges)
WEB_SVG = f'<svg viewBox="-470 -400 940 800" class="w-full h-auto web select-none" id="web" aria-label="Interactive network of specialist disciplines">{web_edges}{"".join(web_node(n) for n in nodes)}</svg>'

LEADERS = [("Professor Waqar A. Bhatti", "FRCS (Ed), FRCR", "Founder and Programme Director", "Programme lead and educational reviewer. Consultant musculoskeletal and sports radiologist."),
           ("Dr Sam Kim", "", "Conference Programme Reviewer", "Reviews the annual conference programme with the leadership and student representatives."),
           ("Miss Sana Ahmad", "", "Inter-University Student President", "Leads the network of university student representatives.")]
leaders = "".join(f'''<div data-reveal style="--d:{i * 100}ms">
  <div class="tile aspect-[4/5] rounded-2xl">{ph("Portrait photo, 4:5", "absolute inset-0")}</div>
  <div class="kicker mt-6">{r}</div>
  <h3 class="mt-2 font-display font-semibold text-2xl tracking-tight">{n}</h3>{f'<div class="text-xs text-dim mt-1">{c}</div>' if c else ''}
  <p class="mt-3 text-[15px] text-mute leading-relaxed">{d}</p></div>''' for i, (n, c, r, d) in enumerate(LEADERS))
REPS = [u for u in MAP["universities"] if u.get("rep")]
reps = "".join(f'<li class="flex justify-between gap-6"><span>{e(u["name"])}</span><span class="text-mute">{e(u["rep"])}</span></li>' for u in REPS)
PARTNERS = ["UK medical schools", "University physiotherapy departments", "University sports medicine societies", "NHS specialist departments",
            "Professional sporting organisations", "Faculty of Sport and Exercise Medicine (FSEM)", "British Association of Sport and Exercise Medicine (BASEM)",
            "Radiology, orthopaedic and physiotherapy professional bodies", "Regional sports medicine networks"]
n_all = len(MAP["universities"])

NETWORK = page_top("Network", "A national network for sports medicine education.",
    "Students, universities and specialist clinicians working together, with representatives at every participating university.") + f'''
<section class="pb-16"><div class="wrap"><div class="tile aspect-[21/9] rounded-2xl" data-reveal>{ph("Photo: students and clinicians from several universities together at a workshop, wide 21:9", "absolute inset-0", vt="branch-network")}</div></div></section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10">
  <div class="wrap">
    {sec_head("The map", "Where the network reaches.", "Universities across the UK with medical schools, physiotherapy, sport science and rehabilitation courses. Highlighted points already have an iConnectSEM representative.")}
    <div class="grid lg:grid-cols-12 gap-10 items-start">
      <div class="lg:col-span-7 relative" data-reveal>
        <div class="flex flex-wrap gap-2 mb-6" role="toolbar" aria-label="Filter universities">
          <button type="button" class="chip" data-action="mapf" data-f="all">All</button>
          <button type="button" class="chip" data-action="mapf" data-f="med">Medicine</button>
          <button type="button" class="chip" data-action="mapf" data-f="physio">Physiotherapy</button>
          <button type="button" class="chip" data-action="mapf" data-f="sport">Sport science</button>
          <button type="button" class="chip" data-action="mapf" data-f="rehab">Rehabilitation</button>
          <button type="button" class="chip" data-action="mapf" data-f="rep">iConnectSEM universities</button>
        </div>
        <div class="relative max-w-[560px] mx-auto">{MAP_SVG}<div id="map-tip" class="hidden absolute z-10 px-3 py-1.5 rounded-lg bg-ink text-white text-xs font-medium pointer-events-none whitespace-nowrap -translate-x-1/2 -translate-y-full -mt-3"></div></div>
      </div>
      <div class="lg:col-span-5 lg:sticky lg:top-28" data-reveal style="--d:120ms">
        <div class="font-display font-semibold text-6xl" id="map-count">{n_all}</div>
        <div class="text-mute" id="map-count-label">universities shown</div>
        <div id="map-card" class="mt-8 p-7 rounded-2xl bg-paper border border-ink/10">
          <div class="kicker">Select a university</div>
          <p class="mt-3 text-mute">Tap any point on the map to see its courses and whether it is part of the network.</p>
        </div>
        <div class="mt-6 flex flex-wrap gap-x-6 gap-y-2 text-xs text-mute">
          <span class="inline-flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full bg-accent"></span>iConnectSEM representative</span>
          <span class="inline-flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-ink/55"></span>Other university</span>
        </div>
        <p class="mt-4 text-xs text-dim leading-relaxed">Illustrative data. Course listings are being verified with each university.</p>
      </div>
    </div>
    <details class="mt-12 border-t border-ink/10"><summary class="py-5 cursor-pointer font-medium">View as a list</summary><ul id="uni-list" class="columns-1 md:columns-2 gap-10 pb-6">{UNI_LIST}</ul></details>
  </div>
</section>

<section class="py-20 sm:py-28">
  <div class="wrap">
    {sec_head("Specialist web", "Every lecture, a multidisciplinary team.", "Drag any point to pull the web, and click it to see who it connects with. Named faculty will appear here once confirmed.")}
    <div class="grid lg:grid-cols-12 gap-10 items-start">
      <div class="lg:col-span-8 relative rounded-2xl bg-white border border-ink/10 p-2 sm:p-4" data-reveal>{WEB_SVG}
        <button type="button" data-action="web-reset" class="absolute top-4 right-4 btn btn-sm border border-ink/15 bg-white hover:bg-ink/5">Reset</button></div>
      <div class="lg:col-span-4 lg:sticky lg:top-28" data-reveal style="--d:120ms">
        <div id="web-card" class="p-7 rounded-2xl bg-white border border-ink/10">
          <div class="kicker">Explore the web</div>
          <p class="mt-3 text-mute leading-relaxed">Drag any point to see how the team pulls together. Click a discipline or role to list its connections, then click a connection to follow it.</p>
        </div>
        <div class="mt-6 flex flex-wrap gap-x-6 gap-y-2 text-xs text-mute">
          <span class="inline-flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full bg-accent"></span>Discipline</span>
          <span class="inline-flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full border-[1.5px] border-ink bg-white"></span>Specialist role (TBC)</span>
          <span class="inline-flex items-center gap-2"><span class="w-5 border-t border-ink/30"></span>Team link</span>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white border-y border-ink/10">
  <div class="wrap">
    {sec_head("Leadership", "Programme leadership.")}
    <div class="grid md:grid-cols-3 gap-10">{leaders}</div>
  </div>
</section>

<section class="py-20 sm:py-28">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-6">
      <div class="kicker" data-reveal>Universities</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">Student representatives.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Each participating university is encouraged to appoint a medical and a physiotherapy student representative. Further universities will be invited as the programme grows.</p>
      <ul class="rule-list mt-10" data-reveal style="--d:160ms">{reps}</ul>
      <button type="button" data-action="join" data-tab="university" class="btn-dark mt-10" data-reveal>Represent your university</button>
    </div>
    <div class="lg:col-span-5 lg:col-start-8 lg:pt-24" data-reveal style="--d:200ms">
      <h3 class="font-display font-semibold text-2xl tracking-tight">What representatives do</h3>
      {rule_list(["Promote lectures and events at their university", "Encourage both medical and physiotherapy students to take part", "Work with existing sports medicine societies", "Gather student feedback and suggest topics", "Help organise the annual conference", "Build links between participating universities"], "mt-6")}
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 border-t border-ink/10">
  <div class="wrap">
    {sec_head("Faculty", "Specialist faculty.", "Faculty will be announced here once confirmed.")}
  </div>
</section>

<section class="py-20 sm:py-28 border-t border-ink/10">
  <div class="wrap">
    {sec_head("Collaboration", "Working with the wider community.", "We will seek to collaborate with these organisations as the programme develops.")}
    <ul class="rule-list grid md:grid-cols-3 md:gap-x-10" data-reveal>{"".join(f"<li>{p}</li>" for p in PARTNERS)}</ul>
  </div>
</section>

<section class="py-28 sm:py-36 bg-ink text-white">
  <div class="wrap grid lg:grid-cols-12 gap-10 items-end">
    <div class="lg:col-span-8"><h2 class="h2" data-reveal>Expression of interest.</h2>
      <p class="mt-5 text-lg text-white/60 max-w-lg" data-reveal style="--d:80ms">We welcome university representatives, students, specialist clinicians and partners, and suggestions on the curriculum and programme.</p></div>
    <div class="lg:col-span-4 lg:text-right" data-reveal style="--d:160ms"><button type="button" data-action="join" data-tab="university" class="btn bg-white text-ink px-6 py-3.5 hover:scale-[1.02]">Get in touch</button></div>
  </div>
</section>
'''
MAP_DATA = '<script id="map-data" type="application/json">' + json.dumps([{k: u.get(k) for k in ("name", "city", "med", "physio", "sport", "rehab", "rep", "x", "y")} for u in MAP["universities"]], ensure_ascii=False).replace("</", "<\\/") + "</script>"
WEB_DATA = '<script id="web-data" type="application/json">' + json.dumps({
    "nodes": [{"name": n, "x": round(nodes[n][0], 1), "y": round(nodes[n][1], 1), "lvl": nodes[n][2],
               "group": next((d for d, roles in WEB if n == d or n in roles), "")} for n in nodes],
    "edges": [[nid[a], nid[b], 1 if (a, b) in CROSS else 0] for a, b in edges]}) + "</script>"

PRIVACY_EMAIL = "privacy@iconnectsem.com"
CONTROLLER = "Samuel Kim"
PRIVACY_UPDATED = "18 December 2026"

def psec(title, body):
    return (f'<section class="py-9 border-t border-ink/10 grid md:grid-cols-12 gap-4 md:gap-10">'
            f'<h2 class="md:col-span-4 font-display font-semibold text-xl tracking-tight">{title}</h2>'
            f'<div class="md:col-span-8 max-w-2xl space-y-4 text-[15px] leading-relaxed text-ink/85">{body}</div></section>')

def plist(items):
    return '<ul class="space-y-2 list-disc pl-5 marker:text-dim">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

MAIL = f'<a class="text-accent hover:underline" href="mailto:{PRIVACY_EMAIL}">{PRIVACY_EMAIL}</a>'
ICO = '<a class="text-accent hover:underline" href="https://ico.org.uk/make-a-complaint/" target="_blank" rel="noopener">ico.org.uk/make-a-complaint</a>'

PRIVACY_SECTIONS = [
    ("Who we are",
     f"<p>iConnectSEM is an inter-university sport and exercise medicine education programme. "
     f"The data controller responsible for your personal information is {CONTROLLER}, on behalf of iConnectSEM.</p>"
     f"<p>For any question about this notice or your information, email {MAIL}.</p>"),
    ("What we collect",
     plist([
         "<strong>When you register interest</strong> as a student, healthcare professional or university representative: "
         "your name, email address, university or organisation, role, the date you registered and a record that you gave consent.",
         "<strong>Security records:</strong> to stop automated abuse of our forms we keep a one-way scrambled (hashed) version "
         "of your IP address for up to 24 hours. It is then deleted automatically.",
         "<strong>On your own device:</strong> the lectures you save, your viewing progress and your display preferences are "
         "stored in your browser's local storage. This stays on your device and we cannot see it. You can clear it at any time "
         "in your browser settings.",
     ]) + "<p>We do not use advertising or analytics cookies, and we do not track you across other websites.</p>"),
    ("How we use it",
     plist([
         "To email you about iConnectSEM lectures, the annual conference and the national network.",
         "If you register as a university representative, to contact you about representing your university.",
         "To keep our website secure and prevent spam.",
     ]) + "<p>We will never sell your information or pass it to anyone else for their marketing.</p>"),
    ("Our legal basis",
     "<p>We rely on your <strong>consent</strong>, which you give by ticking the box when you register (UK GDPR Article 6(1)(a)). "
     f"You can withdraw your consent at any time by emailing {MAIL}, and we will then delete your details. "
     "Withdrawing consent does not affect anything we did before you withdrew it.</p>"
     "<p>For the short-lived security records we rely on our <strong>legitimate interest</strong> in keeping the website safe from abuse.</p>"),
    ("Who we share it with",
     plist([
         "<strong>Cloudflare</strong> hosts this website and the database that stores registrations, and forwards emails sent to our privacy address.",
         "<strong>Google</strong> provides the email account we use to read and reply to your messages.",
         "<strong>YouTube (Google)</strong> streams our lecture videos. We use YouTube's privacy-enhanced mode, so YouTube does not "
         "store information on your device until you press play. Once you play a video, YouTube's own privacy policy applies.",
     ]) + "<p>These providers act on our instructions and may not use your information for their own purposes. "
          "We will update this notice before we start using any new service, such as a mailing-list provider.</p>"),
    ("International transfers",
     "<p>Our providers may process your information outside the UK, including in the United States. Where they do, the transfer "
     "is protected by safeguards recognised under UK data protection law, such as the UK–US data bridge or the UK International "
     "Data Transfer Addendum.</p>"),
    ("How long we keep it",
     "<p>We keep your registration until you withdraw your consent or ask us to delete it. We review the list at least once a year "
     "and remove details we no longer need. If the programme closes, we will delete all registrations.</p>"),
    ("Your rights",
     "<p>Under UK data protection law you have the right to:</p>" + plist([
         "ask for a copy of the information we hold about you;",
         "ask us to correct information that is wrong or incomplete;",
         "ask us to delete your information;",
         "ask us to restrict or stop using your information;",
         "receive your information in a portable format;",
         "withdraw your consent at any time.",
     ]) + f"<p>To use any of these rights, email {MAIL}. We will reply within one month, free of charge.</p>"),
    ("Keeping it safe",
     "<p>Your information is sent over encrypted connections and stored in a database that only the programme administrator "
     "can access, through a password-protected admin area.</p>"),
    ("Complaints",
     f"<p>If you are unhappy with how we have handled your information, please contact us first at {MAIL}. "
     "You also have the right to complain to the Information Commissioner's Office (ICO), the UK's data protection regulator: "
     f"{ICO}, or call 0303 123 1113.</p>"),
    ("Changes to this notice",
     "<p>We will update this page if the way we use your information changes. The date at the top shows when it was last revised.</p>"),
]

PRIVACY = (page_top("Privacy", "Privacy notice.",
                    f"How iConnectSEM collects, uses and protects your personal information. Last updated {PRIVACY_UPDATED}.")
           + '<section class="pb-24"><div class="wrap">'
           + "".join(psec(t, b) for t, b in PRIVACY_SECTIONS)
           + "</div></section>")


NOT_FOUND = '''
<section class="min-h-[80vh] flex items-center">
  <div class="wrap text-center">
    <div class="kicker">404</div>
    <h1 class="vt-title display mt-4 text-6xl">Page not found.</h1>
    <p class="lead mt-5">The page you're looking for doesn't exist.</p>
    <a href="/" class="btn-dark mt-10">Back to home</a>
  </div>
</section>
'''

PAGES = [
    ("index.html", "/", "", "iConnectSEM | Inter-University Sports Medicine Education",
     "Free online sports medicine lectures, an annual conference and a national network for medical and physiotherapy students.", HOME, ""),
    ("lectures/index.html", "/lectures/", "Lectures", "Lectures | iConnectSEM",
     "Six 60-minute online sports medicine lectures a year, with chapters, saved lectures and progress tracking.", LECTURES_PAGE, ""),
    ("vault/index.html", "/vault/", "Vault", "My Vault | iConnectSEM", "Your saved lectures and progress.", VAULT, ""),
    ("conference/index.html", "/conference/", "Conference", "1st Annual iConnectSEM Conference 2027",
     "A face-to-face conference for healthcare professionals and students interested in sport and exercise medicine. Details to be confirmed.", CONFERENCE, ""),
    ("network/index.html", "/network/", "Network", "Network | iConnectSEM",
     "Map of UK universities with medicine, physiotherapy, sport science and rehabilitation courses, and the iConnectSEM specialist network.", NETWORK, MAP_DATA + WEB_DATA),
    ("privacy/index.html", "/privacy/", "", "Privacy notice | iConnectSEM",
     "How iConnectSEM collects, uses and protects your personal information.", PRIVACY, ""),
    ("404.html", "/404", "", "Page not found | iConnectSEM", "Page not found.", NOT_FOUND, ""),
]

ADMIN = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Admin | iConnectSEM</title><meta name="robots" content="noindex, nofollow" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" /><link rel="stylesheet" href="/styles.css?v=__ASSET_V__" />
</head>
<body class="bg-paper">
<header class="border-b border-ink/10 bg-white"><div class="wrap h-16 flex items-center justify-between gap-4">
  <div class="flex items-center gap-4"><a href="/" aria-label="iConnectSEM home">{BRAND}</a><span class="badge bg-ink text-white">Admin</span></div>
  <button id="sign-out" type="button" class="hidden btn btn-sm border border-ink/15 hover:bg-ink/5">Sign out</button>
</div></header>
<main class="wrap py-10">
  <section id="login" class="hidden max-w-sm mx-auto mt-16">
    <h1 class="font-display font-semibold text-3xl tracking-tight">Admin sign in</h1>
    <p class="mt-2 text-sm text-mute">Enter the admin password set in Cloudflare.</p>
    <form id="login-form" class="mt-8 space-y-4">
      <label class="field"><span>Password</span><input id="pw" type="password" autocomplete="current-password" required /></label>
      <button class="btn-dark w-full" type="submit">Sign in</button>
      <p id="login-msg" class="text-sm text-red-700 min-h-[1.25rem]"></p>
    </form>
  </section>
  <section id="dash" class="hidden">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <h1 class="font-display font-semibold text-4xl tracking-tight">Dashboard</h1>
      <div class="seg"><button type="button" data-tab="regs" class="is-on">Registrations</button><button type="button" data-tab="lectures">Lectures</button></div>
    </div>
    <div id="tab-regs" class="mt-10">
      <div class="grid grid-cols-3 max-w-xl border-y border-ink/10">
        <div class="py-5 pr-5"><div class="kicker">Total</div><div id="n-all" class="mt-1 font-display text-3xl font-semibold">0</div></div>
        <div class="py-5 px-5 border-l border-ink/10"><div class="kicker">Students</div><div id="n-student" class="mt-1 font-display text-3xl font-semibold">0</div></div>
        <div class="py-5 px-5 border-l border-ink/10"><div class="kicker">Universities</div><div id="n-university" class="mt-1 font-display text-3xl font-semibold">0</div></div>
      </div>
      <div class="mt-8 flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap gap-2"><button class="chip is-on" data-f="all">All</button><button class="chip" data-f="student">Students</button><button class="chip" data-f="university">Universities</button>
          <input id="q" type="search" placeholder="Search name, email or university" class="ml-1 w-64 px-4 py-1.5 rounded-full bg-white border border-ink/15 text-sm focus:outline-none focus:border-accent" /></div>
        <div class="flex gap-2"><button id="copy-emails" type="button" class="btn btn-sm border border-ink/15 bg-white hover:bg-ink/5">Copy emails</button><a href="/api/admin/registrations?format=csv" class="btn btn-sm bg-ink text-white">Download CSV</a></div>
      </div>
      <div class="mt-6 overflow-x-auto rounded-2xl bg-white border border-ink/10">
        <table class="w-full text-sm text-left"><thead class="text-xs text-mute border-b border-ink/10"><tr>
          <th class="px-4 py-3 font-medium">Date</th><th class="px-4 py-3 font-medium">Name</th><th class="px-4 py-3 font-medium">Email</th><th class="px-4 py-3 font-medium">University or organisation</th><th class="px-4 py-3 font-medium">Role</th><th class="px-4 py-3"></th></tr></thead>
          <tbody id="rows"></tbody></table>
        <p id="no-rows" class="hidden p-10 text-center text-mute">No registrations yet.</p>
      </div>
    </div>
    <div id="tab-lectures" class="hidden mt-10">
      <div class="p-5 rounded-2xl bg-accentSoft text-sm leading-relaxed max-w-3xl">Upload each recording to YouTube as <strong>Unlisted</strong> (not Private: private videos cannot play on other websites) with embedding allowed. Paste its link below, paste the chapter timestamps from the YouTube description, set the status to Published and save. Changes appear on the site within a minute. The newest published lecture is featured on the home page.</div>
      <div id="lecture-list" class="mt-8 space-y-6"></div>
    </div>
  </section>
</main>
<div id="toast-container" class="fixed bottom-6 left-1/2 -translate-x-1/2 z-[80] flex flex-col items-center gap-2 pointer-events-none" aria-live="polite"></div>
<script src="/admin/admin.js?v=__ASSET_V__" defer></script>
</body>
</html>
'''

if __name__ == "__main__":
    for f, path, active, title, desc, body, extra in PAGES:
        out = os.path.join(DIST, f)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            fh.write(head(title, desc, path) + header(active) + body + FOOTER + scripts(extra))
    with open(os.path.join(HERE, "app.js")) as src, open(os.path.join(DIST, "app.js"), "w") as dst:
        dst.write(src.read())
    os.makedirs(os.path.join(DIST, "admin"), exist_ok=True)
    with open(os.path.join(DIST, "admin", "index.html"), "w") as fh:
        fh.write(ADMIN)
    with open(os.path.join(HERE, "admin.js")) as src, open(os.path.join(DIST, "admin", "admin.js"), "w") as dst:
        dst.write(src.read())
    base = [{k: L.get(k) for k in ("id", "code", "title", "status", "date", "date_label", "speakers", "yt")} | {"chapters": L["chapters_raw"]} for L in LECTURES]
    with open(os.path.join(DIST, "lectures.json"), "w") as fh:
        json.dump({"lectures": base}, fh, ensure_ascii=False)
    print("built", len(PAGES), "pages · latest lecture:", LATEST["id"])
