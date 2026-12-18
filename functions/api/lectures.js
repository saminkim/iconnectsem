// GET /api/lectures — public lecture updates (YouTube link, status, dates, chapters) set in the admin area.
import { json, handle, ensureSchema } from "../../lib/server.js";

export const onRequestGet = handle(async ({ env }) => {
  if (!env.DB) return json({ lectures: [] }, 200, { "cache-control": "public, max-age=30" });
  await ensureSchema(env.DB);
  const { results } = await env.DB.prepare("SELECT id, youtube, status, date, date_label, speakers, chapters FROM lectures").all();
  return json({ lectures: results }, 200, { "cache-control": "public, max-age=30" });
});
