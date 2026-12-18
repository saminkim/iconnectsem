// Conference page content: the editable fields, input cleaning, and the HTML for each editable part.
// Used in three places: the build (renders content/conference.json into the static page), the admin API
// (cleans what is saved), and functions/conference/_middleware.js (swaps saved details into the page).

const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const clip = (v, max) => String(v == null ? "" : v).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "").trim().slice(0, max);
const IMG_ICON = '<svg class="ph-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.8"/><path d="m4 17 5-5 4 4 3-3 4 4"/></svg>';
const TBC = ' <span class="tbc">TBC</span>';
const STREAMS = { learn: ["Learn", "bg-accentSoft text-accent"], practise: ["Practise", "bg-[#E9F6EE] text-[#1E7A46]"], connect: ["Connect", "bg-[#F6EFE4] text-[#94601B]"] };

// Admin form layout. type: text | textarea | bool | url | lines | list (with item fields)
export const CONFERENCE_SCHEMA = [
  { section: "Headline", fields: [
    { key: "title", label: "Conference title", type: "text", max: 160 },
    { key: "badge", label: "Status label (leave blank to hide)", type: "text", max: 60 },
    { key: "date", label: "Date", type: "text", max: 80 },
    { key: "date_tbc", label: "Show TBC next to the date", type: "bool" },
    { key: "city", label: "Venue city", type: "text", max: 80 },
    { key: "city_tbc", label: "Show TBC next to the venue", type: "bool" },
  ] },
  { section: "Booking", fields: [
    { key: "register_label", label: "Button label", type: "text", max: 40 },
    { key: "register_url", label: "Booking link (optional: when set, the buttons open this link instead of the register-interest form)", type: "url", max: 500 },
    { key: "book_title", label: "Closing heading", type: "text", max: 80 },
    { key: "book_text", label: "Closing text", type: "textarea", max: 400 },
  ] },
  { section: "What to expect", fields: [
    { key: "expect_title", label: "Heading", type: "text", max: 120 },
    { key: "expect_text", label: "Introduction", type: "textarea", max: 800 },
    { key: "highlights", label: "Highlights", type: "list", max: 8, item: [{ key: "title", label: "Title", max: 60 }, { key: "text", label: "Text", max: 200 }] },
  ] },
  { section: "Who it's for", fields: [
    { key: "audience_title", label: "Heading", type: "text", max: 120 },
    { key: "audience", label: "Audience (one per line)", type: "lines", max: 20, each: 100 },
    { key: "stats", label: "Key figures", type: "list", max: 6, item: [{ key: "value", label: "Figure", max: 12 }, { key: "label", label: "Label", max: 40 }] },
  ] },
  { section: "Programme", fields: [
    { key: "programme_note", label: "Introduction", type: "textarea", max: 400 },
    { key: "programme", label: "Sessions", type: "list", max: 40, item: [
      { key: "time", label: "Time", max: 12 }, { key: "title", label: "Session", max: 160 }, { key: "room", label: "Room", max: 60 },
      { key: "stream", label: "Stream", options: ["learn", "practise", "connect"] }, { key: "who", label: "Speaker", max: 120 }] },
  ] },
  { section: "Speakers", fields: [
    { key: "speakers_note", label: "Introduction", type: "textarea", max: 400 },
    { key: "speakers", label: "Speakers", type: "list", max: 16, item: [{ key: "name", label: "Name", max: 80 }, { key: "role", label: "Role", max: 100 }] },
  ] },
  { section: "Venue and travel", fields: [
    { key: "venue_text", label: "Venue description", type: "textarea", max: 600 },
    { key: "travel", label: "Travel", type: "list", max: 8, item: [{ key: "label", label: "Heading", max: 40 }, { key: "text", label: "Details", max: 200 }] },
  ] },
  { section: "Extras", fields: [
    { key: "extras", label: "Social and extra events", type: "list", max: 4, item: [{ key: "kicker", label: "Label", max: 30 }, { key: "title", label: "Title", max: 80 }, { key: "text", label: "Text", max: 400, long: true }] },
  ] },
  { section: "Sponsors and FAQs", fields: [
    { key: "partners_text", label: "Sponsors text", type: "textarea", max: 600 },
    { key: "faq_lead", label: "FAQ introduction", type: "textarea", max: 300 },
    { key: "faq", label: "Questions", type: "list", max: 20, item: [{ key: "q", label: "Question", max: 160 }, { key: "a", label: "Answer", max: 800, long: true }] },
  ] },
];

// Clean admin input against the schema; anything unknown is dropped.
export function normalizeConference(input) {
  const out = {};
  for (const sec of CONFERENCE_SCHEMA) for (const f of sec.fields) {
    const v = input ? input[f.key] : undefined;
    if (f.type === "bool") out[f.key] = !!v;
    else if (f.type === "lines") out[f.key] = (Array.isArray(v) ? v : String(v || "").split(/\r?\n/)).map((x) => clip(x, f.each)).filter(Boolean).slice(0, f.max);
    else if (f.type === "list") out[f.key] = (Array.isArray(v) ? v : []).slice(0, f.max).map((row) => {
      const r = {};
      for (const it of f.item) r[it.key] = it.options ? (it.options.includes(row && row[it.key]) ? row[it.key] : it.options[0]) : clip(row && row[it.key], it.max);
      return r;
    }).filter((r) => f.item.some((it) => !it.options && r[it.key]));
    else if (f.type === "url") {
      const u = clip(v, f.max);
      if (u && !/^https:\/\/[^\s"'<>]+$/i.test(u)) throw new Error("The booking link must start with https://");
      out[f.key] = u;
    } else out[f.key] = clip(v, f.max);
  }
  if (!out.title) throw new Error("Please add a conference title.");
  return out;
}

function registerButton(c, cls) {
  const label = esc(c.register_label || "Register interest");
  return c.register_url
    ? `<a href="${esc(c.register_url)}" target="_blank" rel="noopener" class="${cls}">${label}</a>`
    : `<button type="button" data-action="join" data-tab="student" class="${cls}">${label}</button>`;
}

// HTML for each element marked data-conf="<key>" on the conference page.
export function renderConference(c) {
  return {
    "page-title": esc(c.title) + " | iConnectSEM",
    badge: c.badge ? `<span class="tbc">${esc(c.badge)}</span>` : "",
    title: esc(c.title),
    facts: `<span><span class="text-mute">Date</span> &nbsp;${esc(c.date)}${c.date_tbc ? TBC : ""}</span>
      <span><span class="text-mute">Venue</span> &nbsp;${esc(c.city)}${c.city_tbc ? TBC : ""}</span>`,
    "register-hero": registerButton(c, "btn-dark") + '\n      <a href="#programme" class="btn-line">View draft programme</a>',
    "expect-title": esc(c.expect_title),
    "expect-text": esc(c.expect_text),
    highlights: (c.highlights || []).map((h) => `<div><div class="font-display font-semibold text-xl">${esc(h.title)}</div><p class="mt-2 text-sm text-mute">${esc(h.text)}</p></div>`).join(""),
    "audience-title": esc(c.audience_title),
    audience: (c.audience || []).map((a) => `<li>${esc(a)}</li>`).join(""),
    stats: (c.stats || []).map((s, i) => `<div class="py-6 ${i % 2 ? "px-6 border-l" : i ? "px-6 lg:border-l" : "pr-6"} border-ink/10"><div class="font-display font-semibold text-5xl">${esc(s.value)}</div><div class="text-sm text-mute mt-1">${esc(s.label)}</div></div>`).join(""),
    "programme-note": esc(c.programme_note),
    programme: (c.programme || []).map((p) => { const s = STREAMS[p.stream] || STREAMS.learn; return `<li class="grid grid-cols-[4.5rem_1fr] sm:grid-cols-[6rem_1fr_auto] gap-x-6 gap-y-1 py-5 border-t border-ink/10" data-stream="${esc(p.stream)}">
  <span class="font-mono text-sm pt-0.5">${esc(p.time)}</span>
  <div><div class="font-medium text-[16px]">${esc(p.title)}</div><div class="text-sm text-mute mt-0.5">${esc(p.room)}${p.who ? " · " + esc(p.who) : ""}</div></div>
  <span class="col-start-2 sm:col-start-3 justify-self-start sm:justify-self-end badge ${s[1]}">${s[0]}</span></li>`; }).join(""),
    "speakers-note": esc(c.speakers_note),
    speakers: (c.speakers || []).map((s, i) => `<div data-reveal style="--d:${(i % 4) * 60}ms"><div class="tile aspect-[4/5] rounded-2xl"><div class="ph absolute inset-0" role="img" aria-label="Speaker portrait, 4:5">${IMG_ICON}<div class="ph-inner"><span class="ph-tag">Image placeholder</span><span class="ph-desc">Speaker portrait, 4:5</span></div></div></div>
  <div class="mt-4 font-display font-semibold text-lg">${esc(s.name)}</div><div class="text-sm text-mute">${esc(s.role)}</div></div>`).join(""),
    "venue-title": esc(c.city) + (c.city_tbc ? TBC : ""),
    "venue-text": esc(c.venue_text),
    travel: (c.travel || []).map((t) => `<li><span class="font-medium">${esc(t.label)}</span> <span class="text-mute">· ${esc(t.text)}</span></li>`).join(""),
    extras: (c.extras || []).map((x, i) => `<div data-reveal style="--d:${i * 120}ms"><div class="text-[11px] font-semibold tracking-[0.2em] uppercase text-white/50">${esc(x.kicker)}</div><h3 class="mt-4 font-display font-semibold text-3xl tracking-tight">${esc(x.title)}</h3>
      <p class="mt-4 text-white/65 leading-relaxed">${esc(x.text)}</p></div>`).join(""),
    "partners-text": esc(c.partners_text),
    "faq-lead": esc(c.faq_lead),
    faq: (c.faq || []).map((f) => `<details class="faq border-t border-ink/10"><summary>${esc(f.q)}</summary><p class="pb-6 -mt-1 text-mute leading-relaxed max-w-2xl">${esc(f.a)}</p></details>`).join(""),
    "book-title": esc(c.book_title),
    "book-text": esc(c.book_text),
    "register-book": registerButton(c, "btn bg-white text-ink px-6 py-3.5 hover:scale-[1.02]"),
  };
}
