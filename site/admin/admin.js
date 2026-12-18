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
  let BASE = [];
  async function loadLectures() {
    const [base, saved] = await Promise.all([fetch("/lectures.json", { cache: "no-store" }).then((r) => r.json()), api("/api/admin/lectures")]);
    const over = Object.fromEntries(saved.lectures.map((l) => [l.id, l]));
    BASE = base.lectures.map((L) => {
      const o = over[L.id];
      return o ? Object.assign({}, L, { yt: o.youtube || "", status: o.status, date: o.date, date_label: o.date_label, speakers: o.speakers, chapters: (o.chapters || "").split("\n").filter(Boolean), updated_at: o.updated_at }) : L;
    });
    renderLectures();
  }
  const thumb = (yt) => yt ? `<img src="https://i.ytimg.com/vi/${esc(yt)}/hqdefault.jpg" alt="" class="w-full h-full object-cover" />` : '<div class="w-full h-full flex items-center justify-center text-xs text-dim">No video yet</div>';
  function renderLectures() {
    $("lecture-list").innerHTML = BASE.map((L) => `
      <form class="lecture-form grid lg:grid-cols-12 gap-6 p-6 rounded-2xl bg-white border border-ink/10" data-id="${L.id}">
        <div class="lg:col-span-3">
          <div class="aspect-video rounded-xl overflow-hidden bg-paper border border-ink/10" data-thumb>${thumb(L.yt)}</div>
          <div class="mt-3 text-xs font-semibold tracking-wider uppercase text-mute">${esc(L.code)}</div>
          <div class="font-display font-semibold text-lg leading-snug">${esc(L.title)}</div>
          ${L.updated_at ? `<div class="mt-2 text-xs text-dim">Saved ${esc(new Date(L.updated_at).toLocaleString("en-GB"))}</div>` : ""}
          <a href="/lectures/#${L.id}" target="_blank" rel="noopener" class="mt-3 inline-block text-sm text-accent hover:underline">Open on site ↗</a>
        </div>
        <div class="lg:col-span-9 grid sm:grid-cols-2 gap-4">
          <label class="field sm:col-span-2"><span>YouTube link (Unlisted)</span><input name="youtube" value="${esc(L.yt ? "https://youtu.be/" + L.yt : "")}" placeholder="https://youtu.be/…" /></label>
          <label class="field"><span>Status</span><select name="status"><option value="upcoming"${L.status !== "published" ? " selected" : ""}>Upcoming</option><option value="published"${L.status === "published" ? " selected" : ""}>Published</option></select></label>
          <label class="field"><span>Date</span><input name="date" type="date" value="${esc(L.date || "")}" /></label>
          <label class="field"><span>Date label shown on site</span><input name="date_label" value="${esc(L.date_label || "")}" placeholder="e.g. Recorded 20 January 2027" /></label>
          <label class="field"><span>Faculty</span><input name="speakers" value="${esc(L.speakers || "")}" /></label>
          <label class="field sm:col-span-2"><span>Chapters (paste the timestamp lines from the YouTube description, one per line)</span>
            <textarea name="chapters" rows="7" class="w-full px-4 py-3 rounded-xl bg-white border border-ink/15 text-sm font-mono focus:outline-none focus:border-accent" placeholder="00:00 Introduction and learning objectives&#10;05:00 Anatomy and biomechanics">${esc((L.chapters || []).join("\n"))}</textarea></label>
          <div class="sm:col-span-2 flex items-center justify-end gap-3"><span class="text-xs text-mute" data-msg></span><button class="btn-dark btn-sm" type="submit">Save lecture</button></div>
        </div>
      </form>`).join("");
  }
  $("lecture-list").addEventListener("submit", async (e) => {
    const form = e.target.closest(".lecture-form"); if (!form) return;
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(form).entries());
    const msg = form.querySelector("[data-msg]"); msg.textContent = "Saving…";
    try {
      const r = await api("/api/admin/lectures", { method: "PUT", body: JSON.stringify(Object.assign({ id: form.dataset.id }, fd)) });
      form.querySelector("[data-thumb]").innerHTML = thumb(r.youtube);
      msg.textContent = "Saved. Live on the site within a minute.";
      toast("Lecture saved");
    } catch (err) { msg.textContent = err.message; }
  });

  // ---- tabs and start ------------------------------------------------------------
  $$(".seg [data-tab]").forEach((b) => b.addEventListener("click", () => {
    $$(".seg [data-tab]").forEach((x) => x.classList.toggle("is-on", x === b));
    $("tab-regs").classList.toggle("hidden", b.dataset.tab !== "regs");
    $("tab-lectures").classList.toggle("hidden", b.dataset.tab !== "lectures");
  }));
  async function start() {
    try { await api("/api/admin/me"); } catch (e) { show("login"); return; }
    show("dash");
    loadRegs().catch((e) => toast(e.message));
    loadLectures().catch((e) => toast(e.message));
  }
  start();
})();
