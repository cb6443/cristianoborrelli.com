# cristianoborrelli.com

Author website and Roman history magazine that promotes the ALMOST novel series
(Antonia Caenis, Imperial Rome, AD 31–75). Live at https://cristianoborrelli.com
via GitHub Pages from this repository (branch `main`, root folder).

## Rules

- This repository is PUBLIC. Never add passwords, API keys, tokens, `.env` files,
  manuscripts or unpublished book material. The book lives in a separate, private
  repository (`almost`) that this project must never reference or copy from.
- Plain static site: HTML, CSS and JavaScript only. No build step, no frameworks,
  no server code. Every file in the root is published, except dot-folders.
- Never add a `.nojekyll` file: it would publish `.devcontainer` and `.claude`.
- Keep `CNAME` (one line: `cristianoborrelli.com`), `robots.txt` and `sitemap.xml`
  in the root. Update `sitemap.xml` whenever a page is added or removed.

## Content

- Three languages: English, Italian, German. Every article exists in all three.
- History articles state what the ancient sources say, where they are silent and
  what modern scholars conjecture, and label each clearly. Cite sources
  (Suetonius, Tacitus, Cassius Dio, Josephus, inscriptions, named modern authors).
  Never invent sources, authors or quotations.
- No spoilers of the novels' plots.

## Preview

Run `python3 -m http.server 8000` in this folder and open the forwarded port 8000.
