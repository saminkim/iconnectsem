// POST /api/admin/login {password}
import { json, handle, requireDB, ensureSchema, rateLimit, readJSON, checkPassword, makeSession, HttpError } from "../../../lib/server.js";

export const onRequestPost = handle(async ({ request, env }) => {
  const db = requireDB(env);
  await ensureSchema(db);
  await rateLimit(db, request, "login", 6, 900);
  const { password } = await readJSON(request, 1000);
  if (!(await checkPassword(env, password))) throw new HttpError(401, "Incorrect password.");
  return json({ ok: true }, 200, { "set-cookie": await makeSession(env) });
});
