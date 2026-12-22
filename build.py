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
PAGES = json.loads((C / "pages.json").read_text(encoding="utf-8"))
# Article texts can live in their own file, content/articles/<id>.json.
# Anything there (body, sources, captions...) is added on top of articles.json.
for _a in ARTS:
    _f = C / "articles" / f"{_a['id']}.json"
    if _f.exists():
        _x = json.loads(_f.read_text(encoding="utf-8"))
        for _k, _v in _x.items():
            if _k in LANGS:
                _a[_k].update(_v)
            elif not _k.startswith("_"):
                _a[_k] = _v

_cr = C / "credits.json"
CREDITS = json.loads(_cr.read_text(encoding="utf-8")) if _cr.is_file() else {}
PAL = SITE["palette"]
DOMAIN = SITE["domain"].rstrip("/")
TODAY = datetime.date.today().isoformat()
OG_LOCALE = {"en": "en_US", "it": "it_IT", "de": "de_DE"}
e = lambda s: html.escape(str(s), quote=True)


# Texts used if content/site.json doesn't define them (yet)
DEFAULT_UI = {
    "nBook": {"en": "The Book", "it": "Il libro", "de": "Das Buch"},
    "nAuthor": {"en": "The Author", "it": "L'autore", "de": "Der Autor"},
    "nAsk": {"en": "Ask the Archeologist", "it": "Chiedi all'archeologo", "de": "Frag den Archäologen"},
    "navCats": {"en": {"women": "Women of Rome", "power": "Emperors & Power", "life": "Daily Life"},
                "it": {"women": "Donne di Roma", "power": "Imperatori e potere", "life": "Vita quotidiana"},
                "de": {"women": "Frauen Roms", "power": "Kaiser & Macht", "life": "Alltag"}},
    "catIntro": {"en": {"women": "The women behind the emperors: what the sources say, where they fall silent, and what historians have guessed since.",
                        "power": "Tiberius, Sejanus, Caligula, Claudius and Vespasian: power in Rome from AD 31 to AD 75.",
                        "life": "How ordinary Romans lived, ate, wrote and travelled, and the places where the story happens."},
                 "it": {"women": "Le donne dietro gli imperatori: cosa dicono le fonti, dove tacciono e cosa hanno ipotizzato gli storici.",
                        "power": "Tiberio, Seiano, Caligola, Claudio e Vespasiano: il potere a Roma dal 31 al 75 d.C.",
                        "life": "Come vivevano, mangiavano, scrivevano e viaggiavano i Romani comuni, e i luoghi in cui si svolge la storia."},
                 "de": {"women": "Die Frauen hinter den Kaisern: was die Quellen sagen, wo sie schweigen und was Historiker seitdem vermuten.",
                        "power": "Tiberius, Sejan, Caligula, Claudius und Vespasian: Macht in Rom von 31 bis 75 n. Chr.",
                        "life": "Wie einfache Römer lebten, aßen, schrieben und reisten, und die Orte, an denen die Geschichte spielt."}},
    "askT": {"en": "Ask the Archeologist: coming soon", "it": "Chiedi all'archeologo: in arrivo", "de": "Frag den Archäologen: demnächst"},
    "askP": {"en": "Soon you will be able to ask our guide Clio anything about Rome. She answers from Suetonius, Tacitus, Cassius Dio and Josephus, and says clearly when a story is a later guess. Until then, watch the Shorts.",
             "it": "Presto potrai chiedere alla nostra guida Clio qualsiasi cosa su Roma. Risponde da Svetonio, Tacito, Cassio Dione e Giuseppe Flavio, e dice chiaramente quando una storia è un'ipotesi posteriore. Nel frattempo, guarda gli Shorts.",
             "de": "Bald kannst du unsere Führerin Clio alles über Rom fragen. Sie antwortet aus Sueton, Tacitus, Cassius Dio und Josephus und sagt klar, wann eine Geschichte eine spätere Vermutung ist. Bis dahin: die Shorts."},
    "authorPhoto": {"en": "Cristiano Borrelli at the helm of a sailing boat", "it": "Cristiano Borrelli al timone di una barca a vela", "de": "Cristiano Borrelli am Steuer eines Segelboots"},
    "heroAlt": {"en": "Panorama of ancient Rome", "it": "Panorama dell'antica Roma", "de": "Panorama des antiken Rom"},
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


SLUGS = {
    "author": {"en": "author", "it": "autore", "de": "autor"},
    "women": {"en": "women-of-rome", "it": "donne-di-roma", "de": "frauen-roms"},
    "power": {"en": "emperors-and-power", "it": "imperatori-e-potere", "de": "kaiser-und-macht"},
    "life": {"en": "daily-life", "it": "vita-quotidiana", "de": "alltag"},
    "facts": {"en": "fact-checks", "it": "verifiche", "de": "faktenchecks"},
    "ask": {"en": "ask-the-archeologist", "it": "chiedi-all-archeologo", "de": "frag-den-archaeologen"},
}
NAV_CATS = ["women", "power", "life"]
# "places" articles are shown under Daily Life
CAT_OF = lambda a: "life" if a["category"] == "places" else a["category"]


def page_path(key, lang):
    return f"/{lang}/{SLUGS[key][lang]}/"


def page_alts(key):
    return {l: page_path(key, l) for l in LANGS}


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


def header(lang, alternates, active=None):
    hp = home_path(lang)
    btns = "".join(
        f'<a href="{alternates.get(l, home_path(l))}" hreflang="{l}" lang="{l}"'
        f'{" aria-current=\"true\"" if l == lang else ""}>{l.upper()}</a>' for l in LANGS)
    items = [("book", hp, ui(lang, "nBook")), ("author", page_path("author", lang), ui(lang, "nAuthor"))]
    items += [(k, page_path(k, lang), ui(lang, "navCats")[k]) for k in NAV_CATS]
    items += [("facts", page_path("facts", lang), ui(lang, "nFacts")), ("ask", page_path("ask", lang), ui(lang, "nAsk"))]
    nav = "".join(f'<a href="{p}"{" aria-current=\"page\"" if k == active else ""}>{e(t)}</a>' for k, p, t in items)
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


def buy_buttons(lang, vertical=False):
    bl = book_links(lang)
    return "".join(
        f'<a class="btn {"kindle" if k == "kindle" else "paper"}" href="{e(bl[k])}" rel="noopener">{e(ui(lang, label))}</a>'
        for k, label in (("kindle", "buy"), ("paperback", "buyPb")) if bl[k].startswith("http"))


def cover_src(lang):
    return find_image("", f"cover-{lang}") or find_image("", "cover-en")


def promo(lang):
    cov = cover_src(lang)
    n = PAGES["book"][lang].get("promo_note", "")
    note = f'<p class="note">{e(n)}</p>' if n else ""
    cover_html = (f'<img class="bk" src="{cov}" alt="{e(PAGES["book"][lang]["title"])}" width="300" height="398" loading="lazy">'
                  if cov else '<div class="bk">ALMOST</div>')
    return f"""<section class="promo" aria-label="Book">
  <div class="wrap">
    <a href="{home_path(lang)}">{cover_html}</a>
    <div><h2>{e(PAGES["book"][lang]["title"])}</h2><p>{e(PAGES["book"][lang].get("promo") or ui(lang, "p1p"))}</p>{note}</div>
    <div class="buy">{buy_buttons(lang)}</div>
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


# ---------- home page = the book ----------
def card(a, lang):
    return (f'<a class="card" href="{art_path(a, lang)}"><span class="thumb">{art_img(a, lang, "k" + a["id"])}</span>'
            f'<h3>{e(a[lang]["title"])}</h3><p>{e(a[lang]["excerpt"])}</p>'
            f'<span class="rt">{meta_line(a, lang)}</span></a>')


def home(lang):
    bk = PAGES["book"][lang]
    alts = {l: home_path(l) for l in LANGS}
    hero = find_image("", "hero-rome")
    cov = cover_src(lang)
    paras = bk["paras"]
    blurb = f'<p class="hook">{e(paras[0])}</p>' + "".join(f"<p>{e(p)}</p>" for p in paras[1:])
    bl = book_links(lang)
    ld = {"@context": "https://schema.org", "@type": "Book", "name": bk["title"], "inLanguage": lang,
          "author": {"@type": "Person", "name": SITE["author"], "url": DOMAIN + page_path("author", lang)},
          "url": DOMAIN + home_path(lang), "description": " ".join(paras[:2])}
    if cov:
        ld["image"] = DOMAIN + cov
    same = [u for u in bl.values() if u.startswith("http")]
    if same:
        ld["sameAs"] = same
    page = head(lang, f'{bk["title"]} | {SITE["author"]}', paras[0] + " " + paras[1], home_path(lang), alts, "book", ld)
    page += header(lang, alts, "book")
    page += "<main>"
    if hero:
        page += f'<section class="hero"><img src="{hero}" alt="{e(ui(lang, "heroAlt"))}" width="2048" height="295" fetchpriority="high"></section>'
    page += f"""<section class="wrap book">
  <img class="cover" src="{cov}" alt="{e(bk['title'])}" width="300" height="398">
  <div class="blurb"><h1 class="sr">{e(bk['title'])}</h1>{blurb}</div>
  <div class="buycol">{buy_buttons(lang, True)}</div>
</section>
</main>"""
    page += footer(lang)
    return page


def author_page(lang):
    a = PAGES["author"][lang]
    alts = page_alts("author")
    photo = find_image("", "author")
    body = "".join(f"<p>{e(p)}</p>" for p in a["paras"])
    ld = {"@context": "https://schema.org", "@type": "Person", "name": SITE["author"], "url": DOMAIN + page_path("author", lang)}
    page = head(lang, f'{a["title"]} | {SITE["author"]}', " ".join(a["paras"][:2]), page_path("author", lang), alts, "profile", ld)
    page += header(lang, alts, "author")
    pic = f'<img class="photo" src="{photo}" alt="{e(ui(lang, "authorPhoto"))}" width="800" height="1193">' if photo else ""
    page += f'<main><section class="wrap author">{pic}<div><h1>{e(SITE["author"])}</h1>{body}</div></section></main>'
    page += promo(lang)
    page += footer(lang)
    return page


def category_page(key, lang):
    name = ui(lang, "navCats")[key]
    intro = ui(lang, "catIntro")[key]
    items = sorted((a for a in ARTS if CAT_OF(a) == key), key=lambda a: not has_body(a, lang))  # finished articles first
    alts = page_alts(key)
    page = head(lang, f"{name} | ALMOST", intro, page_path(key, lang), alts)
    page += header(lang, alts, key)
    page += (f'<main class="wrap listing"><h1>{e(name)}</h1><p class="lead">{e(intro)}</p>'
             f'<div class="cards">{"".join(card(a, lang) for a in items)}</div></main>')
    page += promo(lang)
    page += footer(lang)
    return page


def facts_page(lang):
    alts = page_alts("facts")
    vcol = {"legend": "#a3241a", "unc": "#9a6a12", "unp": "#4a3d6a"}
    cards = "".join(
        f'<div class="fc"><span class="thumb">{thumb(x["motif"], "fact", "f" + x["id"], find_image("facts", x["id"]), x[lang]["title"])}</span>'
        f'<span class="vd" style="background:{vcol.get(x["verdict"], "#444")}">{e(ui(lang, "v")[x["verdict"]])}</span>'
        f'<h3>{e(x[lang]["title"])}</h3><p>{e(x[lang]["text"])}</p></div>' for x in FACTS)
    t = ui(lang, "fcT")
    page = head(lang, f"{t} | ALMOST", t, page_path("facts", lang), alts)
    page += header(lang, alts, "facts")
    page += f'<main class="wrap listing"><h1>{e(t)}</h1><div class="fg">{cards}</div></main>'
    page += promo(lang)
    page += footer(lang)
    return page


def ask_page(lang):
    alts = page_alts("ask")
    reel = "".join(
        f'<div class="short"><div class="v">{thumb(s["motif"], "women", f"r{i}", find_image("shorts", str(i + 1)), s[lang])}'
        f'<svg class="play" viewBox="0 0 160 284" aria-hidden="true"><circle cx="80" cy="142" r="26" fill="rgba(0,0,0,.45)"/>'
        f'<path d="M72 128l22 14-22 14z" fill="#fff"/></svg></div><h3>{e(s[lang])}</h3></div>' for i, s in enumerate(SHORTS))
    page = head(lang, f'{ui(lang, "nAsk")} | ALMOST', ui(lang, "askP"), page_path("ask", lang), alts)
    page += header(lang, alts, "ask")
    page += f"""<main>
<section id="clio"><div class="wrap">
  <div class="thumb clioart">{thumb("tablet", "women", "clio", find_image("", "clio"), "Clio")}</div>
  <div><h1>{e(ui(lang, "askT"))}</h1><p>{e(ui(lang, "askP"))}</p></div>
</div></section>
<section id="shorts"><div class="wrap">
  <h2>{e(ui(lang, "shT"))}</h2><p class="sub">{e(ui(lang, "shS"))}</p>
  <div class="reel" id="reel" tabindex="0">{reel}</div>
  <div class="sbar"><button id="prev" type="button" aria-label="Previous">‹</button><button id="next" type="button" aria-label="Next">›</button></div>
  <p class="note">{e(ui(lang, "shN"))}</p>
</div></section>
</main>"""
    page += footer(lang)
    return page


# ---------- article page ----------
def compare_html(a, lang):
    """'Then and now' pair: two pictures side by side with captions."""
    figs = []
    for item in a.get("compare", []):
        src = find_image("articles", item["img"])
        if not src:
            continue
        cap = item["caption"][lang]
        credit = item.get("credit", {}).get(lang, "")
        figs.append(f'<figure><img src="{src}" alt="{e(cap)}" width="1200" height="900" loading="lazy">'
                    f'<figcaption>{e(cap)}{(" · " + e(credit)) if credit else ""}</figcaption></figure>')
    return f'<div class="compare">{"".join(figs)}</div>' if figs else ""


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
    body = t["body"].replace("[[compare]]", compare_html(a, lang)) if full else f'<p class="stub">{e(ui(lang, "stub"))}</p>'
    src = f'<p class="src"><b>{e(ui(lang, "src"))}:</b> {e(t["sources"])}</p>' if full and t.get("sources") else ""
    c = CREDITS.get(a["id"], {})
    ctext = c.get(lang) or c.get("en") if isinstance(c, dict) else ""
    credit = f'<p class="credit">{e(ctext)}</p>' if ctext and find_image("articles", a["id"]) else ""
    rel = [x for x in ARTS if CAT_OF(x) == CAT_OF(a) and x["id"] != a["id"]]
    related = "".join(f'<li><a href="{art_path(x, lang)}">{e(x[lang]["title"])}</a></li>' for x in rel)
    page = head(lang, f'{t["title"]} | ALMOST', t["excerpt"], art_path(a, lang), alts, "article", ld, noindex=not full,
                image=find_image("articles", a["id"]))
    page += header(lang, alts, CAT_OF(a))
    page += f"""<main class="wrap article">
<article class="in">
  <a class="back" href="{page_path(CAT_OF(a), lang)}">← {e(ui(lang, "navCats")[CAT_OF(a)])}</a>
  <p class="cat"><a href="{page_path(CAT_OF(a), lang)}">{e(ui(lang, "navCats")[CAT_OF(a)])}</a> · <span class="rt">{meta_line(a, lang)}</span></p>
  <h1>{e(t['title'])}</h1>
  <p class="standfirst">{e(t['excerpt'])}</p>
  <div class="thumb wide">{art_img(a, lang, 'a', eager=True)}</div>
  {credit}
  <div class="body">{body}</div>
  {src}
</article>
<aside class="in related"><h2>{e(ui(lang, "related"))} {e(ui(lang, "navCats")[CAT_OF(a)])}</h2><ul>{related}</ul></aside>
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
    for k in SLUGS:
        entry(page_alts(k))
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
        pages[page_path("author", l)] = author_page(l)
        for k in NAV_CATS:
            pages[page_path(k, l)] = category_page(k, l)
        pages[page_path("facts", l)] = facts_page(l)
        pages[page_path("ask", l)] = ask_page(l)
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
    indexed = sum(1 for a in ARTS for l in LANGS if has_body(a, l)) + len(LANGS) * (1 + len(SLUGS))
    print(f"Built {n} pages ({indexed} in the sitemap, the rest marked noindex until their text is written).")


if __name__ == "__main__":
    main()
