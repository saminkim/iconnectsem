#!/usr/bin/env python3
"""Builds the iConnectSEM static site into ../dist"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "..", "site")
SITE = "https://iconnectsem.com"

LOGO = '''<svg class="{cls}" viewBox="0 0 44 44" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect x="1.5" y="1.5" width="41" height="41" rx="12" fill="#EDF4FC" stroke="#C8DFF6" stroke-width="1.5"/>
  <circle cx="15.5" cy="15" r="1.75" fill="#5B8EC9"/>
  <path d="M15.5 19.5V28.5" stroke="#1B3252" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M30.5 18.2C29.2 16.4 27.1 15.3 24.8 15.5C21.2 15.8 19.2 18.8 19.2 22C19.2 25.2 21.2 28.2 24.8 28.5C27.1 28.7 29.2 27.6 30.5 25.8" stroke="#1B3252" stroke-width="2.2" stroke-linecap="round"/>
</svg>'''

ARROW = '<svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6"/></svg>'

NAV = [("Lectures", "/lectures/"), ("Conference", "/conference/"), ("Network", "/network/")]


def head(title, desc, path):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{SITE}{path}" />
  <meta name="theme-color" content="#1B3252" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="iConnectSEM" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{SITE}{path}" />
  <meta name="twitter:card" content="summary" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400;1,6..72,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
</head>
<body class="bg-canvas text-ink font-sans antialiased selection:bg-powder selection:text-ink">
'''


def header(active):
    links = "".join(
        f'<a href="{href}" class="nav-link{" is-active" if name == active else ""}">{name}</a>'
        for name, href in NAV)
    mlinks = "".join(
        f'<a href="{href}" class="block px-3 py-3 rounded-xl text-base font-medium {"bg-mist text-ink" if name == active else "text-steel hover:bg-mist"}">{name}</a>'
        for name, href in NAV)
    return f'''
<header class="sticky top-0 z-40 glass-header border-b border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    <div class="flex items-center justify-between h-16 md:h-[72px] gap-4">
      <a href="/" class="flex items-center gap-3 shrink-0" aria-label="iConnectSEM home">
        {LOGO.format(cls="w-9 h-9 shrink-0")}
        <span class="leading-none">
          <span class="block text-lg font-bold tracking-tight text-ink">iConnect<span class="text-cornflower font-semibold">SEM</span></span>
          <span class="hidden sm:block text-[9px] font-semibold tracking-[0.24em] text-muted uppercase mt-1">Connect · Learn · Inspire</span>
        </span>
      </a>
      <nav class="hidden md:flex items-center gap-9" aria-label="Main">{links}</nav>
      <div class="flex items-center gap-2 sm:gap-3">
        <button type="button" data-action="vault" class="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full border border-skyline bg-white hover:bg-mist text-ink text-xs sm:text-sm font-semibold transition" aria-label="Open My Vault">
          <svg class="w-4 h-4 text-cornflower" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M5 5a2 2 0 012-2h10a2 2 0 012 2v16l-7-3.5L5 21V5z"/></svg>
          <span class="hidden sm:inline">My Vault</span>
          <span data-vault-count class="inline-flex items-center justify-center min-w-[18px] h-[18px] px-1 rounded-full bg-brandNavy text-white text-[10px] font-bold">0</span>
        </button>
        <button type="button" data-action="join" data-tab="student" class="whitespace-nowrap px-3.5 sm:px-5 py-2 rounded-full bg-brandNavy hover:bg-cornflowerHover text-white text-xs sm:text-sm font-semibold shadow-soft transition">Join free</button>
        <button type="button" data-action="menu" class="md:hidden w-9 h-9 rounded-full border border-skyline bg-white flex items-center justify-center" aria-label="Menu">
          <svg class="w-4 h-4 text-ink pointer-events-none" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" d="M4 7h16M4 12h16M4 17h16"/></svg>
        </button>
      </div>
    </div>
    <nav id="mobile-nav" class="hidden md:hidden pb-4 space-y-1" aria-label="Mobile">{mlinks}</nav>
  </div>
</header>
<main>
'''


FOOTER = f'''
</main>
<footer class="bg-white border-t border-skyline/70">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 py-14">
    <div class="grid gap-10 md:grid-cols-12">
      <div class="md:col-span-5 space-y-4">
        <a href="/" class="flex items-center gap-3">
          {LOGO.format(cls="w-9 h-9 shrink-0")}
          <span class="text-lg font-bold tracking-tight text-ink">iConnect<span class="text-cornflower font-semibold">SEM</span></span>
        </a>
        <p class="text-sm text-steel leading-relaxed max-w-sm">An inter-university sports medicine education programme for medical and physiotherapy students.</p>
      </div>
      <div class="md:col-span-3">
        <div class="footer-head">Programme</div>
        <ul class="mt-4 space-y-2.5 text-sm text-steel">
          <li><a class="hover:text-ink" href="/lectures/">Lectures</a></li>
          <li><a class="hover:text-ink" href="/conference/">Conference</a></li>
          <li><a class="hover:text-ink" href="/network/">Network</a></li>
        </ul>
      </div>
      <div class="md:col-span-4">
        <div class="footer-head">Get involved</div>
        <ul class="mt-4 space-y-2.5 text-sm text-steel">
          <li><button type="button" data-action="join" data-tab="student" class="hover:text-ink">Join as a student</button></li>
          <li><button type="button" data-action="join" data-tab="university" class="hover:text-ink">Represent your university</button></li>
          <li><button type="button" data-action="vault" class="hover:text-ink">My Vault</button></li>
        </ul>
      </div>
    </div>
    <div class="mt-12 pt-6 border-t border-skyline/70 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-muted">
      <p class="max-w-2xl leading-relaxed">iConnectSEM is a proposed programme. Faculty and partners are listed as proposed and subject to confirmation. All clinical images used in teaching are anonymised.</p>
      <p class="shrink-0">© 2026 iConnectSEM</p>
    </div>
  </div>
</footer>
'''

MODALS = '''
<!-- Lecture studio -->
<div id="studio-modal" data-backdrop class="hidden fixed inset-0 z-50 modal-backdrop flex items-center justify-center p-3 sm:p-6" role="dialog" aria-modal="true" aria-labelledby="studio-title">
  <div class="bg-white rounded-3xl max-w-3xl w-full max-h-[92vh] overflow-hidden shadow-soft-lg border border-skyline flex flex-col">
    <div class="px-6 py-4 border-b border-skyline/70 flex items-center justify-between gap-4">
      <div class="min-w-0">
        <div id="studio-code" class="text-[11px] font-semibold tracking-[0.16em] uppercase text-cornflower"></div>
        <h2 id="studio-title" class="font-serif text-xl sm:text-2xl text-ink truncate"></h2>
      </div>
      <button type="button" data-action="close-studio" class="icon-btn" aria-label="Close">✕</button>
    </div>
    <div class="overflow-y-auto p-6 space-y-6">
      <div class="rounded-2xl bg-brandNavy text-white overflow-hidden">
        <div class="h-44 sm:h-52 flex flex-col items-center justify-center p-6 text-center gap-2">
          <span id="studio-chapter" class="px-3 py-1 rounded-full bg-white/10 text-xs text-powder"></span>
          <div id="studio-stage-title" class="font-serif text-xl sm:text-2xl"></div>
          <div class="text-[11px] text-powder/70">Preview player · recordings are published after each live session</div>
        </div>
        <div class="bg-[#13253E] px-5 py-3.5 space-y-2.5">
          <input id="studio-scrubber" type="range" min="0" max="60" value="0" class="w-full accent-[#A8CCF0] cursor-pointer" aria-label="Lecture position" />
          <div class="flex items-center justify-between">
            <button id="studio-play-btn" type="button" data-action="toggle-play" class="px-4 py-1.5 rounded-full bg-white text-brandNavy hover:bg-powder text-xs font-bold transition">▶ Play</button>
            <span id="studio-time" class="text-xs font-mono text-powder">00:00 / 60:00</span>
          </div>
        </div>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex gap-2">
          <button type="button" data-action="stab" data-stab="overview" class="px-4 py-2 rounded-full text-sm font-semibold transition">Outline</button>
          <button type="button" data-action="stab" data-stab="case" class="px-4 py-2 rounded-full text-sm font-semibold transition">Case</button>
        </div>
        <button id="studio-complete-btn" type="button" data-action="complete" class="complete-btn px-4 py-2 rounded-full text-sm font-semibold border transition">Mark complete</button>
      </div>
      <div id="studio-tab-content"></div>
    </div>
  </div>
</div>

<!-- Registration -->
<div id="reg-modal" data-backdrop class="hidden fixed inset-0 z-50 modal-backdrop flex items-center justify-center p-4 overflow-y-auto" role="dialog" aria-modal="true" aria-labelledby="reg-title">
  <div class="bg-white rounded-3xl max-w-lg w-full overflow-hidden shadow-soft-lg border border-skyline">
    <div class="px-7 pt-6 pb-4 flex items-start justify-between gap-4">
      <div>
        <h2 id="reg-title" class="font-serif text-2xl text-ink">Join iConnectSEM</h2>
        <p class="text-sm text-steel mt-1">Free for medical and physiotherapy students.</p>
      </div>
      <button type="button" data-action="close-reg" class="icon-btn" aria-label="Close">✕</button>
    </div>
    <div class="flex gap-6 px-7 border-b border-skyline/70">
      <button type="button" data-action="regtab" data-regtab="student" class="pb-3 text-sm font-semibold border-b-2 transition">Join as a student</button>
      <button type="button" data-action="regtab" data-regtab="university" class="pb-3 text-sm font-semibold border-b-2 transition">Represent your university</button>
    </div>
    <div class="p-7">
      <form id="reg-student" data-reg-form class="space-y-4">
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>Full name</span><input required type="text" autocomplete="name" /></label>
          <label class="field"><span>University email</span><input required type="email" autocomplete="email" placeholder="name@university.ac.uk" /></label>
        </div>
        <div class="grid sm:grid-cols-2 gap-4">
          <label class="field"><span>University</span><input required type="text" placeholder="e.g. University of Liverpool" /></label>
          <label class="field"><span>I am a</span>
            <select>
              <option>Medical student</option>
              <option>Physiotherapy student</option>
              <option>Doctor in training</option>
              <option>Physiotherapist or allied health professional</option>
              <option>Specialist clinician</option>
            </select>
          </label>
        </div>
        <button type="submit" class="w-full py-3 rounded-full bg-brandNavy hover:bg-cornflowerHover text-white text-sm font-semibold transition">Register interest</button>
      </form>

      <div id="reg-university" class="hidden space-y-5">
        <p class="text-sm text-steel leading-relaxed">Each participating university appoints medical and physiotherapy student representatives. Representatives promote events locally, liaise with sports medicine societies and help shape the programme.</p>
        <div class="p-4 rounded-2xl bg-mist border border-skyline/80">
          <div class="flex items-center justify-between gap-2 mb-2">
            <span class="text-[11px] font-semibold uppercase tracking-wider text-cornflower">Message for your society committee</span>
            <button type="button" data-action="copy-pitch" class="px-3 py-1 rounded-full bg-white hover:bg-powder border border-skyline text-ink text-xs font-semibold transition">Copy</button>
          </div>
          <p id="pitch-text" class="text-sm text-steel leading-relaxed">I would like our society to join iConnectSEM, an inter-university sports medicine education programme for medical and physiotherapy students. It offers a free online specialist lecture every two months, led by Professor Waqar A. Bhatti, and an annual national conference. I would act as our university representative and promote the programme locally. Would the committee support our participation?</p>
        </div>
        <form data-reg-form class="space-y-4">
          <div class="grid sm:grid-cols-2 gap-4">
            <label class="field"><span>Your name</span><input required type="text" autocomplete="name" /></label>
            <label class="field"><span>University or society</span><input required type="text" /></label>
          </div>
          <label class="field"><span>Email</span><input required type="email" autocomplete="email" /></label>
          <button type="submit" class="w-full py-3 rounded-full bg-brandNavy hover:bg-cornflowerHover text-white text-sm font-semibold transition">Express interest</button>
        </form>
      </div>
    </div>
  </div>
</div>

<!-- Vault drawer -->
<div id="vault-drawer" data-backdrop class="hidden fixed inset-0 z-50 modal-backdrop flex justify-end" role="dialog" aria-modal="true" aria-labelledby="vault-title">
  <div class="bg-white w-full max-w-md h-full shadow-soft-lg border-l border-skyline flex flex-col">
    <div class="px-6 py-5 border-b border-skyline/70 flex items-center justify-between">
      <div>
        <h2 id="vault-title" class="font-serif text-2xl text-ink">My Vault</h2>
        <p class="text-sm text-steel">Saved lectures and progress</p>
      </div>
      <button type="button" data-action="close-vault" class="icon-btn" aria-label="Close">✕</button>
    </div>
    <div class="p-6 overflow-y-auto flex-1 space-y-7">
      <div class="p-5 rounded-2xl bg-canvas border border-skyline/80 space-y-4">
        <div>
          <div class="flex items-center justify-between text-sm font-semibold text-ink mb-2"><span>Lectures completed</span><span id="vault-completed-text">0 of 6</span></div>
          <div class="w-full h-2 rounded-full bg-powder overflow-hidden"><div id="vault-completed-bar" class="h-full bg-cornflower rounded-full transition-all duration-500" style="width:0%"></div></div>
        </div>
        <div class="flex items-center justify-between text-sm"><span class="text-steel">Cases answered correctly</span><span id="vault-cases" class="font-semibold text-ink">0 of 6</span></div>
      </div>
      <div>
        <h3 class="footer-head mb-3">Saved lectures</h3>
        <div id="vault-list" class="space-y-3"></div>
      </div>
      <a href="/lectures/" class="block text-center text-sm font-semibold text-cornflowerHover hover:underline">Browse all lectures →</a>
    </div>
  </div>
</div>

<div id="toast-container" class="fixed bottom-5 right-5 z-[70] flex flex-col gap-2 pointer-events-none" aria-live="polite"></div>
<script src="/app.js" defer></script>
</body>
</html>
'''


def page_header(eyebrow, title, lead):
    return f'''
<section class="hero-wash border-b border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 pt-16 pb-14 sm:pt-24 sm:pb-20">
    <div class="eyebrow">{eyebrow}</div>
    <h1 class="mt-4 font-serif text-4xl sm:text-5xl lg:text-[3.4rem] text-ink leading-[1.1] tracking-tight max-w-3xl">{title}</h1>
    <p class="mt-5 text-base sm:text-lg text-steel leading-relaxed max-w-2xl">{lead}</p>
  </div>
</section>
'''


def section_head(eyebrow, title, lead=""):
    lead_html = f'<p class="mt-3 text-base text-steel leading-relaxed">{lead}</p>' if lead else ""
    return f'''<div class="max-w-2xl mb-10">
      <div class="eyebrow">{eyebrow}</div>
      <h2 class="mt-3 font-serif text-3xl sm:text-4xl text-ink leading-tight">{title}</h2>
      {lead_html}
    </div>'''


def bullets(items, cols=""):
    lis = "".join(f'<li class="flex gap-3"><span class="dot"></span><span>{i}</span></li>' for i in items)
    return f'<ul class="space-y-3 text-sm sm:text-[15px] text-steel leading-relaxed {cols}">{lis}</ul>'


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
HOME = f'''
<section class="hero-wash border-b border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 pt-16 pb-16 sm:pt-24 sm:pb-24">
    <div class="grid lg:grid-cols-12 gap-12 lg:gap-16 items-center">
      <div class="lg:col-span-7">
        <div class="eyebrow">Inter-university sports medicine education</div>
        <h1 class="mt-5 font-serif text-[2.6rem] sm:text-5xl lg:text-[3.6rem] text-ink leading-[1.08] tracking-tight">
          Specialist sports medicine teaching, <span class="italic text-cornflowerHover">shared across universities.</span>
        </h1>
        <p class="mt-6 text-base sm:text-lg text-steel leading-relaxed max-w-xl">
          Free online lectures, an annual conference and a national student network, connecting medical and physiotherapy students with clinicians working in elite sport, academic medicine and the NHS.
        </p>
        <div class="mt-8 flex flex-wrap gap-3">
          <a href="/lectures/" class="btn-primary">Explore lectures {ARROW}</a>
          <button type="button" data-action="join" data-tab="student" class="btn-secondary">Join free</button>
        </div>
      </div>
      <div class="lg:col-span-5">
        <div class="rounded-3xl bg-white border border-skyline shadow-soft-lg overflow-hidden">
          <div class="relative h-48 bg-gradient-to-br from-mist via-powder/70 to-mist flex items-center justify-center overflow-hidden">
            <svg class="absolute inset-0 w-full h-full waveform-drift" viewBox="0 0 440 200" fill="none" aria-hidden="true">
              <path d="M220 14 L52 200 Q220 230 388 200 Z" fill="#DCEBFA" fill-opacity="0.55"/>
              <path d="M90 130 Q220 88 350 130" stroke="#5B8EC9" stroke-opacity="0.45" stroke-width="1.5"/>
              <path d="M72 158 Q220 116 368 158" stroke="#5B8EC9" stroke-opacity="0.3" stroke-width="1.5" stroke-dasharray="4 4"/>
              <path d="M120 100 Q220 70 320 100" stroke="#1B3252" stroke-opacity="0.2" stroke-width="1.2"/>
            </svg>
            <button type="button" data-action="play" data-id="1" aria-label="Open Session 01" class="relative w-14 h-14 rounded-full bg-brandNavy hover:bg-cornflowerHover text-white flex items-center justify-center shadow-soft-lg transition-transform hover:scale-105">
              <svg class="w-5 h-5 ml-0.5" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
            </button>
          </div>
          <div class="p-7">
            <div class="flex items-center justify-between text-xs">
              <span class="font-semibold uppercase tracking-[0.16em] text-cornflower">Inaugural lecture</span>
              <span class="text-muted">60 min</span>
            </div>
            <h2 class="mt-2 font-serif text-2xl text-ink">Shoulder Overuse Injuries — Part I</h2>
            <p class="mt-1.5 text-sm text-steel">Rotator cuff pathology, impingement and tendinopathy.</p>
            <div class="mt-5 flex gap-2.5">
              <button type="button" data-action="play" data-id="1" class="flex-1 py-2.5 rounded-full bg-mist hover:bg-powder border border-skyline text-ink text-sm font-semibold transition">Open lecture</button>
              <button type="button" data-action="save" data-id="1" data-save-btn="1" class="save-btn py-2.5 px-4 rounded-full border border-skyline bg-white text-steel hover:bg-mist text-sm font-semibold transition">Save</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-white">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    {section_head("The programme", "Three ways to take part", "iConnectSEM is built around three branches. Each is open to medical and physiotherapy students at any participating university.")}
    <div class="grid md:grid-cols-3 gap-6">
      <a href="/lectures/" class="branch-card group">
        <span class="branch-num">01</span>
        <h3 class="font-serif text-3xl text-ink">Lectures</h3>
        <p class="text-[15px] text-steel leading-relaxed">Six 60-minute online sessions a year, every two months. Each combines anatomy, examination, imaging and rehabilitation with interactive MRI and ultrasound cases.</p>
        <span class="branch-link">View the lecture programme {ARROW}</span>
      </a>
      <a href="/conference/" class="branch-card group">
        <span class="branch-num">02</span>
        <h3 class="font-serif text-3xl text-ink">Conference</h3>
        <p class="text-[15px] text-steel leading-relaxed">An annual in-person meeting with keynote lectures, live ultrasound demonstrations, practical workshops and student research presentations.</p>
        <span class="branch-link">See the conference {ARROW}</span>
      </a>
      <a href="/network/" class="branch-card group">
        <span class="branch-num">03</span>
        <h3 class="font-serif text-3xl text-ink">Network</h3>
        <p class="text-[15px] text-steel leading-relaxed">Student representatives at universities across the UK, working with a multidisciplinary specialist faculty to build a national sports medicine community.</p>
        <span class="branch-link">Meet the network {ARROW}</span>
      </a>
    </div>
  </div>
</section>

<section class="py-20 sm:py-28 bg-canvas border-y border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 grid lg:grid-cols-12 gap-12">
    <div class="lg:col-span-5">
      <div class="eyebrow">Why iConnectSEM</div>
      <h2 class="mt-3 font-serif text-3xl sm:text-4xl text-ink leading-tight">Bridging undergraduate education and specialist practice</h2>
      <p class="mt-4 text-base text-steel leading-relaxed">High-quality specialist teaching should not depend on which university you attend or where you live. Every lecture is delivered jointly by clinicians from across the multidisciplinary team.</p>
    </div>
    <div class="lg:col-span-7 grid sm:grid-cols-2 gap-6">
      <div class="p-7 rounded-3xl bg-white border border-skyline/80">
        <h3 class="font-serif text-xl text-ink mb-4">For students</h3>
        {bullets(["Direct access to experienced specialist clinicians", "Stronger MRI and ultrasound interpretation", "Clinical reasoning, rehabilitation and return-to-play decisions", "Mentorship, research and presentation opportunities", "Certificates of participation"])}
      </div>
      <div class="p-7 rounded-3xl bg-white border border-skyline/80">
        <h3 class="font-serif text-xl text-ink mb-4">For faculty</h3>
        {bullets(["A professional profile and recognition of teaching", "A national educational presence", "Attendance data and student feedback", "Supporting evidence for appraisal", "Collaboration across specialties"])}
      </div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-white">
  <div class="max-w-4xl mx-auto px-5 sm:px-8 text-center">
    <h2 class="font-serif text-3xl sm:text-4xl text-ink leading-tight">Bring iConnectSEM to your university</h2>
    <p class="mt-4 text-base text-steel leading-relaxed max-w-2xl mx-auto">We welcome student representatives, specialist clinicians, educational organisations and partners. Get in touch to take part.</p>
    <div class="mt-8 flex flex-wrap justify-center gap-3">
      <button type="button" data-action="join" data-tab="university" class="btn-primary">Represent your university</button>
      <a href="/network/" class="btn-secondary">About the network</a>
    </div>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# LECTURES
# ---------------------------------------------------------------------------
FORMAT = [("0–5", "Introduction and learning objectives"), ("5–15", "Anatomy and biomechanics"),
          ("15–25", "Clinical presentation and examination"), ("25–35", "Imaging findings and interpretation"),
          ("35–45", "Management, rehabilitation and return to play"), ("45–55", "Interactive clinical and imaging cases"),
          ("55–60", "Questions and key learning points")]
fmt_html = "".join(f'''<li class="grid grid-cols-[4.5rem_1fr] sm:grid-cols-[6rem_1fr] gap-4 py-4 border-b border-skyline/60 last:border-0">
  <span class="font-mono text-sm text-cornflower pt-0.5">{t} min</span><span class="text-[15px] text-ink">{l}</span></li>''' for t, l in FORMAT)

TOPICS = ["Bone stress injuries in athletes", "Muscle injury classification and prognosis", "Ultrasound-guided tendon interventions",
          "Platelet-rich plasma and orthobiologics", "Pre-signing medical assessments in professional football", "Drugs in sport and anti-doping",
          "Injury prevention and rehabilitation", "Return-to-play decision-making", "The multidisciplinary team in elite sport",
          "Sports injuries in female athletes", "Paediatric and adolescent sports injuries", "Career pathways in sport and exercise medicine"]
topics_html = "".join(f'<li class="topic">{t}</li>' for t in TOPICS)

LECTURES = page_header("Lectures", "Online specialist lectures, every two months",
    "Six 60-minute sessions a year. Each is taught jointly by sports physicians, radiologists, orthopaedic surgeons or specialist physiotherapists, and built around real clinical and imaging cases.") + f'''
<section class="py-20 sm:py-24 bg-canvas">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-10">
      <div>
        <div class="eyebrow">Year one curriculum</div>
        <h2 class="mt-3 font-serif text-3xl sm:text-4xl text-ink">Overuse injuries, joint by joint</h2>
      </div>
      <div class="flex flex-col sm:flex-row gap-3 sm:items-center">
        <div class="inline-flex p-1 rounded-full bg-mist border border-skyline/80 self-start">
          <button type="button" data-action="ltab" data-ltab="all" class="px-4 py-2 rounded-full text-sm font-semibold transition">All sessions</button>
          <button type="button" data-action="ltab" data-ltab="saved" class="px-4 py-2 rounded-full text-sm font-semibold transition">Saved (<span data-vault-count>0</span>)</button>
        </div>
        <label class="relative">
          <span class="sr-only">Search lectures</span>
          <svg class="w-4 h-4 text-muted absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" d="M21 21l-4.35-4.35M11 19a8 8 0 100-16 8 8 0 000 16z"/></svg>
          <input id="library-search" type="search" placeholder="Search topics" class="w-full sm:w-56 pl-10 pr-4 py-2.5 rounded-full bg-white border border-skyline text-sm placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-cornflower/25 focus:border-cornflower" />
        </label>
      </div>
    </div>
    <div id="library-grid" class="grid md:grid-cols-2 lg:grid-cols-3 gap-6"></div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-white border-y border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 grid lg:grid-cols-12 gap-12">
    <div class="lg:col-span-5">
      <div class="eyebrow">Lecture format</div>
      <h2 class="mt-3 font-serif text-3xl sm:text-4xl text-ink leading-tight">The same clear structure, every session</h2>
      <p class="mt-4 text-base text-steel leading-relaxed">Every lecture includes evidence-based content, two to three interactive MRI or ultrasound cases with answers, examination findings, discussion questions and recommended reading.</p>
    </div>
    <ol class="lg:col-span-7">{fmt_html}</ol>
  </div>
</section>

<section class="py-20 sm:py-24 bg-canvas">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    {section_head("Future sessions", "Topics in development", "Further sessions will build on the core curriculum.")}
    <ul class="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">{topics_html}</ul>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# CONFERENCE
# ---------------------------------------------------------------------------
def col(title, items):
    return f'''<div class="p-8 rounded-3xl bg-white border border-skyline/80 shadow-soft">
      <h3 class="font-serif text-2xl text-ink mb-5">{title}</h3>{bullets(items)}</div>'''

CONFERENCE = page_header("Conference", "The Annual Inter-University Conference",
    "A face-to-face meeting where students work alongside specialist faculty and meet peers from other universities. The first annual meeting is being planned now.") + f'''
<section class="py-20 sm:py-24 bg-white">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    <div class="grid sm:grid-cols-3 gap-px bg-skyline/70 rounded-3xl overflow-hidden border border-skyline/70 mb-16">
      <div class="bg-white p-7"><div class="footer-head">Event</div><div class="mt-2 font-serif text-xl text-ink">1st Annual iConnectSEM Meeting</div></div>
      <div class="bg-white p-7"><div class="footer-head">Date and venue</div><div class="mt-2 font-serif text-xl text-ink">To be announced</div></div>
      <div class="bg-white p-7"><div class="footer-head">Open to</div><div class="mt-2 font-serif text-xl text-ink">Medical and physiotherapy students</div></div>
    </div>
    {section_head("Programme", "Learn, practise and present")}
    <div class="grid md:grid-cols-3 gap-6">
      {col("Learn", ["Specialist keynote lectures", "Sports injury management discussions", "Interactive multidisciplinary case presentations"])}
      {col("Practise", ["Live musculoskeletal ultrasound demonstrations", "Clinical examination workshops", "MRI interpretation workshops", "Physiotherapy and rehabilitation workshops"])}
      {col("Present and connect", ["Student research and poster presentations", "Presentation prizes and educational awards", "Career development sessions", "Networking and mentorship"])}
    </div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-canvas border-y border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 grid md:grid-cols-2 gap-6">
    <div class="p-8 rounded-3xl bg-white border border-skyline/80">
      <h3 class="font-serif text-2xl text-ink">Programme review</h3>
      <p class="mt-3 text-[15px] text-steel leading-relaxed">The conference programme is reviewed by Dr Sam Kim, working with the programme leadership and university student representatives.</p>
    </div>
    <div class="p-8 rounded-3xl bg-white border border-skyline/80">
      <h3 class="font-serif text-2xl text-ink">Accessible by design</h3>
      <p class="mt-3 text-[15px] text-steel leading-relaxed">Educational sponsorship will help keep places free or affordable for students. Sponsors have no influence on educational content, clinical recommendations or faculty independence.</p>
    </div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-white">
  <div class="max-w-4xl mx-auto px-5 sm:px-8 text-center">
    <h2 class="font-serif text-3xl sm:text-4xl text-ink">Register your interest</h2>
    <p class="mt-4 text-base text-steel max-w-xl mx-auto">Be the first to hear when dates, venue and abstract submission open.</p>
    <div class="mt-8"><button type="button" data-action="join" data-tab="student" class="btn-primary">Register interest</button></div>
  </div>
</section>
'''

# ---------------------------------------------------------------------------
# NETWORK
# ---------------------------------------------------------------------------
LEADERS = [("WB", "Professor Waqar A. Bhatti", "FRCS (Ed), FRCR", "Founder and Programme Director", "Programme lead and educational reviewer. Consultant musculoskeletal and sports radiologist."),
           ("SK", "Dr Sam Kim", "", "Conference Programme Reviewer", "Reviews the annual conference programme with the leadership and student representatives."),
           ("SA", "Miss Sana Ahmad", "", "Inter-University Student President", "Leads the network of university student representatives.")]
leaders_html = "".join(f'''<div class="p-7 rounded-3xl bg-white border border-skyline/80 shadow-soft">
  <div class="w-12 h-12 rounded-2xl bg-mist border border-skyline flex items-center justify-center font-serif text-lg text-brandNavy">{i}</div>
  <div class="mt-5 text-[11px] font-semibold uppercase tracking-[0.14em] text-cornflower">{r}</div>
  <h3 class="mt-1.5 font-serif text-xl text-ink">{n}</h3>{f'<div class="text-xs text-muted mt-0.5">{c}</div>' if c else ''}
  <p class="mt-2 text-sm text-steel leading-relaxed">{d}</p></div>''' for i, n, c, r, d in LEADERS)

REPS = [("Bangor University", "Alyssa"), ("University of Liverpool", "Sana"), ("Newcastle University", "Ayman"),
        ("University of Manchester", "Adam"), ("Barts and The London", "Numan"), ("University College London", "Hasan Mubashar")]
reps_html = "".join(f'<tr><td class="py-3.5 pr-4 text-ink">{u}</td><td class="py-3.5 text-steel">{n}</td></tr>' for u, n in REPS)

FACULTY = [
    ("Musculoskeletal and Sports Radiology", ["Professor Waqar A. Bhatti", "Dr Gulraiz Ahmad", "Dr Jawad Naqvi"]),
    ("Sport and Exercise Medicine", ["Dr Leon Creaney", "Professor John Rogers", "Dr Sam Thistleton", "Dr Shoaib Amaan", "Dr Sam Kim",
                                      "Dr Rebecca Robinson", "Dr Bryan English", "Dr Ron Bhattacharya", "Dr Steve McNally"]),
    ("Orthopaedic Surgery", ["Professor Len Funk", "Mr Zaf Naqui", "Professor Damian Griffin", "Professor Adam Watts", "Mr Kunal Hinduja",
                             "Mr Ronnie Davies", "Professor James Calder", "Professor Ernest Schilders", "Mr Neil Jain", "Professor Damian Fahey (Spine)"]),
    ("Additional Specialist Faculty", ["Dr Thamindu Wedatilake", "Professor Aali Sheen", "Mr Raheel Shariff", "Dr Max Sala"]),
]
fac_html = "".join(f'''<div class="p-7 rounded-3xl bg-white border border-skyline/80">
  <h3 class="text-[11px] font-semibold uppercase tracking-[0.14em] text-cornflower">{g}</h3>
  <ul class="mt-4 space-y-2 text-[15px] text-ink">{"".join(f"<li>{n}</li>" for n in names)}</ul></div>''' for g, names in FACULTY)

PARTNERS = ["UK medical schools", "University physiotherapy departments", "University sports medicine societies", "NHS specialist departments",
            "Professional sporting organisations", "Faculty of Sport and Exercise Medicine (FSEM)", "British Association of Sport and Exercise Medicine (BASEM)",
            "Radiology, orthopaedic and physiotherapy professional bodies", "Regional sports medicine networks"]
partners_html = "".join(f'<li class="topic">{p}</li>' for p in PARTNERS)

NETWORK = page_header("Network", "A national network for sports medicine education",
    "Students, universities and specialist clinicians working together, with representatives at each participating university and a multidisciplinary faculty behind every session.") + f'''
<section class="py-20 sm:py-24 bg-white">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    {section_head("Leadership", "Programme leadership")}
    <div class="grid md:grid-cols-3 gap-6">{leaders_html}</div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-canvas border-y border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8 grid lg:grid-cols-12 gap-12">
    <div class="lg:col-span-6">
      <div class="eyebrow">Universities</div>
      <h2 class="mt-3 font-serif text-3xl sm:text-4xl text-ink leading-tight">Student representatives</h2>
      <p class="mt-4 text-base text-steel leading-relaxed">Each participating university is encouraged to appoint both a medical and a physiotherapy student representative. Further universities will be invited as the programme grows.</p>
      <div class="mt-8 rounded-3xl bg-white border border-skyline/80 px-7 py-3">
        <table class="w-full text-left text-[15px]">
          <thead class="sr-only"><tr><th>University</th><th>Representative</th></tr></thead>
          <tbody class="divide-y divide-skyline/60">{reps_html}</tbody>
        </table>
      </div>
      <button type="button" data-action="join" data-tab="university" class="mt-6 btn-primary">Represent your university</button>
    </div>
    <div class="lg:col-span-6 lg:pt-16">
      <div class="p-8 rounded-3xl bg-white border border-skyline/80">
        <h3 class="font-serif text-2xl text-ink mb-5">What representatives do</h3>
        {bullets(["Promote lectures and events at their university", "Encourage both medical and physiotherapy students to take part", "Work with existing sports medicine societies", "Gather student feedback and suggest topics", "Help organise the annual conference", "Build links between participating universities"])}
      </div>
    </div>
  </div>
</section>

<section class="py-20 sm:py-24 bg-white">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    {section_head("Faculty", "Proposed specialist faculty", "A multidisciplinary faculty of consultants, physicians and surgeons. Specialist physiotherapy and rehabilitation faculty will also be invited to contribute.")}
    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-6 items-start">{fac_html}</div>
    <p class="mt-6 text-xs text-muted">Faculty are proposed and subject to confirmation.</p>
  </div>
</section>

<section class="py-20 sm:py-24 bg-canvas border-t border-skyline/60">
  <div class="max-w-6xl mx-auto px-5 sm:px-8">
    {section_head("Collaboration", "Working with the wider community", "We will seek to collaborate with the following organisations as the programme develops.")}
    <ul class="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">{partners_html}</ul>
    <div class="mt-14 p-8 sm:p-10 rounded-3xl bg-brandNavy text-white flex flex-col md:flex-row md:items-center justify-between gap-6">
      <div>
        <h3 class="font-serif text-2xl sm:text-3xl">Expression of interest</h3>
        <p class="mt-2 text-sm text-powder/90 max-w-xl">We welcome university representatives, students, specialist clinicians and partners, along with suggestions on the curriculum and programme.</p>
      </div>
      <button type="button" data-action="join" data-tab="university" class="shrink-0 px-6 py-3 rounded-full bg-white text-brandNavy hover:bg-powder text-sm font-semibold transition">Get in touch</button>
    </div>
  </div>
</section>
'''

NOT_FOUND = '''
<section class="hero-wash min-h-[60vh] flex items-center">
  <div class="max-w-xl mx-auto px-5 text-center">
    <div class="eyebrow">404</div>
    <h1 class="mt-3 font-serif text-4xl text-ink">Page not found</h1>
    <p class="mt-3 text-steel">The page you're looking for doesn't exist.</p>
    <a href="/" class="mt-8 btn-primary">Back to home</a>
  </div>
</section>
'''

PAGES = [
    ("index.html", "/", "", "iConnectSEM | Inter-University Sports Medicine Education",
     "Free online sports medicine lectures, an annual conference and a national network for medical and physiotherapy students.", HOME),
    ("lectures/index.html", "/lectures/", "Lectures", "Lectures | iConnectSEM",
     "Six 60-minute online sports medicine lectures a year, taught jointly by sports physicians, radiologists, surgeons and physiotherapists.", LECTURES),
    ("conference/index.html", "/conference/", "Conference", "Conference | iConnectSEM",
     "The Annual Inter-University iConnectSEM Conference: keynote lectures, live ultrasound, workshops and student research.", CONFERENCE),
    ("network/index.html", "/network/", "Network", "Network | iConnectSEM",
     "Programme leadership, university student representatives and the proposed specialist faculty of iConnectSEM.", NETWORK),
    ("404.html", "/404", "", "Page not found | iConnectSEM", "Page not found.", NOT_FOUND),
]

if __name__ == "__main__":
    for f, path, active, title, desc, body in PAGES:
        out = os.path.join(DIST, f)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            fh.write(head(title, desc, path) + header(active) + body + FOOTER + MODALS)
    shutil.copy(os.path.join(HERE, "app.js"), os.path.join(DIST, "app.js"))
    print("built", len(PAGES), "pages")
