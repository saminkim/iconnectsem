// iConnectSEM — site script
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const readJSON = (id) => { try { return JSON.parse($(id).textContent); } catch (e) { return null; } };
  const DATA = readJSON("site-data") || { lectures: [] };
  const LECTURES = DATA.lectures;
  const byId = (id) => LECTURES.find((l) => l.id === id);
  const fmt = (s) => { s = Math.max(0, Math.floor(s)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60; return (h ? h + ":" + String(m).padStart(2, "0") : String(m).padStart(2, "0")) + ":" + String(x).padStart(2, "0"); };
  const ICON = {
    play: '<svg class="w-4 h-4 ml-0.5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    mark: '<svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linejoin="round" d="M6 4h12v17l-6-4-6 4V4z"/></svg>',
    img: '<svg class="ph-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.8"/><path d="m4 17 5-5 4 4 3-3 4 4"/></svg>'
  };

  // -------------------------------------------------------------------
  // STATE — kept in this browser until member accounts are added
  // -------------------------------------------------------------------
  const KEY = "iconnectsem_state_v3";
  let S = { saved: ["session-01"], completed: [], answered: [], progress: {} };
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s) S = Object.assign(S, s); } catch (e) {}
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
  const pct = (id) => { if (S.completed.includes(id)) return 100; const p = S.progress[id]; return p && p.d ? Math.min(100, Math.round((p.max / p.d) * 100)) : 0; };
  const inProgress = (id) => !S.completed.includes(id) && pct(id) > 0;

  function toast(msg) {
    const box = $("toast-container"); if (!box) return;
    const el = document.createElement("div");
    el.className = "px-5 py-3 rounded-full bg-ink text-white text-sm font-medium shadow-2xl transition-all duration-500 opacity-0 translate-y-2";
    el.textContent = msg; box.appendChild(el);
    requestAnimationFrame(() => el.classList.remove("opacity-0", "translate-y-2"));
    setTimeout(() => { el.classList.add("opacity-0", "translate-y-2"); setTimeout(() => el.remove(), 500); }, 2600);
  }

  // -------------------------------------------------------------------
  // CARDS, COUNTS AND PROGRESS
  // -------------------------------------------------------------------
  const ph = (desc, tag) => `<div class="ph" role="img" aria-label="${esc(desc)}">${ICON.img}<div class="ph-inner"><span class="ph-tag">${tag}</span><span class="ph-desc">${esc(desc)}</span></div></div>`;
  const cardHTML = (L) => `
    <article class="lcard group" data-lid="${L.id}">
      <div class="lcard-media">${L.yt ? `<img src="https://i.ytimg.com/vi/${L.yt}/hqdefault.jpg" alt="" loading="lazy" decoding="async" />` : ph(L.image_note, "Thumbnail placeholder")}
        <button type="button" class="absolute inset-0" data-action="play" data-id="${L.id}" aria-label="Open ${esc(L.title)}"></button>
        <span class="lcard-play pointer-events-none">${ICON.play}</span>
        <button type="button" class="save-btn" data-action="save" data-id="${L.id}" data-save-btn="${L.id}" aria-label="Save ${esc(L.title)}">${ICON.mark}</button>
        <div class="lcard-progress" data-progress="${L.id}"><span style="width:0%"></span></div>
      </div>
      <div class="pt-4">
        <div class="flex items-center gap-2 text-xs text-mute"><span class="font-semibold tracking-wider uppercase">${L.code}</span><span>·</span><span>${S.completed.includes(L.id) ? '<span class="text-[#1E7A46] font-semibold">Completed</span>' : pct(L.id) ? pct(L.id) + "% watched" : "60 min"}</span><span class="ml-auto">${L.status === "published" ? '<span class="badge bg-ink text-white">Watch now</span>' : '<span class="badge bg-accentSoft text-accent">Upcoming</span>'}</span></div>
        <h3 class="mt-2 font-display font-semibold text-xl tracking-tight leading-snug"><button type="button" data-action="play" data-id="${L.id}" class="text-left hover:text-accent transition">${esc(L.title)}</button></h3>
        <p class="mt-1.5 text-sm text-mute">${esc(L.focus)}</p>
      </div>
    </article>`;

  function syncUI() {
    $$("[data-vault-count]").forEach((el) => (el.textContent = S.saved.length));
    $$("[data-save-btn]").forEach((b) => { const on = S.saved.includes(b.dataset.saveBtn); b.classList.toggle("is-saved", on); b.setAttribute("aria-pressed", String(on)); });
    $$("[data-progress]").forEach((el) => { const p = pct(el.dataset.progress); el.firstElementChild.style.width = p + "%"; el.style.opacity = p ? "1" : "0"; });
    renderLibrary(); renderVault();
  }
  function toggleSave(id) {
    if (!byId(id)) return;
    if (S.saved.includes(id)) { S.saved = S.saved.filter((x) => x !== id); toast("Removed from My Vault"); }
    else { S.saved.push(id); toast("Saved to My Vault"); }
    persist(); syncUI(); syncTheatreButtons();
  }

  // Lectures page filter
  let lf = "all";
  function renderLibrary() {
    const grid = $("library-grid"); if (!grid) return;
    $$("[data-action=lfilter]").forEach((b) => b.classList.toggle("is-on", b.dataset.f === lf));
    const q = (($("library-search") || {}).value || "").trim().toLowerCase();
    let shown = 0;
    $$(".lcard", grid).forEach((card) => {
      const L = byId(card.dataset.lid); if (!L) { card.classList.add("hidden"); return; }
      const id = L.id;
      const ok = (lf === "all" || (lf === "saved" && S.saved.includes(id)) || (lf === "progress" && inProgress(id)) || (lf === "done" && S.completed.includes(id)))
        && (!q || (L.title + " " + L.focus + " " + (L.series || "")).toLowerCase().includes(q));
      card.classList.toggle("hidden", !ok); if (ok) shown++;
    });
    $$("[data-series-block]", grid).forEach((b) => b.classList.toggle("hidden", !b.querySelector(".lcard:not(.hidden)")));
    $("library-empty").classList.toggle("hidden", shown > 0);
  }

  // Vault page
  function renderVault() {
    if (!document.querySelector("[data-vgrid]")) return;
    const sets = {
      progress: LECTURES.filter((L) => inProgress(L.id)).sort((a, b) => ((S.progress[b.id] || {}).at || 0) - ((S.progress[a.id] || {}).at || 0)),
      saved: LECTURES.filter((L) => S.saved.includes(L.id)),
      done: LECTURES.filter((L) => S.completed.includes(L.id))
    };
    Object.entries(sets).forEach(([k, list]) => {
      document.querySelector(`[data-vgrid="${k}"]`).innerHTML = list.map(cardHTML).join("");
      document.querySelector(`[data-vempty="${k}"]`).classList.toggle("hidden", list.length > 0);
      document.querySelector(`[data-vcount="${k}"]`).textContent = list.length ? list.length + (list.length === 1 ? " lecture" : " lectures") : "";
    });
    const stat = (k, v) => { const el = document.querySelector(`[data-stat="${k}"]`); if (el) el.textContent = v; };
    stat("done", sets.done.length); stat("progress", sets.progress.length); stat("saved", sets.saved.length); stat("cases", S.answered.length);
    $$("[data-vgrid] [data-save-btn]").forEach((b) => b.classList.toggle("is-saved", S.saved.includes(b.dataset.saveBtn)));
    $$("[data-vgrid] [data-progress]").forEach((el) => { const p = pct(el.dataset.progress); el.firstElementChild.style.width = p + "%"; el.style.opacity = p ? "1" : "0"; });
  }

  // -------------------------------------------------------------------
  // LECTURE THEATRE — full-screen player with YouTube chapters
  // -------------------------------------------------------------------
  let T = { L: null, tab: "chapters", player: null, timer: null, lastChapter: -1 };
  let ytReady = null;
  function loadYT() {
    if (ytReady) return ytReady;
    ytReady = new Promise((res) => {
      if (window.YT && window.YT.Player) return res();
      window.onYouTubeIframeAPIReady = res;
      const s = document.createElement("script"); s.src = "https://www.youtube.com/iframe_api"; s.async = true; document.head.appendChild(s);
    });
    return ytReady;
  }
  function openTheatre(id, at, push) {
    const L = byId(id); if (!L) return;
    T.L = L; T.tab = "chapters"; T.lastChapter = -1;
    $("t-code").textContent = `${L.code} · 60 min`;
    $("t-title-bar").textContent = L.title;
    $("t-title").textContent = L.title;
    $("t-meta").textContent = [L.date_label, L.speakers].filter(Boolean).join(" · ");
    destroyPlayer();
    const host = $("yt-host"); host.innerHTML = '<div id="yt-frame" class="w-full h-full"></div>';
    $("t-placeholder").classList.toggle("hidden", !!L.yt);
    $("t-ph-msg").innerHTML = L.status === "published"
      ? "The recording will appear here shortly."
      : "Recording available after the live session.<br><span class='text-white/40'>" + esc(L.date_label) + "</span>";
    const resume = at != null ? at : (S.progress[id] && !S.completed.includes(id) ? Math.max(0, (S.progress[id].t || 0) - 3) : 0);
    if (L.yt) {
      loadYT().then(() => {
        T.player = new YT.Player("yt-frame", {
          host: "https://www.youtube-nocookie.com", videoId: L.yt, width: "100%", height: "100%",
          playerVars: { rel: 0, modestbranding: 1, playsinline: 1, start: Math.floor(resume), autoplay: 1 },
          events: { onReady: () => { T.timer = setInterval(tick, 1000); } }
        });
      });
    }
    renderPanel(); syncTheatreButtons(); updateBar();
    const el = $("theatre"); el.classList.add("is-open"); el.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    if (push !== false && location.hash !== "#" + id) history.pushState({ lecture: id }, "", "#" + id);
    setTimeout(() => $$("#theatre [data-action=close-theatre]")[0].focus({ preventScroll: true }), 80);
  }
  function destroyPlayer() { clearInterval(T.timer); T.timer = null; if (T.player && T.player.destroy) { try { T.player.destroy(); } catch (e) {} } T.player = null; }
  function closeTheatre(fromPop) {
    const el = $("theatre"); if (!el.classList.contains("is-open")) return;
    destroyPlayer(); el.classList.remove("is-open"); el.setAttribute("aria-hidden", "true");
    document.body.style.overflow = ""; syncUI();
    if (!fromPop && location.hash) history.pushState(null, "", location.pathname + location.search);
  }
  function tick() {
    const p = T.player; if (!p || !p.getCurrentTime) return;
    const t = p.getCurrentTime() || 0, d = p.getDuration() || 0, id = T.L.id;
    const rec = S.progress[id] || { t: 0, d: 0, max: 0 };
    rec.t = t; rec.d = d; rec.max = Math.max(rec.max || 0, t); rec.at = Date.now(); S.progress[id] = rec;
    if (d && rec.max / d >= 0.9 && !S.completed.includes(id)) { S.completed.push(id); toast("Lecture complete"); syncTheatreButtons(); }
    persist(); updateBar(); highlightChapter(t);
  }
  function updateBar() { const p = T.L ? pct(T.L.id) : 0; $("t-bar").style.width = p + "%"; $("t-pct").textContent = p + "%"; }
  function highlightChapter(t) {
    const ch = T.L.chapters; let idx = 0;
    ch.forEach((c, i) => { if (t >= c.t) idx = i; });
    if (idx === T.lastChapter) return; T.lastChapter = idx;
    $$("#t-panel .chapter").forEach((b, i) => b.classList.toggle("is-current", i === idx));
  }
  function seek(secs) {
    if (T.player && T.player.seekTo) { T.player.seekTo(secs, true); T.player.playVideo(); highlightChapter(secs); }
    else { T.lastChapter = -1; highlightChapter(secs); }
  }
  function renderPanel() {
    const L = T.L, box = $("t-panel");
    $$("#theatre [data-action=t-tab]").forEach((b) => b.classList.toggle("is-on", b.dataset.tab === T.tab));
    if (T.tab === "chapters") {
      box.innerHTML = (L.planned ? '<p class="px-3 pb-3 text-xs text-white/45">Planned structure. Exact timestamps are added from the YouTube description once the recording is published.</p>' : "") +
        L.chapters.map((c) => `<button type="button" class="chapter" data-action="seek" data-t="${c.t}"><span class="t">${fmt(c.t)}</span><span>${esc(c.label)}</span></button>`).join("");
      T.lastChapter = -1; highlightChapter(T.player && T.player.getCurrentTime ? T.player.getCurrentTime() : 0);
    } else if (T.tab === "case") {
      const q = L.quiz && L.quiz.q && L.quiz.options && L.quiz.options.length ? L.quiz : null;
      box.innerHTML = (L.case ? `<div class="p-4 rounded-xl bg-white/5 text-[14px] leading-relaxed text-white/85"><div class="text-[10px] font-bold tracking-[0.18em] uppercase text-white/45 mb-2">Anonymised case</div>${esc(L.case)}</div>` : "")
        + (q ? `<div class="mt-5 text-[14px] font-medium">${esc(q.q)}</div>
        <div class="mt-3 space-y-2">${q.options.map((o, i) => `<button type="button" data-action="answer" data-idx="${i}" class="w-full text-left p-3.5 rounded-xl border border-white/10 hover:border-white/30 hover:bg-white/5 text-[14px] text-white/85 transition"><span class="font-mono text-xs text-white/40 mr-3">${String.fromCharCode(65 + i)}</span>${esc(o)}</button>`).join("")}</div>
        <div id="t-feedback" class="hidden mt-4 p-4 rounded-xl text-sm leading-relaxed"></div>` : "")
        || '<p class="px-2 text-[14px] text-white/60">The case for this session will be added soon.</p>';
    } else {
      box.innerHTML = `<div class="px-2 space-y-5 text-[14px] text-white/80 leading-relaxed">
        <div><div class="text-[10px] font-bold tracking-[0.18em] uppercase text-white/45 mb-1">Focus</div>${esc(L.focus)}</div>
        <div><div class="text-[10px] font-bold tracking-[0.18em] uppercase text-white/45 mb-1">Faculty</div>${esc(L.speakers)}</div>
        <div><div class="text-[10px] font-bold tracking-[0.18em] uppercase text-white/45 mb-1">Series</div>${esc(L.series)}</div>
        <p class="text-white/45 text-xs">All clinical images are anonymised. Recordings are shared for education only.</p></div>`;
    }
  }
  function answer(i) {
    const q = T.L.quiz; if (!q) return;
    const ok = i === q.correct, fb = $("t-feedback");
    fb.className = "mt-4 p-4 rounded-xl text-sm leading-relaxed " + (ok ? "bg-emerald-500/15 text-emerald-200" : "bg-white/5 text-white/85");
    fb.innerHTML = `<strong>${ok ? "Correct." : "Not quite."}</strong> ${esc(q.why)}`;
    if (ok && !S.answered.includes(T.L.id)) { S.answered.push(T.L.id); persist(); }
  }
  function syncTheatreButtons() {
    if (!T.L) return;
    const saved = S.saved.includes(T.L.id), done = S.completed.includes(T.L.id);
    $("t-save").classList.toggle("is-on", saved); $("t-save").setAttribute("aria-pressed", String(saved));
    $("t-save").lastElementChild.textContent = saved ? "Saved" : "Save";
    $("t-complete").classList.toggle("is-on", done); $("t-complete").textContent = done ? "Completed ✓" : "Mark complete";
  }

  // -------------------------------------------------------------------
  // LIVE LECTURE UPDATES (YouTube links and chapters saved in /admin/)
  // -------------------------------------------------------------------
  function parseChapters(lines) {
    return lines.map((ln) => { const m = ln.match(/^\s*(?:(\d+):)?(\d{1,2}):(\d{2})\s*[-–—]?\s*(.+)$/); return m ? { t: (+(m[1] || 0)) * 3600 + (+m[2]) * 60 + (+m[3]), label: m[4].trim(), stamp: ln.trim().split(/\s+/)[0] } : null; }).filter(Boolean);
  }
  function latestLecture() {
    const pub = LECTURES.filter((L) => L.status === "published").sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")));
    return pub[0] || LECTURES[0];
  }
  function renderLatest() {
    const box = $("latest-lecture"); if (!box) return;
    const L = latestLecture(); if (!L) { const sec = $("latest-section"); if (sec) sec.classList.add("hidden"); return; }
    const media = L.yt ? `<img src="https://i.ytimg.com/vi/${L.yt}/maxresdefault.jpg" alt="" class="absolute inset-0 w-full h-full object-cover" />` : ph("Video thumbnail: the newest lecture recording.", "Latest video placeholder");
    box.innerHTML = `<div class="lg:col-span-8"><div class="lcard group"><div class="lcard-media rounded-2xl">${media}
        <button type="button" class="absolute inset-0" data-action="play" data-id="${L.id}" aria-label="Play ${esc(L.title)}"></button>
        <span class="lcard-play w-16 h-16 bottom-6 left-6 pointer-events-none">${ICON.play}</span>
        <div class="lcard-progress" data-progress="${L.id}"><span style="width:0%"></span></div></div></div></div>
      <div class="lg:col-span-4 flex flex-col">
        <div class="text-xs font-semibold tracking-wider uppercase text-mute">${L.code} · 60 min</div>
        <h3 class="mt-3 h3">${esc(L.title)}</h3>
        <p class="mt-2 text-sm text-mute">${esc(L.date_label)}<br/>${esc(L.speakers)}</p>
        <div class="mt-6 kicker">Chapters</div>
        <ol class="mt-2">${L.chapters.slice(0, 5).map((c) => `<li><button type="button" data-action="play" data-id="${L.id}" data-at="${c.t}" class="w-full text-left py-3 border-b border-ink/10 flex gap-5 hover:text-accent transition"><span class="font-mono text-xs text-accent w-12 pt-0.5">${esc(c.stamp)}</span><span class="text-[15px]">${esc(c.label)}</span></button></li>`).join("")}</ol>
        <button type="button" data-action="play" data-id="${L.id}" class="btn-dark mt-6 self-start">${ICON.play} Watch now</button></div>`;
  }
  const FORMAT = DATA.format_chapters || [];
  const seriesHTML = () => {
    const groups = new Map();
    LECTURES.forEach((L) => { const k = L.series || "Lectures"; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(L); });
    return [...groups].map(([name, list]) => `<section class="series-block" data-series-block><h2 class="h3 mb-8">${esc(name)}</h2>
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-12">${list.map(cardHTML).join("")}</div></section>`).join("");
  };
  function applyLecture(r) {
    let L = byId(r.id);
    if (r.status === "hidden") { if (L) LECTURES.splice(LECTURES.indexOf(L), 1); return; }
    if (!L) { L = { id: r.id, code: "", title: "", focus: "", series: "", speakers: "", date: "", date_label: "", status: "upcoming", image_note: "", case: "", quiz: null, yt: "", chapters: [], planned: true }; LECTURES.push(L); }
    ["code", "title", "focus", "series", "speakers", "date", "date_label", "status", "image_note", "case"].forEach((k) => { if (k in r && r[k] != null) L[k] = r[k]; });
    if ("quiz" in r) L.quiz = r.quiz;
    if ("youtube" in r) L.yt = r.youtube || "";
    const ch = parseChapters(Array.isArray(r.chapters) ? r.chapters : String(r.chapters || "").split("\n"));
    if (ch.length) { L.chapters = ch; L.planned = false; }
    else if (!L.chapters || !L.chapters.length) { L.chapters = parseChapters(FORMAT); L.planned = true; }
  }
  async function loadLiveLectures() {
    try {
      const res = await fetch("/api/lectures", { headers: { accept: "application/json" } });
      if (!res.ok) return;
      const rows = (await res.json()).lectures || [];
      if (!rows.length) return;
      rows.forEach(applyLecture);
      LECTURES.sort((a, b) => parseInt(a.id.split("-")[1], 10) - parseInt(b.id.split("-")[1], 10));
      const grid = $("library-grid"); if (grid) grid.innerHTML = seriesHTML();
      $$("[data-stat=total]").forEach((el) => (el.textContent = LECTURES.length));
      renderLatest(); syncUI();
      const m = location.hash.match(/^#(session-\d+)$/);
      if (m && byId(m[1]) && !$("theatre").classList.contains("is-open")) openTheatre(m[1], null, false);
    } catch (e) { /* keep the built-in lecture data */ }
  }

  // -------------------------------------------------------------------
  // REGISTRATION MODAL
  // -------------------------------------------------------------------
  let lastFocus = null;
  function openReg(which) {
    switchReg(which || "student");
    lastFocus = document.activeElement; $("reg-modal").classList.add("is-open"); document.body.style.overflow = "hidden";
    setTimeout(() => { const f = $("reg-modal").querySelector("input"); if (f) f.focus({ preventScroll: true }); }, 80);
  }
  function closeReg() { const m = $("reg-modal"); if (!m.classList.contains("is-open")) return; m.classList.remove("is-open"); document.body.style.overflow = ""; if (lastFocus) lastFocus.focus({ preventScroll: true }); }
  function switchReg(which) {
    $("reg-student").classList.toggle("hidden", which !== "student");
    $("reg-university").classList.toggle("hidden", which === "student");
    $$("[data-regtab]").forEach((b) => b.classList.toggle("is-on", b.dataset.regtab === which));
  }

  // -------------------------------------------------------------------
  // NETWORK: map and specialist web
  // -------------------------------------------------------------------
  const UNIS = readJSON("map-data") || [];
  const COURSE = { med: "Medicine", physio: "Physiotherapy", sport: "Sport and exercise science", rehab: "Sport rehabilitation" };
  let mapF = "all";
  function filterMap(f) {
    mapF = f;
    $$("[data-action=mapf]").forEach((b) => b.classList.toggle("is-on", b.dataset.f === f));
    let n = 0;
    $$(".map-dot").forEach((d) => { const ok = f === "all" || d.dataset.tags.split(" ").includes(f); d.classList.toggle("is-dim", !ok); if (ok) n++; });
    $$("#uni-list li").forEach((li) => li.classList.toggle("hidden", !(f === "all" || li.dataset.tags.split(" ").includes(f))));
    const c = $("map-count"); if (c) { c.textContent = n; $("map-count-label").textContent = f === "all" ? "universities shown" : "universities with " + ({ rep: "an iConnectSEM representative" }[f] || COURSE[f].toLowerCase()); }
  }
  function selectUni(i) {
    const u = UNIS[i]; if (!u) return;
    $$(".map-dot").forEach((d) => d.classList.toggle("is-sel", Number(d.dataset.i) === i));
    const tags = Object.keys(COURSE).filter((k) => u[k]).map((k) => `<span class="badge bg-white border border-ink/10">${COURSE[k]}</span>`).join(" ");
    $("map-card").innerHTML = `<div class="kicker">${esc(u.city)}</div><h3 class="mt-2 font-display font-semibold text-2xl tracking-tight">${esc(u.name)}</h3>
      <div class="mt-4 flex flex-wrap gap-2">${tags}</div>
      ${u.rep ? `<div class="mt-6 pt-5 border-t border-ink/10 flex items-center gap-3"><span class="w-2.5 h-2.5 rounded-full bg-accent"></span><span class="text-sm">iConnectSEM representative: <strong>${esc(u.rep)}</strong></span></div>`
        : `<div class="mt-6 pt-5 border-t border-ink/10"><p class="text-sm text-mute">Not yet part of the network.</p><button type="button" data-action="join" data-tab="university" class="btn-dark btn-sm mt-4">Represent this university</button></div>`}`;
  }
  function setupMap() {
    const svg = $("uk-map"); if (!svg) return;
    const tip = $("map-tip");
    const show = (d) => { const u = UNIS[Number(d.dataset.i)], r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
      tip.textContent = u.name; tip.style.left = ((u.x / vb.width) * r.width) + "px"; tip.style.top = ((u.y / vb.height) * r.height) + "px"; tip.classList.remove("hidden"); };
    svg.addEventListener("mouseover", (ev) => { const d = ev.target.closest(".map-dot"); if (d) { show(d); d.setAttribute("r", d.dataset.tags.includes("rep") ? 8 : 6.5); } });
    svg.addEventListener("mouseout", (ev) => { const d = ev.target.closest(".map-dot"); if (d) { tip.classList.add("hidden"); d.setAttribute("r", d.dataset.tags.includes("rep") ? 6 : 4.2); } });
    svg.addEventListener("click", (ev) => { const d = ev.target.closest(".map-dot"); if (d) selectUni(Number(d.dataset.i)); });
    svg.addEventListener("keydown", (ev) => { const d = ev.target.closest(".map-dot"); if (d && (ev.key === "Enter" || ev.key === " ")) { ev.preventDefault(); selectUni(Number(d.dataset.i)); } });
    filterMap("all");
  }
  // Specialist web: draggable, spring-linked nodes with a connections panel
  function setupWeb() {
    const svg = $("web"), data = readJSON("web-data"); if (!svg || !data) return;
    const N = data.nodes.map((n, i) => Object.assign({}, n, { i, x0: n.x, y0: n.y, vx: 0, vy: 0, el: svg.querySelector(`.web-node[data-n="${i}"]`) }));
    const E = data.edges.map(([a, b, cross]) => ({ a, b, cross, rest: Math.hypot(N[a].x - N[b].x, N[a].y - N[b].y),
      el: svg.querySelector(`.web-edge[data-a="${a}"][data-b="${b}"]`) }));
    const adj = N.map(() => []);
    E.forEach((e) => { adj[e.a].push(e.b); adj[e.b].push(e.a); });
    const kind = (n) => n.lvl === 0 ? "Network hub" : n.lvl === 1 ? "Discipline" : "Specialist role";
    let drag = null, selected = null, raf = null, moved = false;

    function draw() {
      N.forEach((n) => n.el.setAttribute("transform", `translate(${n.x.toFixed(1)},${n.y.toFixed(1)})`));
      E.forEach((e) => {
        const A = N[e.a], B = N[e.b];
        e.el.setAttribute("d", e.cross
          ? `M${A.x.toFixed(1)},${A.y.toFixed(1)} Q${((A.x + B.x) * 0.22).toFixed(1)},${((A.y + B.y) * 0.22).toFixed(1)} ${B.x.toFixed(1)},${B.y.toFixed(1)}`
          : `M${A.x.toFixed(1)},${A.y.toFixed(1)} L${B.x.toFixed(1)},${B.y.toFixed(1)}`);
      });
    }
    function step() {
      let energy = 0;
      N.forEach((n) => { n.fx = (n.x0 - n.x) * 0.012; n.fy = (n.y0 - n.y) * 0.012; });           // gentle pull home
      E.forEach((e) => {                                                                          // springs along links
        const A = N[e.a], B = N[e.b], dx = B.x - A.x, dy = B.y - A.y, d = Math.hypot(dx, dy) || 1;
        const f = (d - e.rest) * (e.cross ? 0.004 : 0.03), ux = dx / d, uy = dy / d;
        A.fx += f * ux; A.fy += f * uy; B.fx -= f * ux; B.fy -= f * uy;
      });
      for (let i = 0; i < N.length; i++) for (let j = i + 1; j < N.length; j++) {                // keep points apart
        const A = N[i], B = N[j], dx = B.x - A.x, dy = B.y - A.y, d2 = dx * dx + dy * dy;
        if (d2 < 6400 && d2 > 0.01) { const d = Math.sqrt(d2), f = (80 - d) * 0.02, ux = dx / d, uy = dy / d; A.fx -= f * ux; A.fy -= f * uy; B.fx += f * ux; B.fy += f * uy; }
      }
      N.forEach((n) => {
        if (drag && drag.n === n) return;
        n.vx = (n.vx + n.fx) * 0.82; n.vy = (n.vy + n.fy) * 0.82;
        n.x += n.vx; n.y += n.vy; energy += Math.abs(n.vx) + Math.abs(n.vy);
      });
      draw();
      raf = (drag || energy > 0.05) ? requestAnimationFrame(step) : null;
    }
    const kick = () => { if (!raf) raf = requestAnimationFrame(step); };
    const toSvg = (ev) => { const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY; return pt.matrixTransform(svg.getScreenCTM().inverse()); };

    function highlight(i) {
      if (i == null) { svg.classList.remove("is-focus"); $$(".is-hot", svg).forEach((x) => x.classList.remove("is-hot")); return; }
      const nb = new Set([i, ...adj[i]]);
      E.forEach((e) => e.el.classList.toggle("is-hot", e.a === i || e.b === i));
      N.forEach((n) => n.el.classList.toggle("is-hot", nb.has(n.i)));
      svg.classList.add("is-focus");
    }
    function select(i) {
      selected = i; highlight(i);
      const card = $("web-card");
      if (i == null) { card.innerHTML = '<div class="kicker">Explore the web</div><p class="mt-3 text-mute leading-relaxed">Drag any point to see how the team pulls together. Click a discipline or role to list its connections, then click a connection to follow it.</p>'; return; }
      const n = N[i], links = adj[i].map((j) => N[j]).sort((a, b) => a.lvl - b.lvl || a.name.localeCompare(b.name));
      card.innerHTML = `<div class="kicker">${kind(n)}${n.lvl === 2 ? " · " + esc(n.group) : ""}</div>
        <h3 class="mt-2 font-display font-semibold text-2xl tracking-tight">${esc(n.name)}</h3>
        ${n.lvl === 2 ? '<p class="mt-2 text-sm text-mute">Faculty member to be confirmed.</p>' : ""}
        <div class="mt-6 kicker">${links.length} connection${links.length === 1 ? "" : "s"}</div>
        <div class="mt-3 flex flex-wrap gap-2">${links.map((m) => `<button type="button" class="chip" data-action="web-go" data-n="${m.i}">${esc(m.name)}</button>`).join("")}</div>`;
    }

    svg.addEventListener("pointerdown", (ev) => {
      const g = ev.target.closest(".web-node"); if (!g) return;
      const n = N[+g.dataset.n], p = toSvg(ev);
      drag = { n, dx: n.x - p.x, dy: n.y - p.y, sx: ev.clientX, sy: ev.clientY }; moved = false;
      g.setPointerCapture(ev.pointerId); svg.classList.add("is-dragging"); highlight(n.i); kick();
    });
    svg.addEventListener("pointermove", (ev) => {
      if (!drag) { const g = ev.target.closest(".web-node"); if (selected == null) highlight(g ? +g.dataset.n : null); return; }
      if (Math.abs(ev.clientX - drag.sx) + Math.abs(ev.clientY - drag.sy) > 4) moved = true;
      const p = toSvg(ev); drag.n.x = Math.max(-460, Math.min(460, p.x + drag.dx)); drag.n.y = Math.max(-390, Math.min(390, p.y + drag.dy)); drag.n.vx = drag.n.vy = 0; kick();
    });
    const end = () => {
      if (!drag) return;
      const n = drag.n; drag = null; svg.classList.remove("is-dragging");
      if (!moved) select(selected === n.i ? null : n.i); else highlight(selected);
      kick();
    };
    svg.addEventListener("pointerup", end); svg.addEventListener("pointercancel", end);
    svg.addEventListener("pointerleave", () => { if (!drag && selected == null) highlight(null); });
    svg.addEventListener("click", (ev) => { if (!ev.target.closest(".web-node") && !moved) select(null); });
    svg.addEventListener("keydown", (ev) => { const g = ev.target.closest(".web-node"); if (g && (ev.key === "Enter" || ev.key === " ")) { ev.preventDefault(); select(+g.dataset.n); } });
    document.addEventListener("click", (ev) => {
      const go = ev.target.closest("[data-action=web-go]"); if (go) { const i = +go.dataset.n; select(i); N[i].vx += (Math.random() - 0.5) * 8; N[i].vy += (Math.random() - 0.5) * 8; kick(); }
      if (ev.target.closest("[data-action=web-reset]")) { N.forEach((n) => { n.vx += (n.x0 - n.x) * 0.15; n.vy += (n.y0 - n.y) * 0.15; }); select(null); kick(); }
    });
    draw();
  }

  // -------------------------------------------------------------------
  // PAGE TRANSITIONS (preview switcher + slide direction)
  // -------------------------------------------------------------------
  const ORDER = ["/", "/lectures/", "/conference/", "/network/", "/vault/"];
  function setVT(v) {
    document.documentElement.dataset.vt = v;
    try { localStorage.setItem("iconnectsem_vt", v); } catch (e) {}
    $$("[data-action=vt]").forEach((b) => b.classList.toggle("is-on", b.dataset.vt === v));
  }
  document.addEventListener("click", (ev) => {
    const a = ev.target.closest("a[href^='/']"); if (!a || ev.metaKey || ev.ctrlKey) return;
    const from = ORDER.indexOf(location.pathname), to = ORDER.indexOf(new URL(a.href).pathname);
    const dir = to >= 0 && from >= 0 && to < from ? "back" : "fwd";
    document.documentElement.dataset.dir = dir;
    try { sessionStorage.setItem("iconnectsem_dir", dir); } catch (e) {}
  }, true);

  // -------------------------------------------------------------------
  // MOTION AND LAYOUT
  // -------------------------------------------------------------------
  const header = $("site-header");
  const onScroll = () => header && header.classList.toggle("is-solid", window.scrollY > 16 || !$("mobile-nav").classList.contains("hidden"));
  window.addEventListener("scroll", onScroll, { passive: true });
  function setupReveal() {
    const items = $$("[data-reveal]");
    if (!("IntersectionObserver" in window)) { items.forEach((el) => el.classList.add("is-in")); return; }
    const io = new IntersectionObserver((es) => es.forEach((x) => { if (x.isIntersecting) { x.target.classList.add("is-in"); io.unobserve(x.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
    items.forEach((el) => io.observe(el));
  }

  // -------------------------------------------------------------------
  // EVENTS
  // -------------------------------------------------------------------
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-action]");
    if (!t) { if (e.target.matches("[data-backdrop]")) closeReg(); return; }
    const id = t.dataset.id;
    switch (t.dataset.action) {
      case "play": openTheatre(id, t.dataset.at != null ? Number(t.dataset.at) : null); break;
      case "save": e.stopPropagation(); toggleSave(id); break;
      case "close-theatre": closeTheatre(); break;
      case "t-tab": T.tab = t.dataset.tab; renderPanel(); break;
      case "seek": seek(Number(t.dataset.t)); break;
      case "answer": answer(Number(t.dataset.idx)); break;
      case "t-save": toggleSave(T.L.id); break;
      case "t-complete":
        if (S.completed.includes(T.L.id)) S.completed = S.completed.filter((x) => x !== T.L.id); else { S.completed.push(T.L.id); toast("Marked complete"); }
        persist(); syncTheatreButtons(); updateBar(); break;
      case "join": openReg(t.dataset.tab); break;
      case "close-reg": closeReg(); break;
      case "regtab": switchReg(t.dataset.regtab); break;
      case "copy-pitch": if (navigator.clipboard) navigator.clipboard.writeText($("pitch-text").innerText.trim()).then(() => toast("Message copied"), () => toast("Select the text to copy it")); break;
      case "lfilter": lf = t.dataset.f; renderLibrary(); break;
      case "stream": $$("[data-action=stream]").forEach((b) => b.classList.toggle("is-on", b === t)); $$("#programme-list > li").forEach((li) => li.classList.toggle("hidden", !(t.dataset.s === "all" || li.dataset.stream === t.dataset.s))); break;
      case "mapf": filterMap(t.dataset.f); break;
      case "rail": { const r = $("rail"); if (r) r.scrollBy({ left: Number(t.dataset.dir) * r.clientWidth * 0.8, behavior: "smooth" }); break; }
      case "vt": setVT(t.dataset.vt); toast("Now move between Lectures, Conference and Network"); break;
      case "vt-hide": $("vt-switcher").remove(); break;
      case "menu": { const n = $("mobile-nav"); n.classList.toggle("hidden"); t.setAttribute("aria-expanded", String(!n.classList.contains("hidden"))); onScroll(); break; }
    }
  });
  document.addEventListener("input", (e) => { if (e.target.id === "library-search") renderLibrary(); });
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("[data-reg-form]"); if (!form) return;
    e.preventDefault();
    const btn = form.querySelector("[type=submit]"); btn.disabled = true; btn.classList.add("opacity-60");
    const fd = new FormData(form);
    const body = { kind: form.dataset.kind, name: fd.get("name"), email: fd.get("email"), org: fd.get("org"), role: fd.get("role"), consent: fd.get("consent") === "on", website: fd.get("website") };
    try {
      const res = await fetch("/api/register", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || "Registration is temporarily unavailable. Please try again later.");
      form.reset(); closeReg(); toast("Thank you. You're on the list and we'll be in touch.");
    } catch (err) { toast(err.message); }
    finally { btn.disabled = false; btn.classList.remove("opacity-60"); }
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { if ($("theatre").classList.contains("is-open")) closeTheatre(); else closeReg(); } });
  window.addEventListener("popstate", () => { const id = location.hash.slice(1); if (byId(id)) openTheatre(id, null, false); else closeTheatre(true); });

  document.addEventListener("DOMContentLoaded", () => {
    setVT(document.documentElement.dataset.vt || "morph");
    $$("[data-action=stream][data-s=all]").forEach((b) => b.classList.add("is-on"));
    syncUI(); setupReveal(); setupMap(); setupWeb(); onScroll(); loadLiveLectures();
    const id = location.hash.slice(1); if (byId(id)) openTheatre(id, null, false);
    try { sessionStorage.removeItem("iconnectsem_dir"); } catch (e) {}
  });
})();
