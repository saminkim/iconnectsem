// GET /api/admin/me — reached only when signed in (see _middleware.js)
import { json } from "../../../lib/server.js";
export const onRequestGet = () => json({ ok: true });
