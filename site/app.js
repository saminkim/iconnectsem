// iConnectSEM — shared site script
(function () {
  "use strict";

  // ---------------------------------------------------------------------
  // DATA
  // ---------------------------------------------------------------------
  const MODULES = [
    {
      id: 1, code: "Session 01", title: "Shoulder Overuse Injuries — Part I",
      focus: "Rotator cuff pathology, impingement and tendinopathy.",
      caseVignette: "A 24-year-old university swimmer presents with anterolateral shoulder pain during the catch phase. Dynamic ultrasound shows subacromial bursal bunching on abduction with partial-thickness supraspinatus tendinopathy.",
      quiz: {
        question: "What is a key advantage of ultrasound over static MRI when assessing suspected subacromial impingement?",
        options: ["Real-time dynamic assessment during active elevation, with side-to-side comparison", "Better assessment of deep bone marrow oedema", "It removes the need for clinical examination"],
        correct: 0,
        explanation: "Ultrasound shows tendon gliding and impingement in real time and allows immediate comparison with the asymptomatic side."
      }
    },
    {
      id: 2, code: "Session 02", title: "Shoulder Overuse Injuries — Part II",
      focus: "Instability, labral pathology and the overhead athlete.",
      caseVignette: "A 20-year-old fast bowler reports deep posterior shoulder pain in late cocking. MRI shows posterosuperior labral fraying and greater tuberosity cystic change, consistent with internal impingement.",
      quiz: {
        question: "In which position does posterosuperior internal impingement typically occur?",
        options: ["Adduction and internal rotation", "Abduction and maximal external rotation (late cocking)", "Neutral extension"],
        correct: 1,
        explanation: "In abduction and maximal external rotation, the articular surface of the cuff contacts the posterosuperior glenoid labrum."
      }
    },
    {
      id: 3, code: "Session 03", title: "Elbow Overuse Injuries",
      focus: "Tendinopathy, ligament injuries and nerve entrapment.",
      caseVignette: "A 28-year-old club tennis player has lateral elbow pain aggravated by backhand strokes. Ultrasound shows hypoechoic thickening and neovascularity of the common extensor origin.",
      quiz: {
        question: "Which tendon origin is most commonly involved in lateral elbow tendinopathy?",
        options: ["Extensor carpi radialis brevis (ECRB)", "Flexor carpi ulnaris", "Pronator teres"],
        correct: 0,
        explanation: "The deep origin of extensor carpi radialis brevis is the structure primarily affected."
      }
    },
    {
      id: 4, code: "Session 04", title: "Wrist and Hand Overuse Injuries",
      focus: "TFCC, carpal instability and tendon pathology.",
      caseVignette: "A 25-year-old hockey player reports ulnar-sided wrist clicking. Dynamic ultrasound during supination and ulnar deviation shows extensor carpi ulnaris (ECU) subluxation.",
      quiz: {
        question: "Why is clinical correlation essential when interpreting wrist MRI in athletes?",
        options: ["MRI cannot show ligaments", "TFCC perforations and small ganglia are common incidental findings", "Ultrasound is never indicated at the wrist"],
        correct: 1,
        explanation: "Incidental TFCC changes and small ganglia are common in asymptomatic athletes, so imaging must be matched to localising clinical signs."
      }
    },
    {
      id: 5, code: "Session 05", title: "Knee Overuse Injuries",
      focus: "Patellofemoral pathology, tendinopathy and bone stress.",
      caseVignette: "A 21-year-old distance runner develops progressive medial proximal tibial pain with focal bony tenderness. MRI shows a high-grade posteromedial tibial bone stress injury.",
      quiz: {
        question: "Which imaging modality is the reference standard for early bone stress injury?",
        options: ["Plain radiograph", "MRI with fluid-sensitive sequences", "Diagnostic ultrasound"],
        correct: 1,
        explanation: "MRI shows periosteal and marrow oedema weeks before radiographs show cortical change."
      }
    },
    {
      id: 6, code: "Session 06", title: "Thigh and Groin Overuse Injuries",
      focus: "Muscle injuries, adductor pathology and athletic groin pain.",
      caseVignette: "A 23-year-old footballer has medial groin pain on kicking. There is adductor tenderness and pain on resisted adduction; MRI confirms an adductor injury.",
      quiz: {
        question: "Under the Doha agreement, how is adductor-related groin pain defined clinically?",
        options: ["Adductor tenderness and pain on resisted adduction testing", "Pain only on passive hip flexion and internal rotation", "Isolated tenderness over the pubic symphysis"],
        correct: 0,
        explanation: "Adductor-related groin pain requires both adductor tenderness and pain on resisted adduction."
      }
    }
  ];

  const CHAPTERS = [
    { min: 0, label: "Introduction and learning objectives" },
    { min: 5, label: "Anatomy and biomechanics" },
    { min: 15, label: "Clinical presentation and examination" },
    { min: 25, label: "Imaging findings and interpretation" },
    { min: 35, label: "Management, rehabilitation and return to play" },
    { min: 45, label: "Interactive clinical and imaging cases" },
    { min: 55, label: "Questions and key learning points" }
  ];

  // ---------------------------------------------------------------------
  // STATE
  // ---------------------------------------------------------------------
  const KEY = "iconnectsem_state_v2";
  let state = { saved: [1], completed: [], answered: [] };
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s) state = Object.assign(state, s);
  } catch (e) {}
  function persist() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  // ---------------------------------------------------------------------
  // TOAST
  // ---------------------------------------------------------------------
  function toast(msg) {
    const box = $("toast-container");
    if (!box) return;
    const el = document.createElement("div");
    el.className = "pointer-events-auto px-4 py-3 rounded-2xl bg-brandNavy text-white text-sm font-medium shadow-soft-lg transition-all duration-300";
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => { el.style.opacity = "0"; el.style.transform = "translateY(6px)"; setTimeout(() => el.remove(), 300); }, 2800);
  }

  // ---------------------------------------------------------------------
  // MODAL HELPERS
  // ---------------------------------------------------------------------
  function openLayer(id) { $(id).classList.remove("hidden"); document.body.style.overflow = "hidden"; }
  function closeLayer(id) { $(id).classList.add("hidden"); document.body.style.overflow = ""; }

  // ---------------------------------------------------------------------
  // VAULT
  // ---------------------------------------------------------------------
  function syncCounts() {
    document.querySelectorAll("[data-vault-count]").forEach((el) => (el.textContent = state.saved.length));
    document.querySelectorAll("[data-save-btn]").forEach((btn) => {
      const id = Number(btn.dataset.saveBtn);
      const saved = state.saved.includes(id);
      btn.textContent = saved ? "Saved ✓" : "Save";
      btn.setAttribute("aria-pressed", saved ? "true" : "false");
      btn.classList.toggle("is-saved", saved);
    });
  }

  function toggleSave(id) {
    const mod = MODULES.find((m) => m.id === id);
    if (!mod) return;
    if (state.saved.includes(id)) {
      state.saved = state.saved.filter((x) => x !== id);
      toast("Removed from your Vault.");
    } else {
      state.saved.push(id);
      toast("Saved to your Vault.");
    }
    persist();
    syncCounts();
    renderVault();
    if ($("library-grid")) renderLibrary();
  }

  function renderVault() {
    const list = $("vault-list");
    if (!list) return;
    const done = state.completed.length;
    $("vault-completed-text").textContent = `${done} of ${MODULES.length}`;
    $("vault-completed-bar").style.width = `${Math.round((done / MODULES.length) * 100)}%`;
    $("vault-cases").textContent = `${state.answered.length} of ${MODULES.length}`;
    const saved = MODULES.filter((m) => state.saved.includes(m.id));
    if (!saved.length) {
      list.innerHTML = `<p class="p-5 rounded-2xl bg-canvas border border-skyline/70 text-sm text-muted text-center">No saved lectures yet.</p>`;
      return;
    }
    list.innerHTML = saved.map((m) => `
      <div class="p-4 rounded-2xl bg-white border border-skyline/80 flex items-center justify-between gap-3">
        <div class="min-w-0">
          <div class="text-[11px] font-semibold uppercase tracking-wider text-cornflower">${m.code}</div>
          <div class="font-serif text-base text-ink truncate">${esc(m.title)}</div>
        </div>
        <div class="flex items-center gap-1.5 shrink-0">
          <button type="button" data-action="play" data-id="${m.id}" class="px-3 py-1.5 rounded-full bg-brandNavy text-white text-xs font-semibold hover:bg-cornflowerHover transition">Open</button>
          <button type="button" data-action="save" data-id="${m.id}" class="w-8 h-8 rounded-full bg-mist text-steel text-xs hover:bg-powder transition" aria-label="Remove ${esc(m.title)}">✕</button>
        </div>
      </div>`).join("");
  }

  // ---------------------------------------------------------------------
  // LECTURE LIBRARY (lectures page)
  // ---------------------------------------------------------------------
  let libTab = "all";
  function renderLibrary() {
    const grid = $("library-grid");
    if (!grid) return;
    document.querySelectorAll("[data-ltab]").forEach((b) => {
      const on = b.dataset.ltab === libTab;
      b.classList.toggle("bg-white", on);
      b.classList.toggle("text-ink", on);
      b.classList.toggle("shadow-soft", on);
      b.classList.toggle("text-steel", !on);
    });
    const q = ($("library-search").value || "").trim().toLowerCase();
    const list = MODULES.filter((m) => {
      if (libTab === "saved" && !state.saved.includes(m.id)) return false;
      if (q && !`${m.title} ${m.focus}`.toLowerCase().includes(q)) return false;
      return true;
    });
    if (!list.length) {
      grid.innerHTML = `<div class="col-span-full py-14 text-center rounded-3xl bg-white border border-skyline/80">
        <div class="font-serif text-xl text-ink">No lectures to show</div>
        <p class="text-sm text-muted mt-1">Save a lecture or clear your search.</p></div>`;
      return;
    }
    grid.innerHTML = list.map((m) => {
      const done = state.completed.includes(m.id);
      return `
      <article class="p-7 rounded-3xl bg-white border border-skyline/80 shadow-soft hover:shadow-soft-lg transition flex flex-col justify-between gap-6">
        <div class="space-y-3">
          <div class="flex items-center justify-between text-xs">
            <span class="font-semibold uppercase tracking-[0.16em] text-cornflower">${m.code}</span>
            <span class="text-muted">${done ? '<span class="text-emerald-700 font-semibold mr-2">Completed</span>' : ""}60 min</span>
          </div>
          <h3 class="font-serif text-2xl text-ink leading-snug">${esc(m.title)}</h3>
          <p class="text-sm text-steel leading-relaxed">${esc(m.focus)}</p>
        </div>
        <div class="flex items-center gap-2.5">
          <button type="button" data-action="play" data-id="${m.id}" class="flex-1 py-2.5 rounded-full bg-brandNavy hover:bg-cornflowerHover text-white text-sm font-semibold transition">Open lecture</button>
          <button type="button" data-action="save" data-id="${m.id}" data-save-btn="${m.id}" class="save-btn py-2.5 px-4 rounded-full border border-skyline bg-white text-steel hover:bg-mist text-sm font-semibold transition">Save</button>
        </div>
      </article>`;
    }).join("");
    syncCounts();
  }

  // ---------------------------------------------------------------------
  // LECTURE STUDIO
  // ---------------------------------------------------------------------
  let active = null, tab = "overview", playing = false, minute = 0, timer = null;

  function openStudio(id) {
    const m = MODULES.find((x) => x.id === id);
    if (!m) return;
    active = m; tab = "overview"; minute = 0; playing = false; clearInterval(timer);
    $("studio-code").textContent = `${m.code} · 60 min`;
    $("studio-title").textContent = m.title;
    $("studio-stage-title").textContent = m.title;
    $("studio-scrubber").value = 0;
    $("studio-play-btn").textContent = "▶ Play";
    syncComplete(); updateTime(); renderStudioTab();
    closeLayer("vault-drawer");
    openLayer("studio-modal");
  }
  function closeStudio() { playing = false; clearInterval(timer); closeLayer("studio-modal"); }
  function togglePlay() {
    playing = !playing;
    $("studio-play-btn").textContent = playing ? "❚❚ Pause" : "▶ Play";
    clearInterval(timer);
    if (playing) {
      timer = setInterval(() => {
        if (minute < 60) { minute++; $("studio-scrubber").value = minute; updateTime(); }
        else togglePlay();
      }, 1000);
    }
    updateTime();
  }
  function updateTime() {
    const mm = String(minute).padStart(2, "0");
    $("studio-time").textContent = `${mm}:00 / 60:00`;
    let ch = CHAPTERS[0];
    CHAPTERS.forEach((c) => { if (minute >= c.min) ch = c; });
    $("studio-chapter").textContent = ch.label;
  }
  function syncComplete() {
    const done = state.completed.includes(active.id);
    const b = $("studio-complete-btn");
    b.textContent = done ? "Completed ✓" : "Mark complete";
    b.classList.toggle("is-done", done);
  }
  function renderStudioTab() {
    document.querySelectorAll("[data-stab]").forEach((b) => {
      const on = b.dataset.stab === tab;
      b.classList.toggle("bg-brandNavy", on);
      b.classList.toggle("text-white", on);
      b.classList.toggle("bg-mist", !on);
      b.classList.toggle("text-steel", !on);
    });
    const box = $("studio-tab-content");
    if (tab === "overview") {
      box.innerHTML = `
        <p class="text-sm text-steel leading-relaxed"><span class="font-semibold text-ink">Focus:</span> ${esc(active.focus)}</p>
        <ol class="mt-4 divide-y divide-skyline/60 rounded-2xl border border-skyline/80 overflow-hidden">
          ${CHAPTERS.map((c) => `
            <li><button type="button" data-action="jump" data-min="${c.min}" class="w-full text-left px-4 py-3 bg-white hover:bg-mist text-sm text-ink flex items-center gap-4 transition">
              <span class="font-mono text-xs text-cornflower w-12 shrink-0">${String(c.min).padStart(2, "0")}:00</span><span>${c.label}</span></button></li>`).join("")}
        </ol>`;
    } else {
      const q = active.quiz;
      box.innerHTML = `
        <div class="p-5 rounded-2xl bg-mist border border-skyline/80 text-sm text-ink leading-relaxed">
          <div class="text-[11px] font-semibold uppercase tracking-wider text-cornflower mb-1.5">Anonymised case</div>${esc(active.caseVignette)}
        </div>
        <div class="mt-5 space-y-2.5">
          <div class="text-sm font-semibold text-ink">${esc(q.question)}</div>
          ${q.options.map((o, i) => `
            <button type="button" data-action="answer" data-idx="${i}" class="w-full text-left p-3.5 rounded-2xl bg-white hover:bg-mist border border-skyline text-sm text-steel transition">
              <span class="font-semibold text-brandNavy mr-2">${String.fromCharCode(65 + i)}.</span>${esc(o)}</button>`).join("")}
        </div>
        <div id="studio-feedback" class="hidden mt-4 p-4 rounded-2xl text-sm leading-relaxed"></div>`;
    }
  }
  function answer(idx) {
    const ok = idx === active.quiz.correct;
    const fb = $("studio-feedback");
    fb.className = "mt-4 p-4 rounded-2xl text-sm leading-relaxed " + (ok ? "bg-emerald-50 border border-emerald-200 text-emerald-900" : "bg-mist border border-skyline text-ink");
    fb.innerHTML = `<strong>${ok ? "Correct." : "Not quite."}</strong> ${esc(active.quiz.explanation)}`;
    if (ok && !state.answered.includes(active.id)) { state.answered.push(active.id); persist(); renderVault(); }
  }
  function toggleComplete() {
    if (state.completed.includes(active.id)) state.completed = state.completed.filter((x) => x !== active.id);
    else { state.completed.push(active.id); toast("Marked complete."); }
    persist(); syncComplete(); renderVault(); if ($("library-grid")) renderLibrary();
  }

  // ---------------------------------------------------------------------
  // REGISTRATION
  // ---------------------------------------------------------------------
  function openReg(which) { switchReg(which || "student"); openLayer("reg-modal"); }
  function switchReg(which) {
    const student = which === "student";
    $("reg-student").classList.toggle("hidden", !student);
    $("reg-university").classList.toggle("hidden", student);
    document.querySelectorAll("[data-regtab]").forEach((b) => {
      const on = b.dataset.regtab === which;
      b.classList.toggle("border-brandNavy", on);
      b.classList.toggle("text-ink", on);
      b.classList.toggle("border-transparent", !on);
      b.classList.toggle("text-muted", !on);
    });
  }
  function copyPitch() {
    const text = $("pitch-text").innerText.trim();
    const done = () => toast("Message copied.");
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => toast("Please select and copy the text."));
    else toast("Please select and copy the text.");
  }

  // ---------------------------------------------------------------------
  // EVENTS
  // ---------------------------------------------------------------------
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-action]");
    if (!t) {
      if (e.target.matches("[data-backdrop]")) { closeStudio(); closeLayer("reg-modal"); closeLayer("vault-drawer"); }
      return;
    }
    const a = t.dataset.action, id = Number(t.dataset.id);
    switch (a) {
      case "play": openStudio(id); break;
      case "save": toggleSave(id); break;
      case "vault": renderVault(); openLayer("vault-drawer"); break;
      case "close-vault": closeLayer("vault-drawer"); break;
      case "join": e.preventDefault(); openReg(t.dataset.tab); break;
      case "close-reg": closeLayer("reg-modal"); break;
      case "regtab": switchReg(t.dataset.regtab); break;
      case "copy-pitch": copyPitch(); break;
      case "close-studio": closeStudio(); break;
      case "toggle-play": togglePlay(); break;
      case "stab": tab = t.dataset.stab; renderStudioTab(); break;
      case "jump": minute = Number(t.dataset.min); $("studio-scrubber").value = minute; updateTime(); if (!playing) togglePlay(); break;
      case "answer": answer(Number(t.dataset.idx)); break;
      case "complete": toggleComplete(); break;
      case "ltab": libTab = t.dataset.ltab; renderLibrary(); break;
      case "menu": $("mobile-nav").classList.toggle("hidden"); break;
    }
  });

  document.addEventListener("input", (e) => {
    if (e.target.id === "studio-scrubber") { minute = Number(e.target.value); updateTime(); }
    if (e.target.id === "library-search") renderLibrary();
  });

  document.addEventListener("submit", (e) => {
    const form = e.target.closest("[data-reg-form]");
    if (!form) return;
    e.preventDefault();
    form.reset();
    closeLayer("reg-modal");
    toast("Thank you. We'll be in touch when registration opens.");
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { closeStudio(); closeLayer("reg-modal"); closeLayer("vault-drawer"); }
  });

  document.addEventListener("DOMContentLoaded", () => {
    syncCounts();
    renderLibrary();
    renderVault();
  });
})();
