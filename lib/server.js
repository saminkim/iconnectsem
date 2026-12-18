// Shared helpers for Cloudflare Pages Functions (not a route).
// Bindings: DB (D1 database). Secret: ADMIN_PASSWORD (set in the Cloudflare dashboard).

export const json = (data, status = 200, headers = {}) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS registrations (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
     created_at TEXT NOT NULL,
     kind TEXT NOT NULL,
     name TEXT NOT NULL,
     email TEXT NOT NULL,
     org TEXT,
     role TEXT,
     consent INTEGER NOT NULL DEFAULT 0)`,
  `CREATE TABLE IF NOT EXISTS lectures (
     id TEXT PRIMARY KEY,
     youtube TEXT, status TEXT, date TEXT, date_label TEXT, speakers TEXT, chapters TEXT,
     updated_at TEXT)`,
  `CREATE TABLE IF NOT EXISTS content (key TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS attempts (bucket TEXT NOT NULL, at INTEGER NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS attempts_bucket ON attempts (bucket, at)`
];
let schemaReady = false;
export async function ensureSchema(db) {
  if (schemaReady) return;
  await db.batch(SCHEMA.map((s) => db.prepare(s)));
  schemaReady = true;
}

export function requireDB(env) {
  if (!env.DB) throw new HttpError(503, "Database not connected yet.");
  return env.DB;
}

export class HttpError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}
export const handle = (fn) => async (ctx) => {
  try { return await fn(ctx); }
  catch (e) { return json({ error: e instanceof HttpError ? e.message : "Something went wrong." }, e instanceof HttpError ? e.status : 500); }
};

// ---- hashing / HMAC -------------------------------------------------------
const enc = new TextEncoder();
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
export async function sha256(text) { return hex(await crypto.subtle.digest("SHA-256", enc.encode(text))); }
async function hmac(key, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", k, enc.encode(msg)));
}
function safeEqual(a, b) {
  if (a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

// ---- rate limiting (per hashed IP, stored in D1) --------------------------
export async function rateLimit(db, request, name, max, windowSec) {
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const bucket = name + ":" + (await sha256("iconnectsem:" + ip)).slice(0, 24);
  const now = Math.floor(Date.now() / 1000);
  await db.prepare("DELETE FROM attempts WHERE at < ?").bind(now - 86400).run();
  const { n } = await db.prepare("SELECT COUNT(*) AS n FROM attempts WHERE bucket = ? AND at > ?").bind(bucket, now - windowSec).first();
  if (n >= max) throw new HttpError(429, "Too many attempts. Please try again later.");
  await db.prepare("INSERT INTO attempts (bucket, at) VALUES (?, ?)").bind(bucket, now).run();
}

// ---- admin sessions ---------------------------------------------------------
const SESSION_HOURS = 12;
export async function checkPassword(env, password) {
  if (!env.ADMIN_PASSWORD) throw new HttpError(503, "Admin password has not been set in Cloudflare yet.");
  const a = await hmac("compare", String(password || "")), b = await hmac("compare", env.ADMIN_PASSWORD);
  return safeEqual(a, b);
}
export async function makeSession(env) {
  const exp = Math.floor(Date.now() / 1000) + SESSION_HOURS * 3600;
  const sig = await hmac(env.ADMIN_PASSWORD, "session:" + exp);
  return `iconnectsem_admin=${exp}.${sig}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${SESSION_HOURS * 3600}`;
}
export const clearSession = () => "iconnectsem_admin=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0";
export async function isAdmin(env, request) {
  if (!env.ADMIN_PASSWORD) return false;
  const m = (request.headers.get("cookie") || "").match(/(?:^|;\s*)iconnectsem_admin=(\d+)\.([a-f0-9]{64})/);
  if (!m) return false;
  if (Number(m[1]) < Date.now() / 1000) return false;
  return safeEqual(m[2], await hmac(env.ADMIN_PASSWORD, "session:" + m[1]));
}

// ---- input helpers ----------------------------------------------------------
export async function readJSON(request, maxBytes = 20000) {
  const type = request.headers.get("content-type") || "";
  if (!type.includes("application/json")) throw new HttpError(415, "Expected JSON.");
  const text = await request.text();
  if (text.length > maxBytes) throw new HttpError(413, "Request too large.");
  try { return JSON.parse(text); } catch (e) { throw new HttpError(400, "Invalid JSON."); }
}
export const clean = (v, max) => String(v == null ? "" : v).replace(/[\u0000-\u001f\u007f]/g, " ").trim().slice(0, max);
export function youtubeId(v) {
  v = String(v || "").trim();
  const m = v.match(/(?:youtu\.be\/|v=|embed\/|shorts\/|live\/)([A-Za-z0-9_-]{11})/);
  if (m) return m[1];
  return /^[A-Za-z0-9_-]{11}$/.test(v) ? v : "";
}

// ---- editable content (lectures and conference), stored as JSON ------------
export async function getContent(db, key) {
  const row = await db.prepare("SELECT data, updated_at FROM content WHERE key = ?").bind(key).first();
  return row ? { data: JSON.parse(row.data), updated_at: row.updated_at } : null;
}
export async function listContent(db, prefix) {
  const { results } = await db.prepare("SELECT key, data, updated_at FROM content WHERE key LIKE ? ORDER BY key").bind(prefix + "%").all();
  return results.map((r) => ({ key: r.key, data: JSON.parse(r.data), updated_at: r.updated_at }));
}
export async function putContent(db, key, data) {
  const at = new Date().toISOString();
  await db.prepare("INSERT INTO content (key, data, updated_at) VALUES (?, ?, ?) ON CONFLICT(key) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at")
    .bind(key, JSON.stringify(data), at).run();
  return at;
}
export async function deleteContent(db, key) {
  await db.prepare("DELETE FROM content WHERE key = ?").bind(key).run();
}
