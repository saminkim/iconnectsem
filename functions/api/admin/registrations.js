// GET /api/admin/registrations[?format=csv]   DELETE /api/admin/registrations?id=123
import { json, handle, requireDB, ensureSchema, HttpError } from "../../../lib/server.js";

const csvCell = (v) => { let s = String(v == null ? "" : v); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };

export const onRequestGet = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const { results } = await db.prepare("SELECT id, created_at, kind, name, email, org, role FROM registrations ORDER BY id DESC").all();
  if (new URL(request.url).searchParams.get("format") === "csv") {
    const head = ["Date", "Type", "Name", "Email", "University or organisation", "Role"];
    const rows = results.map((r) => [r.created_at, r.kind, r.name, r.email, r.org, r.role].map(csvCell).join(","));
    return new Response("\ufeff" + [head.map(csvCell).join(","), ...rows].join("\r\n"), {
      headers: { "content-type": "text/csv; charset=utf-8", "content-disposition": `attachment; filename="iconnectsem-registrations-${new Date().toISOString().slice(0, 10)}.csv"`, "cache-control": "no-store" } });
  }
  return json({ registrations: results });
});

export const onRequestDelete = handle(async ({ request, env }) => {
  const db = requireDB(env); await ensureSchema(db);
  const id = Number(new URL(request.url).searchParams.get("id"));
  if (!Number.isInteger(id) || id < 1) throw new HttpError(400, "Missing id.");
  await db.prepare("DELETE FROM registrations WHERE id = ?").bind(id).run();
  return json({ ok: true });
});
