#!/usr/bin/env python3
"""Builds the iConnectSEM static site into ../site"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "..", "site")
SITE = "https://iconnectsem.com"

# ---------------------------------------------------------------------------
# DATA (single source; also handed to app.js as JSON)
# ---------------------------------------------------------------------------
MODULES = [
    {"id": 1, "code": "Session 01", "title": "Shoulder Overuse Injuries — Part I", "focus": "Rotator cuff pathology, impingement and tendinopathy.",
     "case": "A 24-year-old university swimmer presents with anterolateral shoulder pain during the catch phase. Dynamic ultrasound shows subacromial bursal bunching on abduction with partial-thickness supraspinatus tendinopathy.",
     "quiz": {"q": "What is a key advantage of ultrasound over static MRI when assessing suspected subacromial impingement?",
              "options": ["Real-time dynamic assessment during active elevation, with side-to-side comparison", "Better assessment of deep bone marrow oedema", "It removes the need for clinical examination"],
              "correct": 0, "why": "Ultrasound shows tendon gliding and impingement in real time and allows immediate comparison with the asymptomatic side."}},
    {"id": 2, "code": "Session 02", "title": "Shoulder Overuse Injuries — Part II", "focus": "Instability, labral pathology and the overhead athlete.",
     "case": "A 20-year-old fast bowler reports deep posterior shoulder pain in late cocking. MRI shows posterosuperior labral fraying and greater tuberosity cystic change, consistent with internal impingement.",
     "quiz": {"q": "In which position does posterosuperior internal impingement typically occur?",
              "options": ["Adduction and internal rotation", "Abduction and maximal external rotation (late cocking)", "Neutral extension"],
              "correct": 1, "why": "In abduction and maximal external rotation, the articular surface of the cuff contacts the posterosuperior glenoid labrum."}},
    {"id": 3, "code": "Session 03", "title": "Elbow Overuse Injuries", "focus": "Tendinopathy, ligament injuries and nerve entrapment.",
     "case": "A 28-year-old club tennis player has lateral elbow pain aggravated by backhand strokes. Ultrasound shows hypoechoic thickening and neovascularity of the common extensor origin.",
     "quiz": {"q": "Which tendon origin is most commonly involved in lateral elbow tendinopathy?",
              "options": ["Extensor carpi radialis brevis (ECRB)", "Flexor carpi ulnaris", "Pronator teres"],
              "correct": 0, "why": "The deep origin of extensor carpi radialis brevis is the structure primarily affected."}},
    {"id": 4, "code": "Session 04", "title": "Wrist and Hand Overuse Injuries", "focus": "TFCC, carpal instability and tendon pathology.",
     "case": "A 25-year-old hockey player reports ulnar-sided wrist clicking. Dynamic ultrasound during supination and ulnar deviation shows extensor carpi ulnaris (ECU) subluxation.",
     "quiz": {"q": "Why is clinical correlation essential when interpreting wrist MRI in athletes?",
              "options": ["MRI cannot show ligaments", "TFCC perforations and small ganglia are common incidental findings", "Ultrasound is never indicated at the wrist"],
              "correct": 1, "why": "Incidental TFCC changes and small ganglia are common in asymptomatic athletes, so imaging must be matched to localising clinical signs."}},
    {"id": 5, "code": "Session 05", "title": "Knee Overuse Injuries", "focus": "Patellofemoral pathology, tendinopathy and bone stress.",
     "case": "A 21-year-old distance runner develops progressive medial proximal tibial pain with focal bony tenderness. MRI shows a high-grade posteromedial tibial bone stress injury.",
     "quiz": {"q": "Which imaging modality is the reference standard for early bone stress injury?",
              "options": ["Plain radiograph", "MRI with fluid-sensitive sequences", "Diagnostic ultrasound"],
              "correct": 1, "why": "MRI shows periosteal and marrow oedema weeks before radiographs show cortical change."}},
    {"id": 6, "code": "Session 06", "title": "Thigh and Groin Overuse Injuries", "focus": "Muscle injuries, adductor pathology and athletic groin pain.",
     "case": "A 23-year-old footballer has medial groin pain on kicking. There is adductor tenderness and pain on resisted adduction; MRI confirms an adductor injury.",
     "quiz": {"q": "Under the Doha agreement, how is adductor-related groin pain defined clinically?",
              "options": ["Adductor tenderness and pain on resisted adduction testing", "Pain only on passive hip flexion and internal rotation", "Isolated tenderness over the pubic symphysis"],
              "correct": 0, "why": "Adductor-related groin pain requires both adductor tenderness and pain on resisted adduction."}},
]
for m in MODULES:
    m["img"] = f"/img/session-{m['id']}.webp"

FORMAT = [("00", "05", "Introduction and learning objectives"), ("05", "15", "Anatomy and biomechanics"),
          ("15", "25", "Clinical presentation and examination"), ("25", "35", "Imaging findings and interpretation"),
          ("35", "45", "Management, rehabilitation and return to play"), ("45", "55", "Interactive clinical and imaging cases"),
          ("55", "60", "Questions and key learning points")]

# ---------------------------------------------------------------------------
# SHARED PARTS
# ---------------------------------------------------------------------------
MARK = '''<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 5 L4.5 24.5 A15 15 0 0 0 27.5 24.5 Z" fill="currentColor" fill-opacity=".1" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9.5 19.5 A9 9 0 0 0 22.5 19.5" stroke="#6EA8FF" stroke-width="2" stroke-linecap="round"/><circle cx="16" cy="5" r="2.4" fill="#6EA8FF"/></svg>'''
BRAND = f'''<span class="brand"><span class="brand-row">{MARK}<span class="brand-word">iConnect<b>SEM</b></span></span><span class="brand-tag" aria-hidden="true"><span>Connect</span><span>·</span><span>Learn</span><span>·</span><span>Inspire</span></span></span>'''
ARROW = '<svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M5 12h14m-6-6 6 6-6 6"/></svg>'
PLAY = '<svg class="w-5 h-5 ml-0.5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
BOOKMARK = '<svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linejoin="round" d="M6 4h12v17l-6-4-6 4V4z"/></svg>'
NAV = [("Lectures", "/lectures/"), ("Conference", "/conference/"), ("Network", "/network/")]


def head(title, desc, path):
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{SITE}{path}" />
  <meta name="theme-color" content="#0A0A0B" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="iConnectSEM" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{SITE}{path}" />
  <meta property="og:image" content="{SITE}/img/hero.webp" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/fonts/inter-tight.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="/styles.css" />
  <script>document.documentElement.classList.replace("no-js","js")</script>
</head>
<body>
'''


def header(active):
    links = "".join(f'<a href="{h}" class="nav-link{" is-active" if n == active else ""}"{" aria-current=page" if n == active else ""}>{n}</a>' for n, h in NAV)
    mlinks = "".join(f'<a href="{h}" class="block py-4 border-b border-white/10 font-display text-2xl {"text-paper" if n == active else "text-mute"}">{n}</a>' for n, h in NAV)
    return f'''
<header class="site-header" id="site-header">
  <div class="wrap h-[72px] md:h-20 flex items-center justify-between gap-6">
    <a href="/" aria-label="iConnectSEM home" class="shrink-0">{BRAND}</a>
    <nav class="hidden md:flex items-center gap-10" aria-label="Main">{links}</nav>
    <div class="flex items-center gap-2.5">
      <button type="button" data-action="vault" class="btn btn-sm border border-white/15 text-paper hover:bg-white/10" aria-label="Open My Vault">
        {BOOKMARK}<span class="hidden sm:inline">My Vault</span><span data-vault-count class="min-w-[18px] h-[18px] px-1 rounded-full bg-white/15 text-[10px] font-bold flex items-center justify-center">0</span>
      </button>
      <button type="button" data-action="join" data-tab="student" class="btn btn-sm bg-paper text-night hover:bg-white">Join free</button>
      <button type="button" data-action="menu" class="md:hidden icon-btn w-9 h-9" aria-label="Menu" aria-expanded="false" aria-controls="mobile-nav">
        <svg class="w-4 h-4 pointer-events-none" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" d="M4 8h16M4 16h16"/></svg>
      </button>
    </div>
  </div>
  <nav id="mobile-nav" class="hidden md:hidden wrap pb-6 bg-night" aria-label="Mobile">{mlinks}</nav>
</header>
<main>
'''


FOOTER = f'''
</main>
<footer class="border-t border-white/10">
  <div class="wrap py-16">
    <div class="grid gap-12 md:grid-cols-12">
      <div class="md:col-span-5 space-y-5">
        <a href="/" aria-label="iConnectSEM home">{BRAND}</a>
        <p class="text-sm text-mute leading-relaxed max-w-xs">Inter-university sport and exercise medicine education for medical and physiotherapy students.</p>
      </div>
      <div class="md:col-span-3">
        <div class="kicker">Programme</div>
        <ul class="mt-5 space-y-3 text-sm text-paper/80">
          <li><a class="hover:text-paper" href="/lectures/">Lectures</a></li>
          <li><a class="hover:text-paper" href="/conference/">Conference</a></li>
          <li><a class="hover:text-paper" href="/network/">Network</a></li>
        </ul>
      </div>
      <div class="md:col-span-4">
        <div class="kicker">Get involved</div>
        <ul class="mt-5 space-y-3 text-sm text-paper/80">
          <li><button type="button" data-action="join" data-tab="student" class="hover:text-paper">Join as a student</button></li>
          <li><button type="button" data-action="join" data-tab="university" class="hover:text-paper">Represent your university</button></li>
          <li><button type="button" data-action="vault" class="hover:text-paper">My Vault</button></li>
        </ul>
      </div>
    </div>
    <div class="mt-16 pt-6 border-t border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-dim">
      <p class="max-w-2xl leading-relaxed">iConnectSEM is a proposed programme. Faculty and partners are subject to confirmation. Clinical images used in teaching are anonymised; images on this site are illustrative.</p>
      <p class="shrink-0">© 2026 iConnectSEM</p>
    </div>
  </div>
</footer>
'''

MODALS = '''
<div id="studio-modal" class="layer" role="dialog" aria-modal="true" aria-labelledby="studio-title" data-backdrop>
  <div class="layer-panel max-w-4xl max-h-[92vh] overflow-hidden flex flex-col">
    <div class="relative aspect-video sm:aspect-[21/9] bg-night overflow-hidden shrink-0">
      <img id="studio-img" src="" alt="" class="absolute inset-0 w-full h-full object-cover opacity-40" />
      <div class="absolute inset-0 bg-gradient-to-t from-surface via-surface/40 to-transparent"></div>
      <button type="button" data-action="close-studio" class="icon-btn absolute top-4 right-4 bg-night/50 backdrop-blur" aria-label="Close">✕</button>
      <div class="absolute inset-x-0 bottom-0 p-6 sm:p-8">
        <div id="studio-code" class="kicker"></div>
        <h2 id="studio-title" class="mt-2 font-display font-semibold text-2xl sm:text-4xl tracking-tight"></h2>
        <div class="mt-5 flex items-center gap-4">
          <button id="studio-play-btn" type="button" data-action="toggle-play" class="btn btn-sm bg-paper text-night hover:bg-white">▶ Play preview</button>
          <span id="studio-chapter" class="text-sm text-mute truncate"></span>
        </div>
        <div class="mt-4 flex items-center gap-4">
          <input id="studio-scrubber" type="range" min="0" max="60" value="0" class="flex-1 accent-[#6EA8FF] cursor-pointer" aria-label="Lecture position" />
          <span id="studio-time" class="text-xs font-mono text-mute shrink-0">00:00 / 60:00</span>
        </div>
      </div>
    </div>
    <div class="overflow-y-auto p-6 sm:p-8 space-y-6">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="seg" role="tablist">
          <button type="button" data-action="stab" data-stab="overview">Outline</button>
          <button type="button" data-action="stab" data-stab="case">Case</button>
        </div>
        <button id="studio-complete-btn" type="button" data-action="complete" class="complete-btn">Mark complete</button>
      </div>
      <div id="studio-tab-content"></div>
      <p class="text-xs text-dim">Preview player. Recordings are published after each live session.</p>
    </div>
  </div>
</div>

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
      <form id="reg-student" data-reg-form class="space-y-4">
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>Full name</span><input required type="text" autocomplete="name" /></label>
          <label class="field"><span>Email</span><input required type="email" autocomplete="email" placeholder="name@university.ac.uk" /></label>
        </div>
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>University or organisation</span><input required type="text" /></label>
          <label class="field"><span>I am a</span>
            <select><option>Medical student</option><option>Physiotherapy student</option><option>Doctor in training</option><option>Physiotherapist or allied health professional</option><option>Specialist clinician</option></select>
          </label>
        </div>
        <button type="submit" class="btn-light w-full">Register interest</button>
      </form>
      <div id="reg-university" class="hidden space-y-5">
        <p class="text-sm text-mute leading-relaxed">Each participating university appoints medical and physiotherapy student representatives, who promote events locally, work with sports medicine societies and help shape the programme.</p>
        <div class="p-5 rounded-xl bg-raised border border-white/10">
          <div class="flex items-center justify-between gap-2 mb-3">
            <span class="kicker">Message for your society</span>
            <button type="button" data-action="copy-pitch" class="btn btn-sm border border-white/15 hover:bg-white/10 py-1.5">Copy</button>
          </div>
          <p id="pitch-text" class="text-sm text-paper/80 leading-relaxed">I would like our society to join iConnectSEM, an inter-university sports medicine education programme for medical and physiotherapy students. It offers a free online specialist lecture every two months, led by Professor Waqar A. Bhatti, and an annual conference. I would act as our university representative and promote the programme locally. Would the committee support our participation?</p>
        </div>
        <form data-reg-form class="space-y-4">
          <div class="grid sm:grid-cols-2 gap-4">
            <label class="field"><span>Your name</span><input required type="text" autocomplete="name" /></label>
            <label class="field"><span>University or society</span><input required type="text" /></label>
          </div>
          <label class="field"><span>Email</span><input required type="email" autocomplete="email" /></label>
          <button type="submit" class="btn-light w-full">Express interest</button>
        </form>
      </div>
    </div>
  </div>
</div>

<div id="vault-drawer" class="layer drawer" role="dialog" aria-modal="true" aria-labelledby="vault-title" data-backdrop>
  <div class="layer-panel flex flex-col">
    <div class="px-7 py-6 border-b border-white/10 flex items-center justify-between">
      <div>
        <h2 id="vault-title" class="font-display font-semibold text-2xl tracking-tight">My Vault</h2>
        <p class="text-sm text-mute">Saved lectures and progress</p>
      </div>
      <button type="button" data-action="close-vault" class="icon-btn" aria-label="Close">✕</button>
    </div>
    <div class="p-7 overflow-y-auto flex-1 space-y-8">
      <div class="space-y-4">
        <div>
          <div class="flex items-center justify-between text-sm mb-2"><span class="text-mute">Lectures completed</span><span id="vault-completed-text" class="font-semibold">0 of 6</span></div>
          <div class="h-1 rounded-full bg-white/10 overflow-hidden"><div id="vault-completed-bar" class="h-full bg-accent rounded-full transition-all duration-700 ease-silk" style="width:0%"></div></div>
        </div>
        <div class="flex items-center justify-between text-sm"><span class="text-mute">Cases answered correctly</span><span id="vault-cases" class="font-semibold">0 of 6</span></div>
      </div>
      <div>
        <div class="kicker mb-4">Saved lectures</div>
        <div id="vault-list" class="space-y-3"></div>
      </div>
      <p class="text-xs text-dim leading-relaxed">Your Vault is stored in this browser. Accounts that sync across devices are coming.</p>
    </div>
  </div>
</div>

<div id="toast-container" class="fixed bottom-6 left-1/2 -translate-x-1/2 z-[70] flex flex-col items-center gap-2 pointer-events-none" aria-live="polite"></div>
'''


def scripts():
    data = json.dumps(MODULES, ensure_ascii=False).replace("</", "<\\/")
    return f'''<script id="modules-data" type="application/json">{data}</script>
<script src="/app.js" defer></script>
</body>
</html>
'''


def img(src, cls="", eager=False, alt=""):
    return f'<img src="{src}" alt="{alt}" class="{cls}" decoding="async" {"" if eager else "loading=lazy"} />'


def page_hero(kicker, title, lead, image, extra=""):
    return f'''
<section class="hero min-h-[78vh] flex items-end">
  <div class="hero-media"><img src="{image}" alt="" fetchpriority="high" decoding="async" /></div>
  <div class="hero-shade"></div>
  <div class="wrap relative w-full pt-40 pb-16 sm:pb-24">
    <div class="kicker" data-reveal>{kicker}</div>
    <h1 class="display mt-5 text-[2.8rem] sm:text-7xl lg:text-[5.4rem] max-w-4xl" data-reveal style="--d:80ms">{title}</h1>
    <p class="lead mt-6 max-w-xl" data-reveal style="--d:160ms">{lead}</p>
    {extra}
  </div>
</section>
'''


def sec_head(kicker, title, lead="", right=""):
    lead_html = f'<p class="lead mt-5 max-w-xl" data-reveal style="--d:120ms">{lead}</p>' if lead else ""
    return f'''<div class="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
      <div><div class="kicker" data-reveal>{kicker}</div><h2 class="h2 mt-4 max-w-3xl" data-reveal style="--d:60ms">{title}</h2>{lead_html}</div>{right}</div>'''


def rule_list(items, cls=""):
    return f'<ul class="rule-list {cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def poster(m, delay=0):
    return f'''<article class="poster" data-reveal style="--d:{delay}ms">
      <div class="poster-media">{img(m["img"], eager=True)}</div><div class="poster-shade"></div>
      <button type="button" class="poster-open" data-action="play" data-id="{m["id"]}" aria-label="Open {m["title"]}">
        <span class="poster-play">{PLAY}</span>
        <span class="kicker text-paper/70">{m["code"]} · 60 min</span>
        <span class="mt-2 block font-display font-semibold text-xl sm:text-2xl leading-tight tracking-tight">{m["title"]}</span>
        <span class="mt-2 block text-sm text-mute">{m["focus"]}</span>
      </button>
      <button type="button" class="save-btn" data-action="save" data-id="{m["id"]}" data-save-btn="{m["id"]}" aria-label="Save {m["title"]}">{BOOKMARK}</button>
    </article>'''


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
def branch(n, title, text, href, image, delay):
    return f'''<a href="{href}" class="tile aspect-[4/5] p-7 sm:p-8 flex flex-col justify-end" data-reveal style="--d:{delay}ms">
      <div class="tile-media">{img(image)}</div><div class="tile-shade"></div>
      <span class="font-mono text-xs text-mute">{n}</span>
      <h3 class="mt-3 font-display font-semibold text-4xl tracking-tight">{title}</h3>
      <p class="mt-3 text-[15px] text-paper/75 leading-relaxed max-w-sm">{text}</p>
      <span class="tile-arrow mt-6">Explore {ARROW}</span>
    </a>'''


fmt_rows = "".join(f'''<li class="grid grid-cols-[5.5rem_1fr] gap-6 items-baseline"><span class="font-mono text-sm text-accent">{a}–{b}′</span><span>{t}</span></li>''' for a, b, t in FORMAT)

HOME = page_hero(
    "Inter-university sports medicine education",
    "Specialist sports medicine teaching, shared across universities.",
    "Free online lectures, an annual conference and a national network connecting students with clinicians from elite sport, academic medicine and the NHS.",
    "/img/hero.webp",
    f'''<div class="mt-10 flex flex-wrap gap-3" data-reveal style="--d:240ms">
      <button type="button" data-action="play" data-id="1" class="btn-light">{PLAY} Watch Session 01</button>
      <button type="button" data-action="join" data-tab="student" class="btn-ghost">Join free</button>
    </div>
    <dl class="mt-16 grid grid-cols-3 max-w-xl border-t border-white/15 pt-6" data-reveal style="--d:320ms">
      <div><dt class="text-xs text-mute">Lectures a year</dt><dd class="mt-1 font-display text-2xl font-semibold">6</dd></div>
      <div><dt class="text-xs text-mute">Minutes each</dt><dd class="mt-1 font-display text-2xl font-semibold">60</dd></div>
      <div><dt class="text-xs text-mute">Annual conference</dt><dd class="mt-1 font-display text-2xl font-semibold">1</dd></div>
    </dl>''') + f'''
<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("The programme", "Three branches. One network.")}
    <div class="grid md:grid-cols-3 gap-5">
      {branch("01", "Lectures", "Six 60-minute online sessions a year, built around real clinical and imaging cases.", "/lectures/", "/img/branch-lectures.webp", 0)}
      {branch("02", "Conference", "An annual in-person meeting with keynotes, live ultrasound and practical workshops.", "/conference/", "/img/branch-conference.webp", 120)}
      {branch("03", "Network", "Student representatives across UK universities, working with a multidisciplinary faculty.", "/network/", "/img/branch-network.webp", 240)}
    </div>
  </div>
</section>

<section class="pb-24 sm:pb-32">
  <div class="wrap">
    {sec_head("Year one curriculum", "Overuse injuries, joint by joint.", right='<div class="hidden md:flex gap-2" data-reveal><button type="button" class="icon-btn" data-action="rail" data-dir="-1" aria-label="Previous">←</button><button type="button" class="icon-btn" data-action="rail" data-dir="1" aria-label="Next">→</button></div>')}
  </div>
  <div class="wrap !pr-0 md:!pr-12"><div id="rail" class="rail">{"".join(poster(m, i * 80) for i, m in enumerate(MODULES))}</div></div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-5">
      <div class="kicker" data-reveal>Every session</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">Sixty minutes. One clear structure.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Taught jointly by sports physicians, radiologists, orthopaedic surgeons or specialist physiotherapists, with two to three interactive MRI or ultrasound cases in every lecture.</p>
    </div>
    <ol class="lg:col-span-7 rule-list" data-reveal style="--d:120ms">{fmt_rows}</ol>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap grid md:grid-cols-2 gap-14">
    <div data-reveal>
      <div class="kicker">For students</div>
      <h3 class="mt-4 font-display font-semibold text-3xl tracking-tight">Learn from the people doing the work.</h3>
      {rule_list(["Direct access to experienced specialist clinicians", "Stronger MRI and ultrasound interpretation", "Clinical reasoning, rehabilitation and return-to-play decisions", "Mentorship and research opportunities", "Certificates of participation"], "mt-8")}
    </div>
    <div data-reveal style="--d:120ms">
      <div class="kicker">For faculty</div>
      <h3 class="mt-4 font-display font-semibold text-3xl tracking-tight">Teach nationally, from anywhere.</h3>
      {rule_list(["A professional profile and recognition of teaching", "A national educational presence", "Attendance data and student feedback", "Supporting evidence for appraisal", "Collaboration across specialties"], "mt-8")}
    </div>
  </div>
</section>

<section class="relative overflow-hidden border-t border-white/10">
  <div class="absolute inset-0 opacity-50">{img("/img/branch-network.webp", "w-full h-full object-cover")}</div>
  <div class="absolute inset-0 bg-gradient-to-r from-night via-night/80 to-night/40"></div>
  <div class="wrap relative py-28 sm:py-36">
    <h2 class="h2 max-w-2xl" data-reveal>Bring iConnectSEM to your university.</h2>
    <p class="lead mt-5 max-w-lg" data-reveal style="--d:80ms">We welcome student representatives, specialist clinicians and partners.</p>
    <div class="mt-9 flex flex-wrap gap-3" data-reveal style="--d:160ms">
      <button type="button" data-action="join" data-tab="university" class="btn-light">Represent your university</button>
      <a href="/network/" class="btn-ghost">About the network</a>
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
topics = "".join(f'<li class="flex gap-5"><span class="font-mono text-xs text-dim pt-1 w-6">{i:02d}</span><span>{t}</span></li>' for i, t in enumerate(TOPICS, 1))

LECTURES = page_hero("Lectures", "Online specialist lectures, every two months.",
    "Six 60-minute sessions a year, each taught jointly by clinicians from across the multidisciplinary team and built around real cases.",
    "/img/branch-lectures.webp") + f'''
<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("Year one curriculum", "Overuse injuries, joint by joint.", right='''<div class="flex flex-col sm:flex-row gap-3 sm:items-center" data-reveal>
        <div class="seg"><button type="button" data-action="ltab" data-ltab="all">All sessions</button><button type="button" data-action="ltab" data-ltab="saved">Saved (<span data-vault-count>0</span>)</button></div>
        <label class="relative"><span class="sr-only">Search lectures</span>
          <input id="library-search" type="search" placeholder="Search topics" class="w-full sm:w-56 px-4 py-2.5 rounded-full bg-raised border border-white/10 text-sm placeholder:text-dim focus:outline-none focus:border-accent/60" /></label>
      </div>''')}
    <div id="library-grid" class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5"></div>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-5">
      <div class="kicker" data-reveal>Lecture format</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">The same clear structure, every session.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Every lecture includes evidence-based content, interactive MRI or ultrasound cases with answers, examination findings, discussion questions and recommended reading.</p>
    </div>
    <ol class="lg:col-span-7 rule-list" data-reveal style="--d:120ms">{fmt_rows}</ol>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap">
    {sec_head("In development", "Future topics.", "Further sessions will build on the core curriculum.")}
    <ul class="rule-list grid md:grid-cols-2 md:gap-x-14" data-reveal>{topics}</ul>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# CONFERENCE
# ---------------------------------------------------------------------------
def prog_col(n, title, items, d):
    return f'<div data-reveal style="--d:{d}ms"><span class="font-mono text-xs text-mute">{n}</span><h3 class="mt-3 font-display font-semibold text-3xl tracking-tight">{title}</h3>{rule_list(items, "mt-6")}</div>'


CONFERENCE = page_hero("Conference", "1st Annual iConnectSEM Conference",
    "A face-to-face meeting for healthcare professionals and students with an interest in sport and exercise medicine.",
    "/img/branch-conference.webp",
    '<div class="mt-10" data-reveal style="--d:240ms"><button type="button" data-action="join" data-tab="student" class="btn-light">Register interest</button></div>') + f'''
<section class="border-b border-white/10">
  <div class="wrap grid sm:grid-cols-3">
    <div class="py-8 sm:pr-8 border-b sm:border-b-0 sm:border-r border-white/10" data-reveal><div class="kicker">Date</div><div class="mt-2 font-display text-xl">To be announced</div></div>
    <div class="py-8 sm:px-8 border-b sm:border-b-0 sm:border-r border-white/10" data-reveal style="--d:80ms"><div class="kicker">Venue</div><div class="mt-2 font-display text-xl">A participating UK university</div></div>
    <div class="py-8 sm:pl-8" data-reveal style="--d:160ms"><div class="kicker">Open to</div><div class="mt-2 font-display text-xl">All healthcare professionals and students interested in sport and exercise medicine</div></div>
  </div>
</section>

<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("Programme", "Learn, practise and connect.")}
    <div class="grid md:grid-cols-3 gap-12">
      {prog_col("01", "Learn", ["Specialist keynote lectures", "Sports injury management discussions", "Interactive multidisciplinary case discussions"], 0)}
      {prog_col("02", "Practise", ["Live musculoskeletal ultrasound demonstrations", "Clinical examination workshops", "MRI interpretation workshops", "Physiotherapy and rehabilitation workshops"], 100)}
      {prog_col("03", "Connect", ["Networking with specialist faculty", "Meet peers from other universities and professions", "Career development sessions", "Mentorship opportunities"], 200)}
    </div>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap grid md:grid-cols-2 gap-14">
    <div data-reveal><h3 class="font-display font-semibold text-3xl tracking-tight">Programme review</h3><p class="lead mt-4">The conference programme is reviewed by Dr Sam Kim, working with the programme leadership and university student representatives.</p></div>
    <div data-reveal style="--d:120ms"><h3 class="font-display font-semibold text-3xl tracking-tight">Accessible by design</h3><p class="lead mt-4">Educational sponsorship will help keep places free or affordable for students. Sponsors have no influence on educational content, clinical recommendations or faculty independence.</p></div>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10 text-center">
  <div class="wrap">
    <h2 class="h2" data-reveal>Be the first to hear.</h2>
    <p class="lead mt-5 max-w-md mx-auto" data-reveal style="--d:80ms">Register your interest and we'll share dates and venue as soon as they are confirmed.</p>
    <div class="mt-9" data-reveal style="--d:160ms"><button type="button" data-action="join" data-tab="student" class="btn-light">Register interest</button></div>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# NETWORK
# ---------------------------------------------------------------------------
LEADERS = [("WB", "Professor Waqar A. Bhatti", "FRCS (Ed), FRCR", "Founder and Programme Director", "Programme lead and educational reviewer. Consultant musculoskeletal and sports radiologist."),
           ("SK", "Dr Sam Kim", "", "Conference Programme Reviewer", "Reviews the annual conference programme with the leadership and student representatives."),
           ("SA", "Miss Sana Ahmad", "", "Inter-University Student President", "Leads the network of university student representatives.")]
leaders = "".join(f'''<div class="pt-8 border-t border-white/15" data-reveal style="--d:{i * 100}ms">
  <div class="w-14 h-14 rounded-full border border-white/20 flex items-center justify-center font-display font-semibold text-lg">{a}</div>
  <div class="kicker mt-6">{r}</div>
  <h3 class="mt-2 font-display font-semibold text-2xl tracking-tight">{n}</h3>{f'<div class="text-xs text-dim mt-1">{c}</div>' if c else ''}
  <p class="mt-3 text-[15px] text-mute leading-relaxed">{d}</p></div>''' for i, (a, n, c, r, d) in enumerate(LEADERS))

REPS = [("Bangor University", "Alyssa"), ("University of Liverpool", "Sana"), ("Newcastle University", "Ayman"),
        ("University of Manchester", "Adam"), ("Barts and The London", "Numan"), ("University College London", "Hasan Mubashar")]
reps = "".join(f'<li class="flex justify-between gap-6"><span>{u}</span><span class="text-mute">{n}</span></li>' for u, n in REPS)

PARTNERS = ["UK medical schools", "University physiotherapy departments", "University sports medicine societies", "NHS specialist departments",
            "Professional sporting organisations", "Faculty of Sport and Exercise Medicine (FSEM)", "British Association of Sport and Exercise Medicine (BASEM)",
            "Radiology, orthopaedic and physiotherapy professional bodies", "Regional sports medicine networks"]

NETWORK = page_hero("Network", "A national network for sports medicine education.",
    "Students, universities and specialist clinicians working together, with representatives at every participating university.",
    "/img/branch-network.webp") + f'''
<section class="py-24 sm:py-32">
  <div class="wrap">
    {sec_head("Leadership", "Programme leadership.")}
    <div class="grid md:grid-cols-3 gap-10">{leaders}</div>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap grid lg:grid-cols-12 gap-14">
    <div class="lg:col-span-6">
      <div class="kicker" data-reveal>Universities</div>
      <h2 class="h2 mt-4" data-reveal style="--d:60ms">Student representatives.</h2>
      <p class="lead mt-5" data-reveal style="--d:120ms">Each participating university is encouraged to appoint a medical and a physiotherapy student representative. Further universities will be invited as the programme grows.</p>
      <ul class="rule-list mt-10" data-reveal style="--d:160ms">{reps}</ul>
      <button type="button" data-action="join" data-tab="university" class="btn-light mt-10" data-reveal>Represent your university</button>
    </div>
    <div class="lg:col-span-5 lg:col-start-8 lg:pt-24" data-reveal style="--d:200ms">
      <h3 class="font-display font-semibold text-2xl tracking-tight">What representatives do</h3>
      {rule_list(["Promote lectures and events at their university", "Encourage both medical and physiotherapy students to take part", "Work with existing sports medicine societies", "Gather student feedback and suggest topics", "Help organise the annual conference", "Build links between participating universities"], "mt-6")}
    </div>
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap">
    {sec_head("Faculty", "Specialist faculty.", "A multidisciplinary faculty of consultants, physicians, surgeons and physiotherapists. Faculty will be announced here once confirmed.")}
  </div>
</section>

<section class="py-24 sm:py-32 border-t border-white/10">
  <div class="wrap">
    {sec_head("Collaboration", "Working with the wider community.", "We will seek to collaborate with these organisations as the programme develops.")}
    <ul class="rule-list grid md:grid-cols-3 md:gap-x-10" data-reveal>{"".join(f"<li>{p}</li>" for p in PARTNERS)}</ul>
  </div>
</section>

<section class="relative overflow-hidden border-t border-white/10">
  <div class="absolute inset-0 opacity-40">{img("/img/branch-conference.webp", "w-full h-full object-cover")}</div>
  <div class="absolute inset-0 bg-gradient-to-r from-night via-night/85 to-night/40"></div>
  <div class="wrap relative py-28 sm:py-36">
    <h2 class="h2 max-w-2xl" data-reveal>Expression of interest.</h2>
    <p class="lead mt-5 max-w-lg" data-reveal style="--d:80ms">We welcome university representatives, students, specialist clinicians and partners, and suggestions on the curriculum and programme.</p>
    <div class="mt-9" data-reveal style="--d:160ms"><button type="button" data-action="join" data-tab="university" class="btn-light">Get in touch</button></div>
  </div>
</section>
'''

NOT_FOUND = '''
<section class="min-h-[80vh] flex items-center">
  <div class="wrap text-center">
    <div class="kicker">404</div>
    <h1 class="display mt-4 text-6xl">Page not found.</h1>
    <p class="lead mt-5">The page you're looking for doesn't exist.</p>
    <a href="/" class="btn-light mt-10">Back to home</a>
  </div>
</section>
'''

PAGES = [
    ("index.html", "/", "", "iConnectSEM | Inter-University Sports Medicine Education",
     "Free online sports medicine lectures, an annual conference and a national network for medical and physiotherapy students.", HOME),
    ("lectures/index.html", "/lectures/", "Lectures", "Lectures | iConnectSEM",
     "Six 60-minute online sports medicine lectures a year, taught jointly by sports physicians, radiologists, surgeons and physiotherapists.", LECTURES),
    ("conference/index.html", "/conference/", "Conference", "1st Annual iConnectSEM Conference",
     "A face-to-face meeting for healthcare professionals and students interested in sport and exercise medicine.", CONFERENCE),
    ("network/index.html", "/network/", "Network", "Network | iConnectSEM",
     "Programme leadership, university student representatives and collaborators of iConnectSEM.", NETWORK),
    ("404.html", "/404", "", "Page not found | iConnectSEM", "Page not found.", NOT_FOUND),
]

if __name__ == "__main__":
    for f, path, active, title, desc, body in PAGES:
        out = os.path.join(DIST, f)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            fh.write(head(title, desc, path) + header(active) + body + FOOTER + MODALS + scripts())
    with open(os.path.join(HERE, "app.js")) as src, open(os.path.join(DIST, "app.js"), "w") as dst:
        dst.write(src.read())
    print("built", len(PAGES), "pages")
