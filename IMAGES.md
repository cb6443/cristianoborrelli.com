# Pictures for the website

Drop a picture into the right folder with the right file name, run `python3 build.py`, and it replaces the drawn placeholder everywhere that item appears. Delete the file to get the placeholder back.

Formats: `.webp` (best), `.jpg` or `.png`. Keep each file under about 300 KB.

## Articles: `assets/img/articles/<file>`

Landscape 16:9, 1600 × 900 px. The picture is cropped to square in small thumbnails, so keep the subject in the centre. It is also the preview image when the article is shared on social media.

| File name | Article | Category |
|---|---|---|
| `wife.webp` | Almost a wife: why Vespasian couldn't marry Caenis | women |
| `antonia.webp` | Antonia Minor, the mother who refused a title | women |
| `livilla.webp` | Livilla and Sejanus: a poisoning revealed | women |
| `letter.webp` | The woman who forgot nothing | women |
| `capri.webp` | Why Tiberius ruled the empire from a cliff | power |
| `epistula.webp` | The long letter that destroyed Sejanus | power |
| `pallas.webp` | Pallas: from Antonia's slave to Claudius's treasurer | power |
| `caligula.webp` | Caligula on Capri: a young heir under watch | power |
| `castra.webp` | The Castra Praetoria: Sejanus's fortress in Rome | places |
| `jovis.webp` | Visiting Villa Jovis today | places |
| `alex.webp` | Alexandria, the granary of Rome | places |
| `wax.webp` | How Romans wrote: wax tablets and the stylus | life |
| `subura.webp` | Fast food in the Subura | life |
| `circus.webp` | Greens, Blues, Reds and Whites | life |

## Shorts covers: `assets/img/shorts/<file>`

Portrait 9:16, 1080 × 1920 px.

| File name | Short |
|---|---|
| `1.webp` | Who was Caenis? |
| `2.webp` | Why Capri? |
| `3.webp` | Could a freedwoman marry a senator? |
| `4.webp` | The fall of Sejanus in one minute |
| `5.webp` | What did Romans eat on the street? |
| `6.webp` | Who was Pallas? |

## Fact checks: `assets/img/facts/<file>`

Landscape 16:10, 1200 × 750 px.

| File name | Fact check |
|---|---|
| `pula.webp` | Did Vespasian build Pula's arena for Caenis? |
| `memory.webp` | Did Caenis really memorise the letter? |
| `istria.webp` | Was Caenis born in Istria? |

## Other pictures: `assets/img/<file>`

| File name | Where | Size |
|---|---|---|
| `clio.webp` | Ask Clio section on the homepage | 4:3, 1200 × 900 px |
| `og-default.webp` | Preview image when the homepage is shared | 1200 × 630 px |

## Alt text

Each picture gets the article title as its description for screen readers and Google. For a better one, add `"image_alt": "..."` to that article's `en`, `it` and `de` blocks in `content/articles.json`.

## Book and author pages
- `assets/img/hero-rome.webp`: panorama strip under the menu on the homepage (about 2048×295, wide and low).
- `assets/img/author.webp`: author photo on the Author page (portrait, about 800×1200).
- Book blurb and author bio texts are in `content/pages.json`.

## Share pictures and large covers (for Google and link previews)
- `assets/img/og/<article-id>.jpg` – 1200×675 JPG copy of each article picture, used when a link is shared (some apps do not show WebP).
- `assets/img/cover-large-en.jpg`, `cover-large-it.jpg` – 1200 px wide covers for Google's book data.
