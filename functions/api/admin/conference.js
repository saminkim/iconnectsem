// GET    /api/admin/conference   {schema, data, saved_at}  (data = saved details, or the defaults)
// PUT    /api/admin/conference   save details
// DELETE /api/admin/conference   go back to the defaults in content/conference.json
import { json, handle, requireDB, ensureSchema, readJSON, HttpError, getContent, putContent, deleteContent } from "../../../lib/server.js";
import { CONFERENCE_SCHEMA, normalizeConference } from "../../../lib/conference.js";
import DEFAULTS from "../../../content/conference.json";

export const onRequestGet = handle(async ({ env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const saved = await getContent(db, "conference");
  return json({ schema: CONFERENCE_SCHEMA, data: saved ? saved.data : normalizeConference(DEFAULTS), saved_at: saved ? saved.updated_at : null });
});

export const onRequestPut = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  let data;
  try { data = normalizeConference(await readJSON(request, 100000)); } catch (e) { if (e instanceof HttpError) throw e; throw new HttpError(400, e.message); }
  const saved_at = await putContent(db, "conference", data);
  return json({ ok: true, data, saved_at });
});

export const onRequestDelete = handle(async ({ env }) => {
  const db = requireDB(env); await ensureSchema(db);
  await deleteContent(db, "conference");
  return json({ ok: true, data: normalizeConference(DEFAULTS), saved_at: null });
});
