// Serves /conference/ with any details saved in the admin area swapped into the elements marked data-conf="...".
import { getContent } from "../../lib/server.js";
import { renderConference } from "../../lib/conference.js";

export async function onRequest(ctx) {
  let saved = null;
  if (ctx.env.DB) { try { saved = await getContent(ctx.env.DB, "conference"); } catch (e) { /* table not created yet */ } }
  // Ask for the full page (not "not modified"), because the page a browser cached may be an older edit.
  const req = new Request(ctx.request);
  req.headers.delete("if-none-match"); req.headers.delete("if-modified-since");
  const res = await ctx.next(req);
  if (!(res.headers.get("content-type") || "").includes("text/html")) return res;
  const headers = new Headers(res.headers);
  headers.delete("etag"); headers.delete("last-modified");
  headers.set("cache-control", "no-cache");
  if (!saved) return new Response(res.body, { status: res.status, headers });
  const html = renderConference(saved.data);
  const out = new HTMLRewriter()
    .on("title", { element(el) { el.setInnerContent(html["page-title"], { html: true }); } })
    .on("[data-conf]", { element(el) { const k = el.getAttribute("data-conf"); if (k in html) el.setInnerContent(html[k], { html: true }); } })
    .transform(new Response(res.body, { status: res.status, headers }));
  return out;
}
