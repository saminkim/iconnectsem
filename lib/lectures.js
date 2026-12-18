// Lecture records edited in the admin area. Each is stored in the D1 `content` table under "lecture:<id>"
// and overrides (or adds to) the built-in lectures in content/lectures.json.
import { clean, youtubeId, HttpError, listContent } from "./server.js";

export const LECTURE_ID = /^session-\d{2,3}$/;
const STATUSES = ["upcoming", "published", "hidden"];
const lines = (v, max, each) => String(v || "").split(/\r?\n/).map((l) => clean(l, each)).filter(Boolean).slice(0, max);

// Turn admin form input into a clean lecture record (throws HttpError with a readable message).
export function normalizeLecture(b) {
  const id = clean(b.id, 40);
  if (!LECTURE_ID.test(id)) throw new HttpError(400, "Lecture id must look like session-07.");
  const title = clean(b.title, 160);
  if (!title) throw new HttpError(400, "Please add a title.");
  const raw = clean(b.youtube, 300);
  const youtube = raw ? youtubeId(raw) : "";
  if (raw && !youtube) throw new HttpError(400, "That doesn't look like a YouTube link.");
  const date = clean(b.date, 10);
  if (date && !/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new HttpError(400, "Date must be a calendar date.");
  const options = Array.isArray(b.quiz_options) ? b.quiz_options.map((o) => clean(o, 300)).filter(Boolean).slice(0, 6) : lines(b.quiz_options, 6, 300);
  const q = clean(b.quiz_q, 400);
  let correct = parseInt(b.quiz_correct, 10);
  if (q && options.length < 2) throw new HttpError(400, "A quiz question needs at least two answer options.");
  if (q && !(correct >= 0 && correct < options.length)) throw new HttpError(400, "Choose which answer option is correct.");
  if (!q) correct = 0;
  return {
    id, title,
    code: clean(b.code, 40) || "Session " + id.split("-")[1],
    series: clean(b.series, 120),
    focus: clean(b.focus, 400),
    speakers: clean(b.speakers, 300),
    status: STATUSES.includes(b.status) ? b.status : "upcoming",
    date, date_label: clean(b.date_label, 120),
    youtube,
    image_note: clean(b.image_note, 200),
    chapters: lines(b.chapters, 60, 200),
    case: clean(b.case, 3000),
    quiz: q ? { q, options, correct, why: clean(b.quiz_why, 1000) } : null,
  };
}

// All saved lecture records, including any from the first version of the admin (old `lectures` table).
export async function savedLectures(db) {
  const rows = (await listContent(db, "lecture:")).map((r) => ({ ...r.data, updated_at: r.updated_at }));
  const have = new Set(rows.map((r) => r.id));
  try {
    const { results } = await db.prepare("SELECT * FROM lectures").all();
    for (const o of results) if (!have.has(o.id)) rows.push({ id: o.id, youtube: o.youtube || "", status: o.status || "upcoming", date: o.date || "",
      date_label: o.date_label || "", speakers: o.speakers || "", chapters: String(o.chapters || "").split("\n").filter(Boolean), updated_at: o.updated_at, legacy: true });
  } catch (e) { /* no legacy table */ }
  return rows;
}
