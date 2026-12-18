// Protects every /api/admin/* route except login.
import { json, isAdmin } from "../../../lib/server.js";

export async function onRequest({ request, env, next }) {
  const path = new URL(request.url).pathname;
  if (path === "/api/admin/login") return next();
  if (!(await isAdmin(env, request))) return json({ error: "Not signed in." }, 401);
  return next();
}
