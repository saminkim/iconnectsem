// GET /api/lectures — public: lecture records added or edited in the admin area (merged into the site by app.js).
import { json, handle, ensureSchema } from "../../lib/server.js";
import { savedLectures } from "../../lib/lectures.js";

const CACHE = { "cache-control": "public, max-age=30" };
export const onRequestGet = handle(async ({ env }) => {
  if (!env.DB) return json({ lectures: [] }, 200, CACHE);
  await ensureSchema(env.DB);
  const rows = (await savedLectures(env.DB)).map(({ updated_at, legacy, ...L }) => L);
  return json({ lectures: rows }, 200, CACHE);
});
