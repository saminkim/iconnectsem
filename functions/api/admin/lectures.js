// GET /api/admin/lectures   PUT /api/admin/lectures {id, youtube, status, date, date_label, speakers, chapters}
import { json, handle, requireDB, ensureSchema, readJSON, clean, youtubeId, HttpError } from "../../../lib/server.js";

export const onRequestGet = handle(async ({ env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const { results } = await db.prepare("SELECT * FROM lectures").all();
  return json({ lectures: results });
});

export const onRequestPut = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const b = await readJSON(request, 20000);
  const id = clean(b.id, 40);
  if (!/^session-\d{2}$/.test(id)) throw new HttpError(400, "Unknown lecture.");
  const raw = clean(b.youtube, 300);
  const yt = raw ? youtubeId(raw) : "";
  if (raw && !yt) throw new HttpError(400, "That doesn't look like a YouTube link.");
  const status = b.status === "published" ? "published" : "upcoming";
  const date = /^\d{4}-\d{2}-\d{2}$/.test(b.date || "") ? b.date : "";
  const chapters = String(b.chapters || "").split(/\r?\n/).map((l) => clean(l, 200)).filter(Boolean).slice(0, 60).join("\n");
  await db.prepare(`INSERT INTO lectures (id, youtube, status, date, date_label, speakers, chapters, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET youtube=excluded.youtube, status=excluded.status, date=excluded.date, date_label=excluded.date_label,
    speakers=excluded.speakers, chapters=excluded.chapters, updated_at=excluded.updated_at`)
    .bind(id, yt, status, date, clean(b.date_label, 120), clean(b.speakers, 200), chapters, new Date().toISOString()).run();
  return json({ ok: true, youtube: yt });
});
