# iConnectSEM

Website for iConnectSEM, the inter-university sports medicine education programme — live at https://iconnectsem.com.

## How it is published

Cloudflare Pages (project `iconnect`) watches the `main` branch of this repository. Build command: none. Build output directory: `site`. Every push to `main` publishes the contents of the `site/` folder automatically (no build step runs on Cloudflare).

## Editing

- Page content and layout: `src/build.py`
- Interactive features (lecture player, My Vault, sign-up forms): `src/app.js`
- Styles: `src/input.css` and `tailwind.config.js`
- Static files (favicon, headers, robots, sitemap, fonts, images): `static/`
- Artwork: `tools/gen_art.py` generates the illustrative ultrasound-style images in `static/img/`. Replace any of them with real photography of the same name and size to upgrade the look.

After editing, run `npm install` once, then `./build.sh` to regenerate `site/`, and commit both the source and `site/`.
