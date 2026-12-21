#!/usr/bin/env python3
"""Build the static site for cristianoborrelli.com.

Edit the files in content/, then run:  python3 build.py
It writes the HTML pages, sitemap.xml and 404.html into this folder.
Python standard library only. Do not edit the generated HTML by hand.
"""
import json, html, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).parent
C = ROOT / "content"
LANGS = ["en", "it", "de"]
SITE = json.loads((C / "site.json").read_text(encoding="utf-8"))
ARTS = json.loads((C / "articles.json").read_text(encoding="utf-8"))
FACTS = json.loads((C / "factchecks.json").read_text(encoding="utf-8"))
SHORTS = json.loads((C / "shorts.json").read_text(encoding="utf-8"))
MOTIFS = json.loads((C / "motifs.json").read_text(encoding="utf-8"))
_cr = C / "credits.json"
CREDITS = json.loads(_cr.read_text(encoding="utf-8")) if _cr.is_file() else {}
PAL = SITE["palette"]
DOMAIN = SITE["domain"].rstrip("/")
TODAY = datetime.date.today().isoformat()
OG_LOCALE = {"en": "en_US", "it": "it_IT", "de": "de_DE"}
e = lambda s: html.escape(str(s), quote=True)


# Texts used if content/site.json doesn't define them (yet)
DEFAULT_UI = {
    "bannerAlt": {"en": "Cristiano Borrelli, ALMOST: Antonia Caenis narrates the rise of Vespasian",
                  "it": "Cristiano Borrelli, QUASI: Antonia Caenis narra l'ascesa di Vespasiano",
                  "de": "Cristiano Borrelli, ALMOST: Antonia Caenis erzählt vom Aufstieg Vespasians"},
}


def ui(lang, key):
    return (SITE["ui"][lang].get(key) or DEFAULT_UI.get(key, {}).get(lang)
            or SITE["ui"]["en"].get(key, ""))


# ---------- URLs ----------
def home_path(lang):
    return "/" if lang == "en" else f"/{lang}/"


def art_path(a, lang):
    return f"/{lang}/{a[lang]['slug']}/"


def has_body(a, lang):
    return bool(a[lang].get("body", "").strip())


# ---------- pictures ----------
IMG = ROOT / "assets" / "img"
EXTS = (".webp", ".jpg", ".jpeg", ".png")


def find_image(folder, name):
    """Return the site path of assets/img/<folder>/<name>.<ext>, or None if there is no such picture."""
    for ext in EXTS:
        p = IMG / folder / f"{name}{ext}"
        if p.is_file():
            return "/" + p.relative_to(ROOT).as_posix()
    return None


def thumb(motif, pal, uid, img=None, alt="", eager=False):
    """A real picture if one exists, otherwise the drawn placeholder."""
    if img:
        load = "eager" if eager else "lazy"
        return f'<img src="{img}" alt="{e(alt)}" loading="{load}" decoding="async">'
    c = PAL.get(pal, PAL["power"])
    gid = f"g{uid}"
    return (f'<svg viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c[0]}"/>'
            f'<stop offset="1" stop-color="{c[1]}"/></linearGradient></defs>'
            f'<rect width="320" height="200" fill="url(#{gid})"/>{MOTIFS.get(motif, "")}</svg>')


def art_img(a, lang, uid, eager=False):
    alt = a[lang].get("image_alt") or a[lang]["title"]
    return thumb(a["motif"], a["category"], uid, find_image("articles", a["id"]), alt, eager)


# ---------- shared parts ----------
def head(lang, title, desc, path, alternates, og_type="website", jsonld=None, noindex=False, image=None):
    url = DOMAIN + path
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAIN}{p}">' for l, p in alternates.items())
    if "en" in alternates:
        alt += f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{alternates["en"]}">'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ""
    image = image or find_image("", f"og-{lang}") or find_image("", "og-default")
    og_img = (f'<meta property="og:image" content="{DOMAIN}{image}">'
              f'<meta name="twitter:card" content="summary_large_image">') if image else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{url}">
{alt}
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="ALMOST">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
{og_img}
<meta name="author" content="{e(SITE['author'])}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&family=Source+Sans+3:wght@400;600&display=swap">
<link rel="stylesheet" href="/assets/style.css">
{ld}
</head>
<body>"""


def header(lang, alternates):
    cats = ui(lang, "cats")
    hp = home_path(lang)
    btns = "".join(
        f'<a href="{alternates.get(l, home_path(l))}" hreflang="{l}" lang="{l}"'
        f'{" aria-current=\"true\"" if l == lang else ""}>{l.upper()}</a>' for l in LANGS)
    nav = "".join(f'<a href="{hp}#{k}">{e(v)}</a>' for k, v in cats.items())
    nav += (f'<a href="{hp}#shorts">{e(ui(lang, "nShorts"))}</a>'
            f'<a href="{hp}#facts">{e(ui(lang, "nFacts"))}</a>'
            f'<a href="{hp}#clio">{e(ui(lang, "nClio"))}</a>')
    return f"""<header>
  <div class="wrap top">
    <a class="logo" href="{hp}">ALMOST<small>{e(ui(lang, "tag"))}</small></a>
    <nav class="lang" aria-label="Language">{btns}</nav>
  </div>
  <nav class="nav" aria-label="Sections"><div class="wrap">{nav}</div></nav>
</header>"""


def book_links(lang):
    """Links for this language; empty fields fall back to English."""
    links = SITE.get("book_links", {})
    own, en = links.get(lang, {}), links.get("en", {})
    return {k: (own.get(k) or en.get(k) or "") for k in ("kindle", "paperback")}


def promo(lang):
    bl = book_links(lang)
    cov = find_image("", f"cover-{lang}") or find_image("", "cover-en")
    cover_html = (f'<img class="bk" src="{cov}" alt="{e(ui(lang, "p1h"))}" width="300" height="398" loading="lazy">'
                  if cov else '<div class="bk">ALMOST</div>')
    buttons = "".join(
        f'<a class="btn{" alt" if k == "paperback" else ""}" href="{e(bl[k])}" rel="noopener">{e(ui(lang, label))}</a>'
        for k, label in (("kindle", "buy"), ("paperback", "buyPb")) if bl[k].startswith("http"))
    return f"""<section class="promo" aria-label="Book">
  <div class="wrap">
    {cover_html}
    <div><h2>{e(ui(lang, "p1h"))}</h2><p>{e(ui(lang, "p1p"))}</p></div>
    <div class="buy">{buttons}</div>
  </div>
</section>"""


def footer(lang):
    return f"""<footer><div class="wrap"><span>© {datetime.date.today().year} ALMOST · {e(SITE['author'])}</span>
<span>{e(ui(lang, "footSrc") or "Historical notes cite Suetonius, Tacitus, Cassius Dio and Josephus.")}</span></div></footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def meta_line(a, lang):
    return f'{a["minutes"]} {e(ui(lang, "min"))}'


# ---------- home page ----------
def home(lang):
    cats = ui(lang, "cats")
    alts = {l: home_path(l) for l in LANGS}
    by_id = {a["id"]: a for a in ARTS}
    f = by_id[SITE["featured"]]
    lead = (f'<a class="lead" href="{art_path(f, lang)}"><span class="thumb">{art_img(f, lang, "lead", eager=True)}</span>'
            f'<p class="cat">{e(cats[f["category"]])}</p><h1>{e(f[lang]["title"])}</h1><p>{e(f[lang]["excerpt"])}</p>'
            f'<p class="rt">{meta_line(f, lang)}</p></a>')
    side = "".join(
        f'<a class="mini" href="{art_path(x, lang)}"><span class="thumb">{art_img(x, lang, "s" + x["id"])}</span>'
        f'<span><span class="cat">{e(cats[x["category"]])}</span><h3>{e(x[lang]["title"])}</h3>'
        f'<span class="rt">{meta_line(x, lang)}</span></span></a>' for x in (by_id[i] for i in SITE["side"]))
    secs = ""
    for k, name in cats.items():
        items = [a for a in ARTS if a["category"] == k]
        if not items:
            continue
        b = items[0]
        rest = "".join(f'<li><a href="{art_path(x, lang)}">{e(x[lang]["title"])}</a></li>' for x in items[1:])
        secs += (f'<section class="sec" id="{k}"><h2>{e(name)}</h2><a class="big" href="{art_path(b, lang)}">'
                 f'<span class="thumb">{art_img(b, lang, "c" + b["id"])}</span>'
                 f'<h3>{e(b[lang]["title"])}</h3><p>{e(b[lang]["excerpt"])}</p><span class="rt">{meta_line(b, lang)}</span></a>'
                 f'<ul>{rest}</ul></section>')
    reel = "".join(
        f'<div class="short"><div class="v">{thumb(s["motif"], "women", f"r{i}", find_image("shorts", str(i + 1)), s[lang])}'
        f'<svg class="play" viewBox="0 0 160 284" aria-hidden="true"><circle cx="80" cy="142" r="26" fill="rgba(0,0,0,.45)"/>'
        f'<path d="M72 128l22 14-22 14z" fill="#fff"/></svg></div><h3>{e(s[lang])}</h3></div>' for i, s in enumerate(SHORTS))
    vcol = {"legend": "#a3241a", "unc": "#9a6a12", "unp": "#4a3d6a"}
    facts = "".join(
        f'<div class="fc"><span class="thumb">{thumb(x["motif"], "fact", "f" + x["id"], find_image("facts", x["id"]), x[lang]["title"])}</span>'
        f'<span class="vd" style="background:{vcol.get(x["verdict"], "#444")}">{e(ui(lang, "v")[x["verdict"]])}</span>'
        f'<h3>{e(x[lang]["title"])}</h3><p>{e(x[lang]["text"])}</p></div>' for x in FACTS)
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "ALMOST", "url": DOMAIN + home_path(lang),
          "inLanguage": lang, "author": {"@type": "Person", "name": SITE["author"]}}
    page = head(lang, ui(lang, "homeTitle"), ui(lang, "homeDesc"), home_path(lang), alts, jsonld=ld)
    page += header(lang, alts)
    ban = find_image("", f"banner-{lang}") or find_image("", "banner-en")
    banner = (f'<section class="banner wrap"><img src="{ban}" alt="{e(ui(lang, "bannerAlt"))}" width="2400" height="652" '
              f'fetchpriority="high"></section>') if ban else ""
    page += f"""<main>
{banner}
<section class="wrap feat" aria-label="Featured">{lead}<div class="stack3">{side}</div></section>
{promo(lang)}
<div class="wrap secs">{secs}</div>
<section id="shorts"><div class="wrap">
  <h2>{e(ui(lang, "shT"))}</h2><p class="sub">{e(ui(lang, "shS"))}</p>
  <div class="reel" id="reel" tabindex="0">{reel}</div>
  <div class="sbar"><button id="prev" type="button" aria-label="Previous">‹</button><button id="next" type="button" aria-label="Next">›</button></div>
  <p class="note">{e(ui(lang, "shN"))}</p>
</div></section>
<section id="facts" class="wrap"><h2>{e(ui(lang, "fcT"))}</h2><div class="fg">{facts}</div></section>
<section id="clio"><div class="wrap">
  <div class="thumb clioart">{thumb("tablet", "women", "clio", find_image("", "clio"), "Clio")}</div>
  <div><h2>{e(ui(lang, "clT"))}</h2><p>{e(ui(lang, "clP"))}</p></div>
</div></section>
<section id="news"><div class="wrap"><div><h2>{e(ui(lang, "nwT"))}</h2><p>{e(ui(lang, "nwP"))}</p></div></div></section>
</main>"""
    page += footer(lang)
    return page


# ---------- article page ----------
def article(a, lang):
    t = a[lang]
    cats = ui(lang, "cats")
    alts = {l: art_path(a, l) for l in LANGS}
    full = has_body(a, lang)
    url = DOMAIN + art_path(a, lang)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": t["title"], "description": t["excerpt"],
          "inLanguage": lang, "url": url, "mainEntityOfPage": url,
          "author": {"@type": "Person", "name": SITE["author"]},
          "publisher": {"@type": "Person", "name": SITE["author"]}}
    body = t["body"] if full else f'<p class="stub">{e(ui(lang, "stub"))}</p>'
    src = f'<p class="src"><b>{e(ui(lang, "src"))}:</b> {e(t["sources"])}</p>' if full and t.get("sources") else ""
    c = CREDITS.get(a["id"], {})
    ctext = c.get(lang) or c.get("en") if isinstance(c, dict) else ""
    credit = f'<p class="credit">{e(ctext)}</p>' if ctext and find_image("articles", a["id"]) else ""
    rel = [x for x in ARTS if x["category"] == a["category"] and x["id"] != a["id"]]
    related = "".join(f'<li><a href="{art_path(x, lang)}">{e(x[lang]["title"])}</a></li>' for x in rel)
    page = head(lang, f'{t["title"]} | ALMOST', t["excerpt"], art_path(a, lang), alts, "article", ld, noindex=not full,
                image=find_image("articles", a["id"]))
    page += header(lang, alts)
    page += f"""<main class="wrap article">
<article class="in">
  <a class="back" href="{home_path(lang)}">{e(ui(lang, "back"))}</a>
  <p class="cat"><a href="{home_path(lang)}#{a['category']}">{e(cats[a['category']])}</a> · <span class="rt">{meta_line(a, lang)}</span></p>
  <h1>{e(t['title'])}</h1>
  <p class="standfirst">{e(t['excerpt'])}</p>
  <div class="thumb wide">{art_img(a, lang, 'a', eager=True)}</div>
  {credit}
  <div class="body">{body}</div>
  {src}
</article>
<aside class="in related"><h2>{e(ui(lang, "related"))} {e(cats[a['category']])}</h2><ul>{related}</ul></aside>
</main>
{promo(lang)}"""
    page += footer(lang)
    return page


def not_found():
    lang = "en"
    page = head(lang, ui(lang, "notfound") + " | ALMOST", ui(lang, "notfoundP"), "/404.html", {}, noindex=True)
    page += header(lang, {})
    links = " · ".join(f'<a href="{home_path(l)}">{e(ui(l, "home"))} ({l.upper()})</a>' for l in LANGS)
    page += f'<main class="wrap article"><div class="in"><h1>{e(ui(lang, "notfound"))}</h1><p>{e(ui(lang, "notfoundP"))}</p><p>{links}</p></div></main>'
    page += footer(lang)
    return page


def sitemap():
    rows = []

    def entry(paths):
        for l, p in paths.items():
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{DOMAIN}{v}"/>' for k, v in paths.items())
            rows.append(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{TODAY}</lastmod>{alts}</url>")

    entry({l: home_path(l) for l in LANGS})
    for a in ARTS:
        langs = [l for l in LANGS if has_body(a, l)]
        if langs:
            entry({l: art_path(a, l) for l in langs})
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


def write(path, text):
    p = ROOT / path.lstrip("/")
    if path.endswith("/"):
        p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    # Build everything in memory first: if anything fails, no file is touched.
    pages = {}
    for l in LANGS:
        pages[home_path(l)] = home(l)
        for a in ARTS:
            pages[art_path(a, l)] = article(a, l)
    pages["/404.html"] = not_found()
    pages["/sitemap.xml"] = sitemap()
    # Only now remove old language folders (so deleted articles disappear) and write.
    for l in LANGS:
        d = ROOT / l
        if d.is_dir():
            shutil.rmtree(d)
    for path, text in pages.items():
        write(path, text)
    n = len(pages) - 2
    indexed = sum(1 for a in ARTS for l in LANGS if has_body(a, l)) + len(LANGS)
    print(f"Built {n} pages ({indexed} in the sitemap, the rest marked noindex until their text is written).")


if __name__ == "__main__":
    main()
