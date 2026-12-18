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

## Admin area (iconnectsem.com/admin/)

- Sign in with the `ADMIN_PASSWORD` secret set in Cloudflare (Workers & Pages → iconnect → Settings → Variables and secrets). To change it, edit the secret and redeploy.
- **Registrations**: everyone who registers interest, filter by students or universities, search, copy emails, download CSV, delete on request.
- **Lectures**: open a lecture to edit any field (title, series, description, faculty, date, status, Unlisted YouTube link, chapters, case and question). **+ Add lecture** creates a new session. Status **Hidden** takes a lecture off the site; added lectures can be deleted and built-in ones reset to their original text. Changes appear on the site within about a minute, with no redeploy.
- **Conference**: edit everything on the conference page (title, date, venue, booking link, programme, speakers, travel, extras, FAQs). Saved details are swapped into the page by `functions/conference/_middleware.js`; **Reset to original** returns to `content/conference.json`.
- Data lives in the Cloudflare D1 database `iconnectsem-db`, bound to the project as `DB` (tables: registrations, content, attempts). Server code is in `functions/` and `lib/` (`lib/conference.js` holds the conference fields and templates, used by both the build and the live site).
- Default conference text: edit `content/conference.json` and rebuild (needs Node, which the build already uses).
- Local testing: `npx wrangler pages dev site --d1 DB=local-test --binding ADMIN_PASSWORD=some-test-value`
