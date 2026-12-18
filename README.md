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
- **Lectures**: paste an Unlisted YouTube link, set status to Published, add the date and the chapter lines from the YouTube description. Changes appear on the site within about a minute, with no redeploy.
- Data lives in the Cloudflare D1 database `iconnectsem-db`, bound to the project as `DB`. Server code is in `functions/` and `lib/server.js`.
- Local testing: `npx wrangler pages dev site --d1 DB=local-test --binding ADMIN_PASSWORD=some-test-value`
