#!/usr/bin/env python3
"""Build the static site for cristianoborrelli.com.

Edit the files in content/, then run:  python3 build.py
It writes the HTML pages, sitemap.xml and 404.html into this folder.
Python standard library only. Do not edit the generated HTML by hand.
"""
import json, html, re, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).parent
C = ROOT / "content"
LANGS = ["en", "it", "de"]
SITE = json.loads((C / "site.json").read_text(encoding="utf-8"))
ARTS = json.loads((C / "articles.json").read_text(encoding="utf-8"))
FACTS = json.loads((C / "factchecks.json").read_text(encoding="utf-8"))
SHORTS = json.loads((C / "shorts.json").read_text(encoding="utf-8"))
_cl = C / "clio.json"
CLIO = json.loads(_cl.read_text(encoding="utf-8")) if _cl.exists() else {"enabled": False}
LEGAL = json.loads((C / "legal.json").read_text(encoding="utf-8"))
LEGAL_SLUGS = {"en": "legal", "it": "note-legali", "de": "impressum"}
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

# A fact check can have a full text too, in content/articles/<id>.json (same format as articles,
# plus a "slug" for each language). It then gets its own page, linked from its card.
for _x in FACTS:
    _f = C / "articles" / f"{_x['id']}.json"
    if _f.exists():
        _d = json.loads(_f.read_text(encoding="utf-8"))
        _a = {"id": _x["id"], "category": "facts", "motif": _x["motif"], "verdict": _x["verdict"],
              "imgdir": "facts", "pal": "fact", "minutes": _d.get("minutes", 5)}
        for _l in LANGS:
            _a[_l] = {"title": _x[_l]["title"], "excerpt": _x[_l]["text"], **_d.get(_l, {})}
        ARTS.append(_a)
        _x["article"] = _a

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
    "nAsk": {"en": "Ask the Archeologist", "it": "Chiedi all'archeologa", "de": "Frag die Archäologin"},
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
    "liveT": {"en": "Ask the Archeologist", "it": "Chiedi all'archeologa", "de": "Frag die Archäologin"},
    "liveP": {"en": "Talk to Clio, out loud, in English, Italian or German. Ask her anything about Rome in the age of Caenis: she answers from Suetonius, Tacitus, Cassius Dio and Josephus, and says clearly when a story is a later guess. Each conversation lasts up to 90 seconds.",
              "it": "Parla con Clio, a voce, in italiano, inglese o tedesco. Chiedile qualsiasi cosa sulla Roma di Caenis: risponde da Svetonio, Tacito, Cassio Dione e Giuseppe Flavio, e dice chiaramente quando una storia è un'ipotesi posteriore. Ogni conversazione dura fino a 90 secondi.",
              "de": "Sprich mit Clio, laut, auf Deutsch, Englisch oder Italienisch. Frag sie alles über das Rom der Caenis: Sie antwortet aus Sueton, Tacitus, Cassius Dio und Josephus und sagt klar, wann eine Geschichte eine spätere Vermutung ist. Jedes Gespräch dauert bis zu 90 Sekunden."},
    "liveConsent": {"en": "I agree that my microphone is used for this conversation and that my questions and Clio's answers are stored as text (no audio, no IP address). After five days they are anonymised automatically.",
                    "it": "Accetto che il mio microfono venga usato per questa conversazione e che le mie domande e le risposte di Clio siano conservate come testo (senza audio e senza indirizzo IP). Dopo cinque giorni vengono rese anonime automaticamente.",
                    "de": "Ich bin einverstanden, dass mein Mikrofon für dieses Gespräch genutzt wird und meine Fragen und Clios Antworten als Text gespeichert werden (ohne Ton, ohne IP-Adresse). Nach fünf Tagen werden sie automatisch anonymisiert."},
    "livePrivacy": {"en": "Privacy notice", "it": "Informativa sulla privacy", "de": "Datenschutzerklärung"},
    "liveStart": {"en": "Talk to Clio", "it": "Parla con Clio", "de": "Mit Clio sprechen"},
    "liveEnd": {"en": "End conversation", "it": "Termina la conversazione", "de": "Gespräch beenden"},
    "liveMsg": {"en": {"coming": "Clio is on her way…", "live": "Clio is listening: ask your question.", "ended": "Thank you for the conversation!",
                       "daily": "You have already talked to Clio today. Come back tomorrow!", "monthly": "Clio is resting until next month. Meanwhile, watch her Shorts below.",
                       "busy": "Clio is talking to other visitors. Please try again in a minute.", "bot": "The security check failed. Please reload the page.",
                       "mic": "Clio needs your microphone to hear you.", "error": "Something went wrong. Please try again later.", "left": "s left"},
                "it": {"coming": "Clio sta arrivando…", "live": "Clio ti ascolta: fai la tua domanda.", "ended": "Grazie per la conversazione!",
                       "daily": "Oggi hai già parlato con Clio. Torna domani!", "monthly": "Clio si riposa fino al mese prossimo. Nel frattempo, guarda i suoi Shorts qui sotto.",
                       "busy": "Clio sta parlando con altri visitatori. Riprova tra un minuto.", "bot": "Il controllo di sicurezza non è riuscito. Ricarica la pagina.",
                       "mic": "Clio ha bisogno del tuo microfono per sentirti.", "error": "Qualcosa è andato storto. Riprova più tardi.", "left": "s rimasti"},
                "de": {"coming": "Clio ist auf dem Weg…", "live": "Clio hört zu: Stell deine Frage.", "ended": "Danke für das Gespräch!",
                       "daily": "Du hast heute schon mit Clio gesprochen. Komm morgen wieder!", "monthly": "Clio ruht sich bis zum nächsten Monat aus. Schau dir bis dahin ihre Shorts unten an.",
                       "busy": "Clio spricht gerade mit anderen Besuchern. Versuch es in einer Minute noch einmal.", "bot": "Die Sicherheitsprüfung ist fehlgeschlagen. Bitte lade die Seite neu.",
                       "mic": "Clio braucht dein Mikrofon, um dich zu hören.", "error": "Etwas ist schiefgelaufen. Bitte versuch es später noch einmal.", "left": "s übrig"}},
    "close": {"en": "Close", "it": "Chiudi", "de": "Schließen"},
    "askT": {"en": "Ask the Archeologist: coming soon", "it": "Chiedi all'archeologa: in arrivo", "de": "Frag die Archäologin: demnächst"},
    "askP": {"en": "Soon you will be able to ask our guide Clio anything about Rome. She answers from Suetonius, Tacitus, Cassius Dio and Josephus, and says clearly when a story is a later guess. Until then, watch the Shorts.",
             "it": "Presto potrai chiedere alla nostra guida Clio qualsiasi cosa su Roma. Risponde da Svetonio, Tacito, Cassio Dione e Giuseppe Flavio, e dice chiaramente quando una storia è un'ipotesi posteriore. Nel frattempo, guarda gli Shorts.",
             "de": "Bald kannst du unsere Führerin Clio alles über Rom fragen. Sie antwortet aus Sueton, Tacitus, Cassius Dio und Josephus und sagt klar, wann eine Geschichte eine spätere Vermutung ist. Bis dahin: die Shorts."},
    "authorPhoto": {"en": "Cristiano Borrelli at the helm of a sailing boat", "it": "Cristiano Borrelli al timone di una barca a vela", "de": "Cristiano Borrelli am Steuer eines Segelboots"},
    "inLang": {"en": {"it": "In Italian", "de": "In German"}, "it": {"en": "In inglese", "de": "In tedesco"},
               "de": {"en": "Auf Englisch", "it": "Auf Italienisch"}},
    "readMore": {"en": "Read the full check", "it": "Leggi la verifica completa", "de": "Den ganzen Faktencheck lesen"},
    "followAmazon": {"en": "Follow me on Amazon", "it": "Seguimi su Amazon", "de": "Folgen Sie mir auf Amazon"},
    "heroAlt": {"en": "Panorama of ancient Rome", "it": "Panorama dell'antica Roma", "de": "Panorama des antiken Rom"},
    "bannerAlt": {"en": "Cristiano Borrelli, ALMOST: Antonia Caenis narrates the rise of Vespasian",
                  "it": "Cristiano Borrelli, QUASI: Antonia Caenis narra l'ascesa di Vespasiano",
                  "de": "Cristiano Borrelli, ALMOST: Antonia Caenis erzählt vom Aufstieg Vespasians"},
}


SEO = PAGES.get("seo", {})
BOOK_META = PAGES.get("book_meta", {})


def seo(lang, key, default=""):
    return SEO.get(lang, {}).get(key) or SEO.get("en", {}).get(key) or default


def share_image(folder, name):
    """A JPG for link previews (some apps do not show WebP), else the normal picture."""
    return find_image("og", name) or find_image(folder, name)


# Page dates: a page's date changes only when its content changes (content/lastmod.json keeps the record).
_LM_FILE = C / "lastmod.json"
LASTMOD = json.loads(_LM_FILE.read_text(encoding="utf-8")) if _LM_FILE.is_file() else {}


def page_dates(path, html_text):
    """Return (first published, last changed) for a page, updating the record when the content changed."""
    import hashlib
    h = hashlib.sha1(html_text.encode("utf-8")).hexdigest()[:16]
    rec = LASTMOD.get(path)
    if not rec:
        rec = LASTMOD[path] = {"first": TODAY, "date": TODAY, "hash": h}
    elif rec["hash"] != h:
        rec.update(date=TODAY, hash=h)
    return rec["first"], rec["date"]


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


def cat_name(key, lang):
    return ui(lang, "nFacts") if key == "facts" else ui(lang, "navCats")[key]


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
    return thumb(a["motif"], a.get("pal", a["category"]), uid, find_image(a.get("imgdir", "articles"), a["id"]), alt, eager)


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
<link rel="preload" href="/assets/fonts/source-sans-3-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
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
<span>{e(ui(lang, "footSrc") or "Historical notes cite Suetonius, Tacitus, Cassius Dio and Josephus.")}</span>
<a class="legal-link" href="{legal_path(lang)}">{e(LEGAL[lang]["title"])}</a></div></footer>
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


def book_ld(lang):
    """Structured data for the book: Google and AI search read this."""
    bk, bl = PAGES["book"][lang], book_links(lang)
    ed = "it" if lang == "it" else "en"          # German readers get the English edition for now
    meta = BOOK_META.get(ed, {})
    big = find_image("", f"cover-large-{ed}") or cover_src(lang)
    ld = {"@context": "https://schema.org", "@type": "Book", "name": bk["title"],
          "bookEdition": "1", "genre": seo(lang, "genre", "Historical fiction"), "inLanguage": ed,
          "author": {"@type": "Person", "name": SITE["author"], "url": DOMAIN + page_path("author", lang)},
          "url": DOMAIN + home_path(lang), "description": seo(lang, "home_desc", bk["paras"][0]),
          "about": [{"@type": "Person", "name": "Antonia Caenis"}, {"@type": "Person", "name": "Vespasian"},
                    {"@type": "Person", "name": "Sejanus"}, {"@type": "Place", "name": "Ancient Rome"}],
          "isPartOf": {"@type": "BookSeries", "name": "ALMOST"}}
    if big:
        ld["image"] = DOMAIN + big
    dates = [d for d in (meta.get("date_kindle"), meta.get("date_paperback"), meta.get("date")) if d]
    if dates:
        ld["datePublished"] = min(dates)
    if meta.get("pages"):
        ld["numberOfPages"] = int(meta["pages"])
    formats = []
    for key, fmt in (("kindle", "EBook"), ("paperback", "Paperback")):
        if not bl[key].startswith("http"):
            continue
        f = {"@type": "Book", "bookFormat": f"https://schema.org/{fmt}", "inLanguage": ed, "url": bl[key],
             "offers": {"@type": "Offer", "url": bl[key], "availability": "https://schema.org/InStock"}}
        asin = meta.get(f"asin_{key}")
        if fmt == "Paperback":
            if meta.get("isbn_paperback"):
                f["isbn"] = meta["isbn_paperback"].replace("-", "")
            if meta.get("pages"):
                f["numberOfPages"] = int(meta["pages"])
        if asin:
            f["identifier"] = {"@type": "PropertyValue", "propertyID": "ASIN", "value": asin}
        if meta.get(f"date_{key}"):
            f["datePublished"] = meta[f"date_{key}"]
        formats.append(f)
    if formats:
        ld["workExample"] = formats
    return ld


def home(lang):
    bk = PAGES["book"][lang]
    alts = {l: home_path(l) for l in LANGS}
    hero = find_image("", "hero-rome")
    cov = cover_src(lang)
    paras = bk["paras"]
    blurb = f'<p class="hook">{e(paras[0])}</p>' + "".join(f"<p>{e(p)}</p>" for p in paras[1:])
    bl = book_links(lang)
    ld = book_ld(lang)
    page = head(lang, seo(lang, "home_title", f'{bk["title"]} | {SITE["author"]}'), seo(lang, "home_desc", paras[0]),
                home_path(lang), alts, "book", ld)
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
    ld = {"@context": "https://schema.org", "@type": "Person", "name": SITE["author"], "jobTitle": "Author",
          "url": DOMAIN + page_path("author", lang), "birthPlace": {"@type": "Place", "name": "Turin, Italy"},
          "homeLocation": {"@type": "Place", "name": "Bavaria, Germany"}, "alumniOf": "Politecnico di Torino",
          "knowsAbout": ["Ancient Rome", "Julio-Claudian dynasty", "Historical fiction"]}
    if photo:
        ld["image"] = DOMAIN + photo
    links = [u for u in BOOK_META.get("author_links", []) if u.startswith("http")]
    if links:
        ld["sameAs"] = links
    page = head(lang, seo(lang, "author_title", f'{a["title"]} | {SITE["author"]}'),
                seo(lang, "author_desc", a["paras"][0]), page_path("author", lang), alts, "profile", ld)
    page += header(lang, alts, "author")
    pic = f'<img class="photo" src="{photo}" alt="{e(ui(lang, "authorPhoto"))}" width="800" height="1193">' if photo else ""
    amz = next((u for u in links if "amazon." in u), "")
    follow = f'<p class="follow"><a class="btn kindle" href="{e(amz)}" rel="noopener">{e(ui(lang, "followAmazon"))} →</a></p>' if amz else ""
    page += f'<main><section class="wrap author">{pic}<div><h1>{e(SITE["author"])}</h1>{body}{follow}</div></section></main>'
    page += promo(lang)
    page += footer(lang)
    return page


def category_page(key, lang):
    name = ui(lang, "navCats")[key]
    intro = ui(lang, "catIntro")[key]
    items = sorted((a for a in ARTS if CAT_OF(a) == key), key=lambda a: not has_body(a, lang))  # finished articles first
    alts = page_alts(key)
    page = head(lang, f'{seo(lang, "cats", {}).get(key, name)} | ALMOST', intro, page_path(key, lang), alts)
    page += header(lang, alts, key)
    page += (f'<main class="wrap listing"><h1>{e(name)}</h1><p class="lead">{e(intro)}</p>'
             f'<div class="cards">{"".join(card(a, lang) for a in items)}</div></main>')
    page += promo(lang)
    page += footer(lang)
    return page


VCOL = {"legend": "#a3241a", "unc": "#9a6a12", "unp": "#4a3d6a"}


def fact_card(x, lang):
    a = x.get("article")
    full = a is not None and has_body(a, lang)
    tag, href = ("a", f' href="{art_path(a, lang)}"') if full else ("div", "")
    more = f'<span class="more">{e(ui(lang, "readMore"))} →</span>' if full else ""
    return (f'<{tag} class="fc"{href}><span class="thumb">{thumb(x["motif"], "fact", "f" + x["id"], find_image("facts", x["id"]), x[lang]["title"])}</span>'
            f'<span class="vd" style="background:{VCOL.get(x["verdict"], "#444")}">{e(ui(lang, "v")[x["verdict"]])}</span>'
            f'<h3>{e(x[lang]["title"])}</h3><p>{e(x[lang]["text"])}</p>{more}</{tag}>')


def facts_page(lang):
    alts = page_alts("facts")
    cards = "".join(fact_card(x, lang) for x in FACTS)
    t = ui(lang, "fcT")
    page = head(lang, f'{seo(lang, "cats", {}).get("facts", t)} | ALMOST', seo(lang, "facts_desc", t), page_path("facts", lang), alts)
    page += header(lang, alts, "facts")
    page += f'<main class="wrap listing"><h1>{e(t)}</h1><div class="fg">{cards}</div></main>'
    page += promo(lang)
    page += footer(lang)
    return page


def clio_section(lang):
    art = f'<div class="thumb clioart">{thumb("tablet", "women", "clio", find_image("", "clio"), "Clio")}</div>'
    if not CLIO.get("enabled"):
        return (f'<section id="clio"><div class="wrap">{art}'
                f'<div><h1>{e(ui(lang, "askT"))}</h1><p>{e(ui(lang, "askP"))}</p></div></div></section>')
    msgs = json.dumps(ui(lang, "liveMsg"), ensure_ascii=False)
    priv = CLIO.get("privacy", {}).get(lang, "") or legal_path(lang) + "#clio"
    priv_link = f' <a href="{e(priv)}">{e(ui(lang, "livePrivacy"))}</a>' if priv else ""
    return f"""<section id="clio" class="live"><div class="wrap">
  <div class="stage" id="clioStage">{art}</div>
  <div><h1>{e(ui(lang, "liveT"))}</h1><p>{e(ui(lang, "liveP"))}</p>
    <div class="cliobox" id="clioBox" data-gk="{e(CLIO["gatekeeper"])}" data-lang="{lang}" data-msgs='{e(msgs)}'>
      <label class="consent"><input type="checkbox" id="clioConsent"> <span>{e(ui(lang, "liveConsent"))}{priv_link}</span></label>
      <div id="clioTs" data-sitekey="{e(CLIO["turnstileSiteKey"])}"></div>
      <button class="btn" id="clioStart" type="button" disabled>{e(ui(lang, "liveStart"))}</button>
      <button class="btn ghost" id="clioEnd" type="button" hidden>{e(ui(lang, "liveEnd"))}</button>
      <p class="cliomsg" id="clioMsg" role="status" aria-live="polite"></p>
    </div></div>
</div></section>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit" defer></script>
<script src="/assets/clio.js" defer></script>"""


def legal_path(lang):
    return f"/{lang}/{LEGAL_SLUGS[lang]}/"


def legal_page(lang):
    """Legal notice (Impressum) and privacy notice, from content/legal.json."""
    L, T = LEGAL, LEGAL[lang]
    alts = {l: legal_path(l) for l in LANGS}
    # The e-mail address is put together by a script, so that spam robots don't find it in the page.
    mail = (f'<span class="mail" data-u="{e(L["email_user"])}" data-d="{e(L["email_domain"])}">'
            f'{e(L["email_user"])} [at] {e(L["email_domain"])}</span>')
    addr = f'<address>{e(L["name"])}<br>{e(L["street"])}<br>{e(L["city"])}<br>{e(L["country"][lang])}</address>'
    def fill(t):
        if t.strip() == "{address}":
            return addr + (f'<p>{e(T["vatLabel"])}: {e(L["vat"])}</p>' if L.get("vat") else "")
        h = e(t).replace("{name}", e(L["name"])).replace("{email}", mail)
        h = h.replace("{address}", e(f'{L["street"]}, {L["city"]}, {L["country"][lang]}'))
        h = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', h)
        return f"<p>{h}</p>"
    body = "".join(f'<h2 id="{s["id"]}">{e(s["h"])}</h2>' + "".join(fill(t) for t in s["p"]) for s in T["sections"])
    page = head(lang, f'{T["title"]} | ALMOST', T["sections"][1]["p"][0][:155], legal_path(lang), alts, noindex=True)
    page += header(lang, alts)
    page += f"""<main><section><div class="wrap legal">
<h1>{e(T["title"])}</h1><p class="upd">{e(T["updated"])}: {e(L["updated"])}</p>
{body}
</div></section></main>
<script>document.querySelectorAll(".mail").forEach(function(s){{var a=document.createElement("a");a.href="mailto:"+s.dataset.u+"@"+s.dataset.d;a.textContent=s.dataset.u+"@"+s.dataset.d;s.replaceWith(a);}});</script>
"""
    return page + footer(lang)


def ask_page(lang):
    alts = page_alts("ask")
    def short(i, s):
        # "video": {"en": "file.mp4", ...} in assets/video/ -> played on the page (page language first, else English).
        # "url" (a link, or {"en": link, ...}) -> YouTube; "lang" marks a linked video in another language.
        videos = s.get("video") or {}
        vfile = videos.get(lang) or videos.get("en")
        vl = lang if videos.get(lang) else ("en" if vfile else s.get("lang"))
        url = s.get("url")
        if isinstance(url, dict):
            url = url.get(lang) or url.get("en")
        if vfile:
            tag, attrs = "button", f' type="button" data-video="/assets/video/{e(vfile)}" aria-label="{e(s[lang])}"'
        elif url:
            tag, attrs = "a", f' href="{e(url)}" target="_blank" rel="noopener"'
        else:
            tag, attrs = "div", ""
        note = f'<span class="sl">{e(ui(lang, "inLang")[vl])}</span>' if vl and vl != lang else ""
        return (f'<{tag} class="short"{attrs}><div class="v">{thumb(s["motif"], "women", f"r{i}", find_image("shorts", str(i + 1)), s[lang])}'
                f'<svg class="play" viewBox="0 0 160 284" aria-hidden="true"><circle cx="80" cy="142" r="26" fill="rgba(0,0,0,.45)"/>'
                f'<path d="M72 128l22 14-22 14z" fill="#fff"/></svg></div><h3>{e(s[lang])}</h3>{note}</{tag}>')
    reel = "".join(short(i, s) for i, s in enumerate(SHORTS))
    player = ("" if not any(s.get("video") for s in SHORTS) else
              f'<dialog id="shortPlayer" class="splayer"><button type="button" class="sclose" aria-label="{e(ui(lang, "close"))}">×</button>'
              '<video controls playsinline preload="none"></video></dialog>'
              '<script>(function(){var d=document.getElementById("shortPlayer"),v=d.querySelector("video");'
              'document.querySelectorAll(".short[data-video]").forEach(function(b){b.addEventListener("click",function(){'
              'v.src=b.dataset.video;d.showModal();v.play().catch(function(){});});});'
              'function shut(){v.pause();v.removeAttribute("src");v.load();}'
              'd.querySelector(".sclose").addEventListener("click",function(){d.close();});'
              'd.addEventListener("close",shut);d.addEventListener("click",function(ev){if(ev.target===d)d.close();});})();</script>')
    page = head(lang, f'{seo(lang, "cats", {}).get("ask", ui(lang, "nAsk"))} | ALMOST', ui(lang, "askP")[:155].rsplit(" ", 1)[0], page_path("ask", lang), alts)
    page += header(lang, alts, "ask")
    page += f"""<main>
{clio_section(lang)}
<section id="shorts"><div class="wrap">
  <h2>{e(ui(lang, "shT"))}</h2><p class="sub">{e(ui(lang, "shS"))}</p>
  <div class="reel" id="reel" tabindex="0">{reel}</div>
  <div class="sbar"><button id="prev" type="button" aria-label="Previous">‹</button><button id="next" type="button" aria-label="Next">›</button></div>
  <p class="note">{e(ui(lang, "shN"))}</p>
</div></section>
{player}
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
          "publisher": {"@type": "Person", "name": SITE["author"]},
          "about": {"@type": "Place", "name": "Ancient Rome"}}
    if full:
        first, changed = page_dates("text:" + art_path(a, lang), t.get("body", "") + t["title"] + t["excerpt"])
        ld.update(datePublished=first, dateModified=changed)
        if t.get("sources"):
            ld["citation"] = t["sources"]
    if share_image(a.get("imgdir", "articles"), a["id"]):
        ld["image"] = DOMAIN + share_image(a.get("imgdir", "articles"), a["id"])
    body = t["body"].replace("[[compare]]", compare_html(a, lang)) if full else f'<p class="stub">{e(ui(lang, "stub"))}</p>'
    src = f'<p class="src"><b>{e(ui(lang, "src"))}:</b> {e(t["sources"])}</p>' if full and t.get("sources") else ""
    c = CREDITS.get(a["id"], {})
    ctext = c.get(lang) or c.get("en") if isinstance(c, dict) else ""
    credit = f'<p class="credit">{e(ctext)}</p>' if ctext and find_image(a.get("imgdir", "articles"), a["id"]) else ""
    verdict = (f'<span class="vd" style="background:{VCOL.get(a["verdict"], "#444")}">{e(ui(lang, "v")[a["verdict"]])}</span>'
               if a.get("verdict") else "")
    rel = [x for x in ARTS if CAT_OF(x) == CAT_OF(a) and x["id"] != a["id"]]
    related = "".join(f'<li><a href="{art_path(x, lang)}">{e(x[lang]["title"])}</a></li>' for x in rel)
    page = head(lang, f'{t["title"]} | ALMOST', t["excerpt"], art_path(a, lang), alts, "article", ld, noindex=not full,
                image=share_image(a.get("imgdir", "articles"), a["id"]))
    page += header(lang, alts, CAT_OF(a))
    page += f"""<main class="wrap article">
<article class="in">
  <a class="back" href="{page_path(CAT_OF(a), lang)}">← {e(cat_name(CAT_OF(a), lang))}</a>
  <p class="cat"><a href="{page_path(CAT_OF(a), lang)}">{e(cat_name(CAT_OF(a), lang))}</a> · <span class="rt">{meta_line(a, lang)}</span></p>
  {verdict}<h1>{e(t['title'])}</h1>
  <p class="standfirst">{e(t['excerpt'])}</p>
  <div class="thumb wide">{art_img(a, lang, 'a', eager=True)}</div>
  {credit}
  <div class="body">{body}</div>
  {src}
</article>
<aside class="in related"><h2>{e(ui(lang, "related"))} {e(cat_name(CAT_OF(a), lang))}</h2><ul>{related}</ul></aside>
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


PAGE_DATES = {}


def llms_txt():
    """A plain summary of the site for AI systems (llms.txt)."""
    out = ["# ALMOST · Cristiano Borrelli", "",
           "> Author site of Cristiano Borrelli and his historical novel series ALMOST (Italian: QUASI), about Antonia Caenis, "
           "secretary of Antonia Minor and companion of the emperor Vespasian, in Rome AD 31-75. Articles on Ancient Rome cite their ancient sources.", ""]
    for l in LANGS:
        out.append(f"## {l.upper()}")
        out.append(f"- [{PAGES['book'][l]['title']}]({DOMAIN}{home_path(l)}): {seo(l, 'home_desc')}")
        out.append(f"- [{seo(l, 'author_title')}]({DOMAIN}{page_path('author', l)}): {seo(l, 'author_desc')}")
        for a in ARTS:
            if has_body(a, l):
                out.append(f"- [{a[l]['title']}]({DOMAIN}{art_path(a, l)}): {a[l]['excerpt']}")
        out.append("")
    return "\n".join(out)


def sitemap():
    rows = []

    def entry(paths):
        for l, p in paths.items():
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{DOMAIN}{v}"/>' for k, v in paths.items())
            rows.append(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{PAGE_DATES.get(p, TODAY)}</lastmod>{alts}</url>")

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
        pages[legal_path(l)] = legal_page(l)
        for a in ARTS:
            pages[art_path(a, l)] = article(a, l)
    pages["/404.html"] = not_found()
    for path, text in pages.items():
        if path.endswith("/"):
            PAGE_DATES[path] = page_dates(path, re.sub(r'"date(Published|Modified)": "[^"]*"', "", text))[1]
    pages["/sitemap.xml"] = sitemap()
    pages["/llms.txt"] = llms_txt()
    # Only now remove old language folders (so deleted articles disappear) and write.
    for l in LANGS:
        d = ROOT / l
        if d.is_dir():
            shutil.rmtree(d)
    for path, text in pages.items():
        write(path, text)
    _LM_FILE.write_text(json.dumps(LASTMOD, indent=1, sort_keys=True), encoding="utf-8")
    n = len(pages) - 3
    indexed = sum(1 for a in ARTS for l in LANGS if has_body(a, l)) + len(LANGS) * (1 + len(SLUGS))
    print(f"Built {n} pages ({indexed} in the sitemap, the rest marked noindex until their text is written).")


if __name__ == "__main__":
    main()
