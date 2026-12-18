// GET    /api/admin/lectures              saved lecture records
// PUT    /api/admin/lectures {lecture}    add or update one lecture
// DELETE /api/admin/lectures?id=session-07   delete an added lecture, or reset a built-in one to its original
import { json, handle, requireDB, ensureSchema, readJSON, HttpError, putContent, deleteContent } from "../../../lib/server.js";
import { normalizeLecture, savedLectures, LECTURE_ID } from "../../../lib/lectures.js";

export const onRequestGet = handle(async ({ env }) => {
  const db = requireDB(env); await ensureSchema(db);
  return json({ lectures: await savedLectures(db) });
});

export const onRequestPut = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const L = normalizeLecture(await readJSON(request, 40000));
  const updated_at = await putContent(db, "lecture:" + L.id, L);
  return json({ ok: true, lecture: { ...L, updated_at } });
});

export const onRequestDelete = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const id = new URL(request.url).searchParams.get("id") || "";
  if (!LECTURE_ID.test(id)) throw new HttpError(400, "Unknown lecture.");
  await deleteContent(db, "lecture:" + id);
  try { await db.prepare("DELETE FROM lectures WHERE id = ?").bind(id).run(); } catch (e) {}
  return json({ ok: true });
});
