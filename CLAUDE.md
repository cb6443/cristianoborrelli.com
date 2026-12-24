# cristianoborrelli.com

Author website and Roman history magazine that promotes the ALMOST novel series
(Antonia Caenis, Imperial Rome, AD 31–75). Live at https://cristianoborrelli.com
via GitHub Pages from this repository (branch `main`, root folder).

## How the site is built

- All text lives in `content/`:
  - `site.json`: interface texts per language, featured articles, Amazon link
  - `articles.json`: every article in EN/IT/DE (slug, title, excerpt, body HTML, sources)
  - `factchecks.json`, `shorts.json`, `motifs.json` (placeholder pictures)
- `python3 build.py` regenerates all HTML pages, `sitemap.xml` and `404.html`.
  Never edit the generated HTML in `en/`, `it/`, `de/` or `index.html` by hand.
- Design: `assets/style.css`; small script: `assets/site.js`.
- Pictures: `assets/img/` with fixed file names (see `IMAGES.md`). A missing picture
  falls back to the drawn placeholder from `content/motifs.json`.
- `_config.yml` keeps working files (`content/`, `build.py`, these notes) off the live site.
- An article with an empty `body` gets a "noindex" page and is left out of the
  sitemap. Writing its body in all three languages and rebuilding makes it indexable.

## Rules

- This repository is PUBLIC. Never add passwords, API keys, tokens, `.env` files,
  manuscripts or unpublished book material. The book lives in a separate, private
  repository (`almost`) that this project must never reference or copy from.
- Static site only: HTML, CSS, a little JavaScript, Python stdlib for `build.py`.
  No frameworks, no server code, no npm dependencies.
- Never add a `.nojekyll` file: it would publish `.devcontainer` and `.claude`.
- Keep `CNAME` (one line: `cristianoborrelli.com`) and `robots.txt` in the root.
- Keep slugs stable once an article is published (they are its URL).

## Content

- Three languages: English, Italian, German. Every article exists in all three.
- History articles state what the ancient sources say, where they are silent and
  what modern scholars conjecture, and label each clearly. Cite sources
  (Suetonius, Tacitus, Cassius Dio, Josephus, inscriptions, named modern authors).
  Never invent sources, authors or quotations.
- No spoilers of the novels' plots.

## Preview

Run `python3 build.py && python3 -m http.server 8000` and open the forwarded port 8000.

## SEO
- Page titles and descriptions for the homepage, author page and section pages are in `content/pages.json` → `seo` (keep descriptions under ~155 characters).
- Book facts for Google (ISBN, ASIN, date, pages, author links) go in `content/pages.json` → `book_meta`; empty fields are left out.
- `content/lastmod.json` is written by `build.py`: it keeps each page's first and last-changed date. Commit it; do not edit by hand.
- `build.py` also writes `llms.txt`, a plain summary of the site for AI systems.
