"""Stamps a content hash onto stylesheet and script links in every built HTML page,
so browsers and Cloudflare always fetch the files that match the page (no stale CSS after a deploy)."""
import hashlib, pathlib, sys
site = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "site")
h = hashlib.sha256()
for f in ("styles.css", "app.js", "admin/admin.js"):
    h.update((site / f).read_bytes())
v = h.hexdigest()[:10]
n = 0
for page in site.rglob("*.html"):
    t = page.read_text()
    if "__ASSET_V__" in t:
        page.write_text(t.replace("__ASSET_V__", v)); n += 1
print(f"asset version {v} stamped on {n} pages")
