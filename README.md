# Vista Vending website (vistavendingllc.com)

- `content/` – all the wording on the site, as JSON. Edited from the dashboard at https://vistavendingllc.com/admin
- `src/build.py` – builds the pages in `site/` from `content/` (layout, photos, page structure)
- `src/make_cms_config.py` – writes `site/admin/config.yml`, the dashboard's list of editable fields
- `site/` – static files (styles, scripts, images) plus the generated pages

Netlify runs `python3 src/build.py` on every change to this repository and publishes `site/`.
Every edit, from the dashboard or not, is saved here as a change that can be undone.

Build locally: `python3 src/build.py` (Python 3, no extra packages).
