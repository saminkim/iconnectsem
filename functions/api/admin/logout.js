// POST /api/admin/logout
import { json, clearSession } from "../../../lib/server.js";
export const onRequestPost = () => json({ ok: true }, 200, { "set-cookie": clearSession() });
