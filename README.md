# iConnectSEM

Website for iConnectSEM, the inter-university sports medicine education programme — live at https://iconnectsem.com.

## How it is published

Cloudflare Pages (project `iconnect`) watches the `main` branch of this repository. Build command: none. Build output directory: `site`. Every push to `main` publishes the contents of the `site/` folder automatically (no build step runs on Cloudflare).

## Editing

- **Lectures:** `content/lectures.json`. To publish a recording, upload it to YouTube as *Unlisted*, paste the link into `youtube`, set `status` to `published` and `date`, and paste the chapter timestamps from the YouTube description into `chapters`. The newest published lecture appears on the home page.
- **Network map:** `content/universities.json`, then run `node tools/gen_map.mjs` to re-project the map (illustrative data; verify before launch).
- **Page content and layout:** `src/build.py` (image placeholders are labelled with the photo each slot needs).
- **Interactive features** (lecture player, My Vault, map, specialist web, transitions): `src/app.js`
- **Styles:** `src/input.css` and `tailwind.config.js`
- **Static files** (favicon, headers, robots, sitemap, fonts): `static/`
- **Page transition picker:** shown while `PREVIEW_SWITCHER = True` in `src/build.py`.

After editing, run `npm install` once, then `./build.sh` to regenerate `site/`, and commit both the source and `site/`.
