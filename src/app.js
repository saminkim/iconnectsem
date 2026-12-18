// iConnectSEM — shared site script
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  let MODULES = [];
  try { MODULES = JSON.parse($("modules-data").textContent); } catch (e) {}

  const CHAPTERS = [
    { min: 0, label: "Introduction and learning objectives" },
    { min: 5, label: "Anatomy and biomechanics" },
    { min: 15, label: "Clinical presentation and examination" },
    { min: 25, label: "Imaging findings and interpretation" },
    { min: 35, label: "Management, rehabilitation and return to play" },
    { min: 45, label: "Interactive clinical and imaging cases" },
    { min: 55, label: "Questions and key learning points" }
  ];
  const ICON = {
    play: '<svg class="w-5 h-5 ml-0.5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    mark: '<svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linejoin="round" d="M6 4h12v17l-6-4-6 4V4z"/></svg>'
  };

  // ---------------------------------------------------------------------
  // STATE (this browser only, until accounts are added)
  // ---------------------------------------------------------------------
  const KEY = "iconnectsem_state_v2";
  let state = { saved: [1], completed: [], answered: [] };
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s) state = Object.assign(state, s); } catch (e) {}
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} };

  // ---------------------------------------------------------------------
  // TOAST
  // ---------------------------------------------------------------------
  function toast(msg) {
    const box = $("toast-container");
    if (!box) return;
    const el = document.createElement("div");
    el.className = "px-5 py-3 rounded-full bg-paper text-night text-sm font-medium shadow-2xl transition-all duration-500 opacity-0 translate-y-2";
    el.textContent = msg;
    box.appendChild(el);
    requestAnimationFrame(() => el.classList.remove("opacity-0", "translate-y-2"));
    setTimeout(() => { el.classList.add("opacity-0", "translate-y-2"); setTimeout(() => el.remove(), 500); }, 2600);
  }

  // ---------------------------------------------------------------------
  // LAYERS (modals and drawer)
  // ---------------------------------------------------------------------
  let lastFocus = null;
  function openLayer(id) {
    const el = $(id);
    lastFocus = document.activeElement;
    el.classList.add("is-open");
    document.body.style.overflow = "hidden";
    setTimeout(() => { const f = el.querySelector("button, input, select, a[href]"); if (f) f.focus({ preventScroll: true }); }, 60);
  }
  function closeLayer(id) {
    const el = $(id);
    if (!el || !el.classList.contains("is-open")) return;
    el.classList.remove("is-open");
    if (!document.querySelector(".layer.is-open")) document.body.style.overflow = "";
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }

  // ---------------------------------------------------------------------
  // VAULT
  // ---------------------------------------------------------------------
  function syncCounts() {
    document.querySelectorAll("[data-vault-count]").forEach((el) => (el.textContent = state.saved.length));
    document.querySelectorAll("[data-save-btn]").forEach((btn) => {
      const saved = state.saved.includes(Number(btn.dataset.saveBtn));
      btn.classList.toggle("is-saved", saved);
      btn.setAttribute("aria-pressed", saved ? "true" : "false");
    });
  }
  function toggleSave(id) {
    if (!MODULES.find((m) => m.id === id)) return;
    if (state.saved.includes(id)) { state.saved = state.saved.filter((x) => x !== id); toast("Removed from My Vault"); }
    else { state.saved.push(id); toast("Saved to My Vault"); }
    persist(); syncCounts(); renderVault();
    if ($("library-grid") && libTab === "saved") renderLibrary();
  }
  function renderVault() {
    const list = $("vault-list");
    if (!list) return;
    const done = state.completed.length, n = MODULES.length || 6;
    $("vault-completed-text").textContent = `${done} of ${n}`;
    $("vault-completed-bar").style.width = `${Math.round((done / n) * 100)}%`;
    $("vault-cases").textContent = `${state.answered.length} of ${n}`;
    const saved = MODULES.filter((m) => state.saved.includes(m.id));
    list.innerHTML = saved.length ? saved.map((m) => `
      <div class="flex items-center gap-4 p-3 rounded-xl bg-raised border border-white/10">
        <img src="${m.img}" alt="" class="w-14 h-14 rounded-lg object-cover opacity-80" />
        <div class="min-w-0 flex-1">
          <div class="text-[11px] tracking-wider uppercase text-mute">${m.code}</div>
          <div class="font-display font-semibold truncate">${esc(m.title)}</div>
        </div>
        <button type="button" data-action="play" data-id="${m.id}" class="btn btn-sm bg-paper text-night">Open</button>
        <button type="button" data-action="save" data-id="${m.id}" class="icon-btn w-8 h-8 text-xs" aria-label="Remove ${esc(m.title)}">✕</button>
      </div>`).join("") : `<p class="text-sm text-mute">Nothing saved yet. Use the bookmark on any lecture.</p>`;
  }

  // ---------------------------------------------------------------------
  // LECTURE LIBRARY (lectures page)
  // ---------------------------------------------------------------------
  let libTab = "all";
  const posterHTML = (m) => `
    <article class="poster is-in-grid">
      <div class="poster-media"><img src="${m.img}" alt="" loading="lazy" decoding="async" /></div><div class="poster-shade"></div>
      <button type="button" class="poster-open" data-action="play" data-id="${m.id}" aria-label="Open ${esc(m.title)}">
        <span class="poster-play">${ICON.play}</span>
        <span class="kicker text-paper/70">${m.code} · 60 min${state.completed.includes(m.id) ? ' · <span class="text-emerald-300">Completed</span>' : ""}</span>
        <span class="mt-2 block font-display font-semibold text-xl sm:text-2xl leading-tight tracking-tight">${esc(m.title)}</span>
        <span class="mt-2 block text-sm text-mute">${esc(m.focus)}</span>
      </button>
      <button type="button" class="save-btn" data-action="save" data-id="${m.id}" data-save-btn="${m.id}" aria-label="Save ${esc(m.title)}">${ICON.mark}</button>
    </article>`;
  function renderLibrary() {
    const grid = $("library-grid");
    if (!grid) return;
    document.querySelectorAll("[data-ltab]").forEach((b) => b.classList.toggle("is-on", b.dataset.ltab === libTab));
    const q = ($("library-search").value || "").trim().toLowerCase();
    const list = MODULES.filter((m) => (libTab !== "saved" || state.saved.includes(m.id)) && (!q || `${m.title} ${m.focus}`.toLowerCase().includes(q)));
    grid.innerHTML = list.length ? list.map(posterHTML).join("")
      : `<div class="col-span-full py-20 text-center border-y border-white/10"><div class="font-display text-2xl">No lectures to show</div><p class="text-sm text-mute mt-2">Save a lecture or clear your search.</p></div>`;
    grid.querySelectorAll(".poster").forEach((el, i) => { el.style.opacity = "0"; el.style.transform = "translateY(16px)"; el.style.transition = `opacity 700ms cubic-bezier(.16,1,.3,1) ${i * 60}ms, transform 700ms cubic-bezier(.16,1,.3,1) ${i * 60}ms`; requestAnimationFrame(() => requestAnimationFrame(() => { el.style.opacity = ""; el.style.transform = ""; })); });
    syncCounts();
  }

  // ---------------------------------------------------------------------
  // LECTURE STUDIO (preview player)
  // ---------------------------------------------------------------------
  let active = null, tab = "overview", playing = false, minute = 0, timer = null;
  function openStudio(id) {
    const m = MODULES.find((x) => x.id === id);
    if (!m) return;
    active = m; tab = "overview"; minute = 0; playing = false; clearInterval(timer);
    $("studio-img").src = m.img;
    $("studio-code").textContent = `${m.code} · 60 min`;
    $("studio-title").textContent = m.title;
    $("studio-scrubber").value = 0;
    $("studio-play-btn").textContent = "▶ Play preview";
    syncComplete(); updateTime(); renderStudioTab();
    closeLayer("vault-drawer");
    openLayer("studio-modal");
  }
  function closeStudio() { playing = false; clearInterval(timer); closeLayer("studio-modal"); }
  function togglePlay() {
    playing = !playing;
    $("studio-play-btn").textContent = playing ? "❚❚ Pause" : "▶ Play preview";
    clearInterval(timer);
    if (playing) timer = setInterval(() => { if (minute < 60) { minute++; $("studio-scrubber").value = minute; updateTime(); } else togglePlay(); }, 1000);
  }
  function updateTime() {
    $("studio-time").textContent = `${String(minute).padStart(2, "0")}:00 / 60:00`;
    let ch = CHAPTERS[0];
    CHAPTERS.forEach((c) => { if (minute >= c.min) ch = c; });
    $("studio-chapter").textContent = ch.label;
  }
  function syncComplete() {
    const done = state.completed.includes(active.id), b = $("studio-complete-btn");
    b.textContent = done ? "Completed ✓" : "Mark complete";
    b.classList.toggle("is-done", done);
  }
  function renderStudioTab() {
    document.querySelectorAll("[data-stab]").forEach((b) => b.classList.toggle("is-on", b.dataset.stab === tab));
    const box = $("studio-tab-content");
    if (tab === "overview") {
      box.innerHTML = `<p class="text-mute leading-relaxed"><span class="text-paper font-medium">Focus.</span> ${esc(active.focus)}</p>
        <ol class="mt-5 border-t border-white/10">${CHAPTERS.map((c) => `
          <li><button type="button" data-action="jump" data-min="${c.min}" class="w-full text-left py-3.5 border-b border-white/10 text-[15px] flex items-center gap-5 hover:text-accent transition">
            <span class="font-mono text-xs text-mute w-12">${String(c.min).padStart(2, "0")}:00</span><span>${c.label}</span></button></li>`).join("")}</ol>`;
    } else {
      const q = active.quiz;
      box.innerHTML = `<div class="p-5 rounded-xl bg-raised border border-white/10 text-[15px] leading-relaxed"><div class="kicker mb-2">Anonymised case</div>${esc(active.case)}</div>
        <div class="mt-6 space-y-2.5"><div class="font-medium">${esc(q.q)}</div>
          ${q.options.map((o, i) => `<button type="button" data-action="answer" data-idx="${i}" class="w-full text-left p-4 rounded-xl border border-white/10 hover:border-white/30 hover:bg-white/5 text-[15px] text-paper/90 transition"><span class="font-mono text-xs text-mute mr-3">${String.fromCharCode(65 + i)}</span>${esc(o)}</button>`).join("")}
        </div><div id="studio-feedback" class="hidden mt-4 p-4 rounded-xl text-sm leading-relaxed"></div>`;
    }
  }
  function answer(idx) {
    const ok = idx === active.quiz.correct, fb = $("studio-feedback");
    fb.className = "mt-4 p-4 rounded-xl text-sm leading-relaxed " + (ok ? "bg-emerald-500/10 border border-emerald-400/30 text-emerald-200" : "bg-raised border border-white/10 text-paper/90");
    fb.innerHTML = `<strong>${ok ? "Correct." : "Not quite."}</strong> ${esc(active.quiz.why)}`;
    if (ok && !state.answered.includes(active.id)) { state.answered.push(active.id); persist(); renderVault(); }
  }
  function toggleComplete() {
    if (state.completed.includes(active.id)) state.completed = state.completed.filter((x) => x !== active.id);
    else { state.completed.push(active.id); toast("Marked complete"); }
    persist(); syncComplete(); renderVault(); if ($("library-grid")) renderLibrary();
  }

  // ---------------------------------------------------------------------
  // REGISTRATION
  // ---------------------------------------------------------------------
  function switchReg(which) {
    $("reg-student").classList.toggle("hidden", which !== "student");
    $("reg-university").classList.toggle("hidden", which === "student");
    document.querySelectorAll("[data-regtab]").forEach((b) => b.classList.toggle("is-on", b.dataset.regtab === which));
  }

  // ---------------------------------------------------------------------
  // MOTION: header, reveal, hero
  // ---------------------------------------------------------------------
  const header = $("site-header");
  const onScroll = () => header && header.classList.toggle("is-solid", window.scrollY > 24 || !$("mobile-nav").classList.contains("hidden"));
  window.addEventListener("scroll", onScroll, { passive: true });

  function setupReveal() {
    const items = document.querySelectorAll("[data-reveal]");
    if (!("IntersectionObserver" in window)) { items.forEach((el) => el.classList.add("is-in")); return; }
    const io = new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach((el) => io.observe(el));
  }

  // ---------------------------------------------------------------------
  // EVENTS
  // ---------------------------------------------------------------------
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-action]");
    if (!t) { if (e.target.matches("[data-backdrop]")) { closeStudio(); closeLayer("reg-modal"); closeLayer("vault-drawer"); } return; }
    const id = Number(t.dataset.id);
    switch (t.dataset.action) {
      case "play": openStudio(id); break;
      case "save": toggleSave(id); break;
      case "vault": renderVault(); openLayer("vault-drawer"); break;
      case "close-vault": closeLayer("vault-drawer"); break;
      case "join": switchReg(t.dataset.tab || "student"); openLayer("reg-modal"); break;
      case "close-reg": closeLayer("reg-modal"); break;
      case "regtab": switchReg(t.dataset.regtab); break;
      case "copy-pitch":
        if (navigator.clipboard) navigator.clipboard.writeText($("pitch-text").innerText.trim()).then(() => toast("Message copied"), () => toast("Select the text to copy it"));
        break;
      case "close-studio": closeStudio(); break;
      case "toggle-play": togglePlay(); break;
      case "stab": tab = t.dataset.stab; renderStudioTab(); break;
      case "jump": minute = Number(t.dataset.min); $("studio-scrubber").value = minute; updateTime(); if (!playing) togglePlay(); break;
      case "answer": answer(Number(t.dataset.idx)); break;
      case "complete": toggleComplete(); break;
      case "ltab": libTab = t.dataset.ltab; renderLibrary(); break;
      case "rail": { const r = $("rail"); if (r) r.scrollBy({ left: Number(t.dataset.dir) * r.clientWidth * 0.8, behavior: "smooth" }); break; }
      case "menu": { const n = $("mobile-nav"); n.classList.toggle("hidden"); t.setAttribute("aria-expanded", String(!n.classList.contains("hidden"))); onScroll(); break; }
    }
  });
  document.addEventListener("input", (e) => {
    if (e.target.id === "studio-scrubber") { minute = Number(e.target.value); updateTime(); }
    if (e.target.id === "library-search") renderLibrary();
  });
  document.addEventListener("submit", (e) => {
    const form = e.target.closest("[data-reg-form]");
    if (!form) return;
    e.preventDefault(); form.reset(); closeLayer("reg-modal");
    toast("Thank you. We'll be in touch when registration opens.");
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeStudio(); closeLayer("reg-modal"); closeLayer("vault-drawer"); } });

  document.addEventListener("DOMContentLoaded", () => {
    syncCounts(); renderLibrary(); renderVault(); setupReveal(); onScroll();
    requestAnimationFrame(() => document.body.classList.add("is-loaded"));
  });
})();
