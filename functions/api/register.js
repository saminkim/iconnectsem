// POST /api/register — saves an expression of interest.
import { json, handle, requireDB, ensureSchema, rateLimit, readJSON, clean, HttpError } from "../../lib/server.js";

const ROLES = ["Medical student", "Physiotherapy student", "Sport science or rehabilitation student", "Doctor in training",
  "Physiotherapist or allied health professional", "Specialist clinician", "University representative"];

export const onRequestPost = handle(async ({ request, env }) => {
  const db = requireDB(env);
  await ensureSchema(db);
  const b = await readJSON(request, 4000);
  if (b.website) return json({ ok: true });                         // honeypot: silently ignore bots
  const kind = b.kind === "university" ? "university" : "student";
  const name = clean(b.name, 120), email = clean(b.email, 200).toLowerCase(), org = clean(b.org, 200);
  const role = kind === "university" ? "University representative" : (ROLES.includes(b.role) ? b.role : "");
  if (!name) throw new HttpError(400, "Please add your name.");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new HttpError(400, "Please add a valid email address.");
  if (b.consent !== true) throw new HttpError(400, "Please confirm you agree to us storing your details.");
  await rateLimit(db, request, "register", 8, 3600);
  await db.prepare("INSERT INTO registrations (created_at, kind, name, email, org, role, consent) VALUES (?, ?, ?, ?, ?, ?, 1)")
    .bind(new Date().toISOString(), kind, name, email, org, role).run();
  return json({ ok: true });
});
