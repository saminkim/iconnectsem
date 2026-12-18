// iConnectSEM admin area
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const toast = (msg) => {
    const el = document.createElement("div");
    el.className = "px-5 py-3 rounded-full bg-ink text-white text-sm font-medium shadow-2xl";
    el.textContent = msg; $("toast-container").appendChild(el); setTimeout(() => el.remove(), 2800);
  };
  async function api(path, opts = {}) {
    const res = await fetch(path, Object.assign({ credentials: "same-origin", headers: opts.body ? { "content-type": "application/json" } : {} }, opts));
    let data = {}; try { data = await res.json(); } catch (e) {}
    if (res.status === 401 && path !== "/api/admin/login") { show("login"); throw new Error("Not signed in."); }
    if (!res.ok) throw new Error(data.error || "Request failed.");
    return data;
  }
  function show(which) {
    $("login").classList.toggle("hidden", which !== "login");
    $("dash").classList.toggle("hidden", which !== "dash");
    $("sign-out").classList.toggle("hidden", which !== "dash");
    if (which === "login") setTimeout(() => $("pw").focus(), 50);
  }

  // ---- sign in / out -------------------------------------------------------
  $("login-form").addEventListener("submit", async (e) => {
    e.preventDefault(); $("login-msg").textContent = "";
    try { await api("/api/admin/login", { method: "POST", body: JSON.stringify({ password: $("pw").value }) }); $("pw").value = ""; start(); }
    catch (err) { $("login-msg").textContent = err.message; }
  });
  $("sign-out").addEventListener("click", async () => { await fetch("/api/admin/logout", { method: "POST" }); show("login"); });

  // ---- registrations ----------------------------------------------------------
  let REGS = [], f = "all";
  async function loadRegs() { REGS = (await api("/api/admin/registrations")).registrations; renderRegs(); }
  function visible() {
    const q = $("q").value.trim().toLowerCase();
    return REGS.filter((r) => (f === "all" || r.kind === f) && (!q || [r.name, r.email, r.org, r.role].join(" ").toLowerCase().includes(q)));
  }
  function renderRegs() {
    $("n-all").textContent = REGS.length;
    $("n-student").textContent = REGS.filter((r) => r.kind === "student").length;
    $("n-university").textContent = REGS.filter((r) => r.kind === "university").length;
    const list = visible();
    $("rows").innerHTML = list.map((r) => `<tr class="border-t border-ink/10 align-top">
      <td class="px-4 py-3 whitespace-nowrap text-mute">${esc(new Date(r.created_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }))}</td>
      <td class="px-4 py-3 font-medium">${esc(r.name)}</td>
      <td class="px-4 py-3"><a class="text-accent hover:underline" href="mailto:${esc(r.email)}">${esc(r.email)}</a></td>
      <td class="px-4 py-3">${esc(r.org)}</td>
      <td class="px-4 py-3">${esc(r.role)}${r.kind === "university" ? ' <span class="badge bg-accentSoft text-accent ml-1">University</span>' : ""}</td>
      <td class="px-4 py-3 text-right"><button type="button" data-del="${r.id}" class="text-xs text-mute hover:text-red-700">Delete</button></td></tr>`).join("");
    $("no-rows").classList.toggle("hidden", list.length > 0);
  }
  $$("[data-f]").forEach((b) => b.addEventListener("click", () => { f = b.dataset.f; $$("[data-f]").forEach((x) => x.classList.toggle("is-on", x === b)); renderRegs(); }));
  $("q").addEventListener("input", renderRegs);
  $("rows").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-del]"); if (!b) return;
    const r = REGS.find((x) => String(x.id) === b.dataset.del);
    if (!confirm(`Permanently delete the registration for ${r.name} (${r.email})? This cannot be undone.`)) return;
    try { await api("/api/admin/registrations?id=" + r.id, { method: "DELETE" }); REGS = REGS.filter((x) => x !== r); renderRegs(); toast("Registration deleted"); }
    catch (err) { toast(err.message); }
  });
  $("copy-emails").addEventListener("click", () => {
    const emails = [...new Set(visible().map((r) => r.email))].join("; ");
    navigator.clipboard.writeText(emails).then(() => toast(`Copied ${visible().length} email addresses`), () => toast("Copy failed"));
  });

  // ---- lectures -------------------------------------------------------------------
  // Built-in lectures come from /lectures.json; anything saved here overrides them or adds new ones.
  let LECT = [], BASE_IDS = new Set(), openId = null;
  const num = (id) => parseInt(String(id).split("-")[1], 10) || 0;
  const badge = (st) => st === "published" ? '<span class="badge bg-ink text-white">Published</span>'
    : st === "hidden" ? '<span class="badge bg-ink/10 text-mute">Hidden</span>' : '<span class="badge bg-accentSoft text-accent">Upcoming</span>';
  async function loadLectures() {
    const [base, saved] = await Promise.all([fetch("/lectures.json", { cache: "no-store" }).then((r) => r.json()), api("/api/admin/lectures")]);
    BASE_IDS = new Set(base.lectures.map((l) => l.id));
    const map = new Map(base.lectures.map((l) => [l.id, Object.assign({}, l, { builtIn: true })]));
    saved.lectures.forEach((o) => {
      const cur = map.get(o.id) || { id: o.id, builtIn: false };
      map.set(o.id, Object.assign(cur, o, { edited: true, builtIn: BASE_IDS.has(o.id) }));
    });
    LECT = [...map.values()].sort((a, b) => num(a.id) - num(b.id));
    renderLectures();
  }
  const thumb = (yt) => yt ? `<img src="https://i.ytimg.com/vi/${esc(yt)}/hqdefault.jpg" alt="" class="w-full h-full object-cover" />` : '<div class="w-full h-full flex items-center justify-center text-xs text-dim">No video yet</div>';
  const inp = (name, label, val, extra = "") => `<label class="field ${extra}"><span>${label}</span><input name="${name}" value="${esc(val)}" /></label>`;
  const area = (name, label, val, rows, extra = "", ph = "", mono = false) => `<label class="field ${extra}"><span>${label}</span><textarea name="${name}" rows="${rows}" placeholder="${esc(ph)}" class="w-full px-4 py-3 rounded-xl bg-white border border-ink/15 text-sm focus:outline-none focus:border-accent${mono ? " font-mono" : ""}">${esc(val)}</textarea></label>`;
  function lectureForm(L) {
    const q = L.quiz || { q: "", options: [], correct: 0, why: "" };
    const ytVal = L.youtube ? "https://youtu.be/" + L.youtube : "";
    const chapters = Array.isArray(L.chapters) ? L.chapters.join("\n") : (L.chapters || "");
    return `
    <details class="lecture rounded-2xl bg-white border border-ink/10 overflow-hidden" data-id="${L.id}" ${openId === L.id ? "open" : ""}>
      <summary class="flex items-center gap-4 px-5 py-4 cursor-pointer select-none hover:bg-ink/[0.02]">
        <span class="w-24 shrink-0 aspect-video rounded-md overflow-hidden bg-paper border border-ink/10">${thumb(L.youtube)}</span>
        <span class="min-w-0 flex-1"><span class="block text-xs font-semibold tracking-wider uppercase text-mute">${esc(L.code || "")}${L.series ? " · " + esc(L.series) : ""}</span>
          <span class="block font-display font-semibold text-lg leading-snug truncate">${esc(L.title || "New lecture")}</span></span>
        ${L.isNew ? '<span class="badge bg-[#F6EFE4] text-[#94601B]">Not saved yet</span>' : ""}${badge(L.status)}
      </summary>
      <form class="lecture-form grid sm:grid-cols-2 gap-4 px-5 pb-6 pt-2 border-t border-ink/10" data-id="${L.id}">
        ${inp("title", "Title", L.title, "sm:col-span-2")}
        ${inp("series", "Series (lectures are grouped by series on the site)", L.series)}
        ${inp("code", "Session label", L.code || "Session " + String(num(L.id)).padStart(2, "0"))}
        ${area("focus", "Short description", L.focus, 2, "sm:col-span-2")}
        ${inp("speakers", "Faculty", L.speakers)}
        <label class="field"><span>Status</span><select name="status">
          <option value="upcoming"${L.status !== "published" && L.status !== "hidden" ? " selected" : ""}>Upcoming</option>
          <option value="published"${L.status === "published" ? " selected" : ""}>Published</option>
          <option value="hidden"${L.status === "hidden" ? " selected" : ""}>Hidden (not on the site)</option></select></label>
        <label class="field"><span>Date</span><input name="date" type="date" value="${esc(L.date || "")}" /></label>
        ${inp("date_label", "Date label shown on the site", L.date_label)}
        <div class="sm:col-span-2 grid sm:grid-cols-[1fr_10rem] gap-4 items-end">
          ${inp("youtube", "YouTube link (Unlisted)", ytVal)}
          <div class="aspect-video rounded-xl overflow-hidden bg-paper border border-ink/10" data-thumb>${thumb(L.youtube)}</div>
        </div>
        ${area("chapters", "Chapters: paste the timestamp lines from the YouTube description, one per line", chapters, 6, "sm:col-span-2", "00:00 Introduction and learning objectives\n05:00 Anatomy and biomechanics", true)}
        ${inp("image_note", "Thumbnail placeholder description (shown until a video is added)", L.image_note, "sm:col-span-2")}
        <div class="sm:col-span-2 mt-2 kicker">Case and question</div>
        ${area("case", "Anonymised case", L.case, 3, "sm:col-span-2")}
        ${inp("quiz_q", "Question (leave blank for no question)", q.q, "sm:col-span-2")}
        ${area("quiz_options", "Answer options, one per line", (q.options || []).join("\n"), 3)}
        <div class="grid gap-4 content-start">
          <label class="field"><span>Correct answer</span><select name="quiz_correct" data-correct="${q.correct || 0}"></select></label>
        </div>
        ${area("quiz_why", "Explanation shown after answering", q.why, 2, "sm:col-span-2")}
        <div class="sm:col-span-2 flex flex-wrap items-center gap-3 pt-2">
          ${L.isNew ? '<button type="button" data-act="discard" class="btn btn-sm border border-ink/15 hover:bg-ink/5">Discard</button>'
            : !L.builtIn ? '<button type="button" data-act="delete" class="btn btn-sm border border-red-200 text-red-700 hover:bg-red-50">Delete lecture</button>'
            : L.edited ? '<button type="button" data-act="reset" class="btn btn-sm border border-ink/15 hover:bg-ink/5">Reset to original</button>' : ""}
          ${!L.isNew ? `<a href="/lectures/#${L.id}" target="_blank" rel="noopener" class="text-sm text-accent hover:underline">Open on site ↗</a>` : ""}
          <span class="ml-auto text-xs text-mute" data-msg>${L.updated_at ? "Saved " + esc(new Date(L.updated_at).toLocaleString("en-GB")) : ""}</span>
          <button class="btn-dark btn-sm" type="submit">${L.isNew ? "Save new lecture" : "Save lecture"}</button>
        </div>
      </form>
    </details>`;
  }
  function fillCorrect(form) {
    const sel = form.querySelector("[name=quiz_correct]");
    const opts = form.querySelector("[name=quiz_options]").value.split("\n").map((x) => x.trim()).filter(Boolean);
    const want = sel.options.length ? sel.value : sel.dataset.correct;
    sel.innerHTML = opts.length ? opts.map((o, i) => `<option value="${i}">${String.fromCharCode(65 + i)}. ${esc(o.slice(0, 60))}</option>`).join("") : '<option value="0">Add options first</option>';
    if (want != null && +want < opts.length) sel.value = String(want);
  }
  function renderLectures() {
    $("lecture-list").innerHTML = LECT.map(lectureForm).join("");
    $$(".lecture-form").forEach(fillCorrect);
  }
  $("lecture-list").addEventListener("input", (e) => { if (e.target.name === "quiz_options") fillCorrect(e.target.form); });
  $("lecture-list").addEventListener("toggle", (e) => { if (e.target.matches("details.lecture") && e.target.open) openId = e.target.dataset.id; }, true);
  $("add-lecture").addEventListener("click", () => {
    if (LECT.some((l) => l.isNew)) { toast("Save or discard the new lecture first"); return; }
    const n = Math.max(0, ...LECT.map((l) => num(l.id))) + 1;
    const id = "session-" + String(n).padStart(2, "0");
    const last = LECT[LECT.length - 1] || {};
    LECT.push({ id, isNew: true, builtIn: false, title: "", code: "Session " + String(n).padStart(2, "0"), series: last.series || "", status: "upcoming",
      speakers: "Faculty to be confirmed", date_label: "Date to be confirmed", chapters: [], quiz: null });
    openId = id; renderLectures();
    const el = document.querySelector(`details[data-id="${id}"]`); el.scrollIntoView({ behavior: "smooth", block: "start" });
    setTimeout(() => el.querySelector("[name=title]").focus(), 300);
  });
  $("lecture-list").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-act]"); if (!b) return;
    const id = b.closest("form").dataset.id, L = LECT.find((x) => x.id === id);
    if (b.dataset.act === "discard") { LECT = LECT.filter((x) => x !== L); renderLectures(); return; }
    const msg = b.dataset.act === "delete"
      ? `Delete "${L.title}" from the site? This cannot be undone.`
      : `Reset "${L.title}" to its original text? Your saved changes to this lecture (including its video link) will be removed.`;
    if (!confirm(msg)) return;
    try { await api("/api/admin/lectures?id=" + id, { method: "DELETE" }); toast(b.dataset.act === "delete" ? "Lecture deleted" : "Lecture reset"); await loadLectures(); }
    catch (err) { toast(err.message); }
  });
  $("lecture-list").addEventListener("submit", async (e) => {
    const form = e.target.closest(".lecture-form"); if (!form) return;
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(form).entries());
    const msg = form.querySelector("[data-msg]"); msg.textContent = "Saving…";
    try {
      await api("/api/admin/lectures", { method: "PUT", body: JSON.stringify(Object.assign({ id: form.dataset.id }, fd)) });
      openId = form.dataset.id; toast("Lecture saved");
      await loadLectures();
      const m = document.querySelector(`.lecture-form[data-id="${openId}"] [data-msg]`); if (m) m.textContent = "Saved. Live on the site within a minute.";
    } catch (err) { msg.textContent = err.message; msg.classList.add("text-red-700"); }
  });

  // ---- conference ---------------------------------------------------------------
  let SCHEMA = [];
  const confRow = (f, row, i) => `<div class="conf-row grid gap-3 p-4 rounded-xl bg-paper border border-ink/10" data-row style="grid-template-columns:${f.item.map((it) => it.options ? "8rem" : it.long ? "2fr" : (it.max || 100) <= 12 ? "6rem" : "1fr").join(" ")} auto">
      ${f.item.map((it) => it.options
        ? `<label class="field"><span>${it.label}</span><select data-k="${it.key}">${it.options.map((o) => `<option value="${o}"${row[it.key] === o ? " selected" : ""}>${o[0].toUpperCase() + o.slice(1)}</option>`).join("")}</select></label>`
        : it.long ? `<label class="field"><span>${it.label}</span><textarea data-k="${it.key}" rows="2" class="w-full px-4 py-3 rounded-xl bg-white border border-ink/15 text-sm focus:outline-none focus:border-accent">${esc(row[it.key])}</textarea></label>`
        : `<label class="field"><span>${it.label}</span><input data-k="${it.key}" value="${esc(row[it.key])}" /></label>`).join("")}
      <div class="flex flex-col gap-1 pt-6"><button type="button" data-row-act="up" class="text-xs text-mute hover:text-ink" aria-label="Move up">↑</button><button type="button" data-row-act="down" class="text-xs text-mute hover:text-ink" aria-label="Move down">↓</button><button type="button" data-row-act="remove" class="text-xs text-mute hover:text-red-700" aria-label="Remove">✕</button></div>
    </div>`;
  function confField(f, v) {
    if (f.type === "bool") return `<label class="flex items-center gap-3 text-sm"><input type="checkbox" data-f="${f.key}" ${v ? "checked" : ""} class="w-4 h-4 accent-[#0E0E10]" /> ${f.label}</label>`;
    if (f.type === "textarea") return `<label class="field sm:col-span-2"><span>${f.label}</span><textarea data-f="${f.key}" rows="3" class="w-full px-4 py-3 rounded-xl bg-white border border-ink/15 text-sm focus:outline-none focus:border-accent">${esc(v)}</textarea></label>`;
    if (f.type === "lines") return `<label class="field sm:col-span-2"><span>${f.label}</span><textarea data-f="${f.key}" data-lines rows="6" class="w-full px-4 py-3 rounded-xl bg-white border border-ink/15 text-sm focus:outline-none focus:border-accent">${esc((v || []).join("\n"))}</textarea></label>`;
    if (f.type === "list") return `<div class="sm:col-span-2" data-list="${f.key}"><div class="text-sm font-medium mb-2">${f.label}</div><div class="space-y-2" data-rows>${(v || []).map((r, i) => confRow(f, r, i)).join("")}</div>
      <button type="button" data-add-row="${f.key}" class="mt-3 btn btn-sm border border-ink/15 bg-white hover:bg-ink/5">+ Add ${f.label.toLowerCase().replace(/s$/, "")}</button></div>`;
    return `<label class="field ${f.type === "url" || f.max > 100 ? "sm:col-span-2" : ""}"><span>${f.label}</span><input data-f="${f.key}" ${f.type === "url" ? 'type="url" placeholder="https://"' : ""} value="${esc(v)}" /></label>`;
  }
  const fieldDef = (key) => { for (const s of SCHEMA) for (const f of s.fields) if (f.key === key) return f; };
  function renderConference(data) {
    $("conf-form").innerHTML = SCHEMA.map((sec) => `<fieldset class="p-6 rounded-2xl bg-white border border-ink/10"><legend class="px-2 font-display font-semibold text-lg">${sec.section}</legend>
      <div class="grid sm:grid-cols-2 gap-4 mt-2">${sec.fields.map((f) => confField(f, data[f.key])).join("")}</div></fieldset>`).join("");
  }
  function readConference() {
    const out = {};
    $$("[data-f]", $("conf-form")).forEach((el) => {
      out[el.dataset.f] = el.type === "checkbox" ? el.checked : el.hasAttribute("data-lines") ? el.value.split("\n").map((x) => x.trim()).filter(Boolean) : el.value;
    });
    $$("[data-list]", $("conf-form")).forEach((box) => {
      out[box.dataset.list] = $$("[data-row]", box).map((row) => Object.fromEntries($$("[data-k]", row).map((el) => [el.dataset.k, el.value])));
    });
    return out;
  }
  const confStatus = (at) => ($("conf-status").textContent = at ? "Last saved " + new Date(at).toLocaleString("en-GB") : "Showing the original details (nothing saved yet)");
  let confDirty = false;
  async function loadConference() {
    const r = await api("/api/admin/conference");
    SCHEMA = r.schema; renderConference(r.data); confStatus(r.saved_at); confDirty = false;
  }
  $("conf-form").addEventListener("input", () => { confDirty = true; $("conf-status").textContent = "Unsaved changes"; });
  $("conf-form").addEventListener("click", (e) => {
    const add = e.target.closest("[data-add-row]");
    if (add) {
      const f = fieldDef(add.dataset.addRow), rows = add.previousElementSibling;
      if (rows.children.length >= f.max) { toast(`Up to ${f.max} rows`); return; }
      rows.insertAdjacentHTML("beforeend", confRow(f, {}, rows.children.length));
      rows.lastElementChild.querySelector("input, textarea").focus(); confDirty = true; $("conf-status").textContent = "Unsaved changes"; return;
    }
    const act = e.target.closest("[data-row-act]"); if (!act) return;
    const row = act.closest("[data-row]");
    if (act.dataset.rowAct === "remove") row.remove();
    else if (act.dataset.rowAct === "up" && row.previousElementSibling) row.parentNode.insertBefore(row, row.previousElementSibling);
    else if (act.dataset.rowAct === "down" && row.nextElementSibling) row.parentNode.insertBefore(row.nextElementSibling, row);
    confDirty = true; $("conf-status").textContent = "Unsaved changes";
  });
  $("conf-save").addEventListener("click", async () => {
    $("conf-status").textContent = "Saving…";
    try { const r = await api("/api/admin/conference", { method: "PUT", body: JSON.stringify(readConference()) }); renderConference(r.data); confStatus(r.saved_at); confDirty = false; toast("Conference details saved"); }
    catch (err) { $("conf-status").textContent = err.message; }
  });
  $("conf-reset").addEventListener("click", async () => {
    if (!confirm("Reset the conference page to its original details? Everything saved here will be removed.")) return;
    try { const r = await api("/api/admin/conference", { method: "DELETE" }); renderConference(r.data); confStatus(null); confDirty = false; toast("Conference page reset"); }
    catch (err) { toast(err.message); }
  });
  window.addEventListener("beforeunload", (e) => { if (confDirty) { e.preventDefault(); e.returnValue = ""; } });

  // ---- tabs and start ------------------------------------------------------------
  $$(".seg [data-tab]").forEach((b) => b.addEventListener("click", () => {
    $$(".seg [data-tab]").forEach((x) => x.classList.toggle("is-on", x === b));
    ["regs", "lectures", "conference"].forEach((t) => $("tab-" + t).classList.toggle("hidden", b.dataset.tab !== t));
  }));
  async function start() {
    try { await api("/api/admin/me"); } catch (e) { show("login"); return; }
    show("dash");
    loadRegs().catch((e) => toast(e.message));
    loadLectures().catch((e) => toast(e.message));
    loadConference().catch((e) => toast(e.message));
  }
  start();
})();
