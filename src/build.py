#!/usr/bin/env python3
"""Builds the Vista Vending site into ../site/*.html.

Layout follows the competitor sites the client pointed to (All Star Services,
MBM Vending): contact bar, white header with logo, photo slider, service photo
cards, "who we are" split with checkmarks, call-us banner, service-area strip,
navy footer. Shared pieces live here, so a menu or phone change is made once.

Run:  python3 src/build.py

The wording lives in content/*.json, so it can be changed from the editing dashboard
(vistavendingllc.com/admin) without touching this file. Layout, photos and page
structure stay here.
"""
import html as _html, json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
CONTENT = ROOT / "content"


def load(name):
    return json.loads((CONTENT / name).read_text())


def e(text):
    """Text from the content files is plain; escape it for HTML (& becomes &amp;)."""
    return _html.escape(text, quote=False)


BIZ = load("business.json")
HOME = load("home.json")
ABOUT = load("about.json")
CONTACT = load("contact.json")
# Public address of the site. Change to https://vistavendingllc.com at launch and rebuild
# (used for link previews, the sitemap and Google's business info).
SITE_URL = "https://vistavendingllc.com"

PHONE = e(BIZ["phone"])
_DIGITS = re.sub(r"\D", "", BIZ["phone"])[-10:]
TEL = "+1" + _DIGITS
TEL_SCHEMA = f"+1-{_DIGITS[:3]}-{_DIGITS[3:6]}-{_DIGITS[6:]}"
EMAIL = e(BIZ["email"])
ADDRESS_HTML = f'{e(BIZ["street"])}<br>{e(BIZ["city"])}, {e(BIZ["state"])} {e(BIZ["zip"])}'
# Client's own wording (Kristin's email, 7 Dec 2026): About page, paragraph 1
TAGLINE = e(BIZ["company_description"])

# Stock photos: free Pexels/Unsplash images. The build downloads each size it uses into
# site/img/photos/ (once), so the site doesn't depend on those websites. Swap in real photos
# of Vista's installs by replacing the files or adding keys here.
_PX = "https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?auto=compress&cs=tinysrgb&w={w}"
_UN = "https://images.unsplash.com/photo-{id}?w={w}&q=70&auto=format&fit=crop"
PHOTOS = {
    # No photos of people: Diego didn't want the same faces repeated across the site (8 Dec).
    "lounge-cafe": ("un", "1606836576983-8b458e75221d"),
    "office-kitchen": ("un", "1755551631947-b6357779d627"),
    "cafeteria": ("un", "1761912915167-558fa68f16b7"), "kitchen-bright": ("un", "1656646424409-c924d122cc9f"),
    "lounge-modern": ("un", "1774953037913-af0cf688491a"), "coffee-bar": ("un", "1779905705972-357048611e57"),
    "lounge-seating": ("un", "1790156591062-e0b464bcb45c"), "detroit": ("un", "1652700841019-69605b0211d3"),
    "cafe-market": ("un", "1790156591736-42b0440abb9c"),
    "grab-go": ("un", "1790156591042-48819fed033a"), "lounge-bright": ("un", "1604328702728-d26d2062c20b"),
    "window-bar": ("un", "1782080163210-55b217cb93ba"),
    "lounge-tables": ("un", "1770816307786-6b6ee09edd6b"),
    "cooler": ("px", "29834252"), "shelves": ("px", "18925020"), "coffee-station": ("px", "41148918"),
    "water-dispenser": ("px", "18720050"), "water-bottles": ("px", "11860562"), "vending": ("un", "1773934779465-d59701e2c4e6"),
    "vending-2": ("un", "1575224526797-5730d09d781d"), "snacks": ("un", "1771626577210-286aca285737"),
    "nuts": ("un", "1781773338966-373f0b949645"), "breakroom-2": ("un", "1497366672149-e5e4b4d34eb3"), "jugs": ("un", "1783309529184-75986d6e472a"),
}


def P(key, w=1600):
    kind, pid = PHOTOS[key]
    name = f"{pid}-{w}.jpg"
    out = SITE / "img" / "photos" / name
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        url = (_PX if kind == "px" else _UN).format(id=pid, w=w)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "image/jpeg"})
        out.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        from PIL import Image   # recompress so pages load fast
        Image.open(out).convert("RGB").save(out, "JPEG", quality=72, optimize=True, progressive=True)
        print("  downloaded", name)
    return f"img/photos/{name}"


def _i(d):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'


ICON = {
    "phone": _i('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>'),
    "mail": _i('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>'),
    "pin": _i('<path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>'),
    "arrow": _i('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    "check": _i('<circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-6.5"/>'),
    "chev": _i('<path d="M6 9l6 6 6-6"/>'),
    "chat": _i('<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'),
    "left": _i('<path d="M15 18l-6-6 6-6"/>'),
    "right": _i('<path d="M9 18l6-6-6-6"/>'),
    "home": _i('<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>'),
    "sliders": _i('<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>'),
    "layers": _i('<path d="M12 2l9 5-9 5-9-5z"/><path d="M3 12l9 5 9-5M3 17l9 5 9-5"/>'),
    "leaf": _i('<path d="M11 20A7 7 0 0 1 4 13c0-6 6-10 16-10 0 10-4 16-10 16z"/><path d="M4 21c3-6 6-9 11-11"/>'),
    "card": _i('<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>'),
    "wrench": _i('<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>'),
    "clock": _i('<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>'),
}

# Each service page's wording: content/services/<slug>.json
SVC = {slug: load(f"services/{slug}.json") for slug in
       ["micro-markets", "vending", "coffee", "water", "break-rooms"]}

SERVICES = [
    # slug, menu name, card label, card blurb, card photo
    ("micro-markets", "Micro Markets", "Micro Markets", e(SVC["micro-markets"]["card_text"]), "cooler"),
    ("vending", "Traditional Vending Machines", "Vending Machines", e(SVC["vending"]["card_text"]), "vending"),
    ("coffee", "Coffee Services", "Coffee Services", e(SVC["coffee"]["card_text"]), "coffee-station"),
    ("water", "Bottled Water & Water Solutions", "Water Solutions", e(SVC["water"]["card_text"]), "water-bottles"),
    ("break-rooms", "Customized Break Rooms", "Customized Break Rooms", e(SVC["break-rooms"]["card_text"]), "breakroom-2"),
]

# Client asked for "serving the Metro Detroit area" rather than a city list, since the cities can change.
AREA_TEXT = e(BIZ["service_area"])


# ---------------------------------------------------------------------------- layout
def header(current):
    def cur(slug):
        return ' aria-current="page"' if slug == current else ""
    short = {"micro-markets": "Micro Markets", "vending": "Vending", "coffee": "Coffee",
             "water": "Water", "break-rooms": "Break Rooms"}
    svc = "".join(f'<li><a href="{slug}.html"{cur(slug)}>{short[slug]}</a></li>' for slug, *_ in SERVICES)
    return f'''<div class="topbar"><div class="container">
  <div class="left"><a href="tel:{TEL}">{ICON["phone"]} {PHONE}</a><a class="email" href="mailto:{EMAIL}">{ICON["mail"]} {EMAIL}</a></div>
  <div class="right">{e(BIZ["top_bar_left"])}<span class="area"><span class="sep">|</span>{e(BIZ["top_bar_right"])}</span></div>
</div></div>
<header class="site-header">
  <nav class="container nav" aria-label="Main">
    <a class="logo" href="index.html"><img src="img/logo-header.png" alt="Vista Vending" width="611" height="300"></a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <ul class="menu">
      <li><a href="index.html"{cur("index")}>Home</a></li>
      {svc}
      <li><a href="about.html"{cur("about")}>About</a></li>
      <li><a href="contact.html"{cur("contact")}>Contact</a></li>
      <li><a class="btn btn-green" href="contact.html">Get a Quote</a></li>
    </ul>
  </nav>
</header>'''


def contact_bubble():
    return f'''<div class="bubble">
  <div class="bubble-panel" id="bubble-panel" hidden>
    <p class="bubble-title">Contact Vista Vending</p>
    <a class="bubble-row" href="tel:{TEL}">{ICON["phone"]}<span><strong>Call us</strong>{PHONE}</span></a>
    <a class="bubble-row" href="mailto:{EMAIL}">{ICON["mail"]}<span><strong>Email us</strong>{EMAIL}</span></a>
    <a class="btn btn-green bubble-quote" href="contact.html">Request a Free Quote</a>
  </div>
  <button class="bubble-btn" aria-expanded="false" aria-controls="bubble-panel">{ICON["chat"]}<span>Contact Us</span></button>
</div>'''


def footer():
    svc = "".join(f'<li><a href="{s}.html">{menu}</a></li>' for s, menu, *_ in SERVICES)
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <a class="footer-logo" href="index.html"><img src="img/logo-full.png" alt="Vista Vending" width="640" height="467"></a>
        <p>{e(BIZ["footer_text"])}</p>
      </div>
      <div><h4>Our Services</h4><ul>{svc}</ul></div>
      <div><h4>Company</h4><ul><li><a href="index.html">Home</a></li><li><a href="about.html">About Us</a></li><li><a href="contact.html">Contact Us</a></li></ul></div>
      <div><h4>Contact Info</h4><ul class="contact">
        <li>{ICON["pin"]} {ADDRESS_HTML}</li>
        <li>{ICON["phone"]} <a href="tel:{TEL}">{PHONE}</a></li>
        <li>{ICON["mail"]} <a href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
    </div>
    <div class="footer-bottom"><span>© <span data-year>2026</span> Vista Vending LLC. All rights reserved.</span></div>
  </div>
</footer>'''


def page(slug, title, desc, body):
    url = SITE_URL + ("/" if slug == "index" else f"/{slug}")
    schema = ""
    if slug == "index":
        biz = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": "Vista Vending LLC",
               "url": SITE_URL + "/", "telephone": TEL_SCHEMA, "email": BIZ["email"],
               "logo": SITE_URL + "/img/logo-full.png", "image": SITE_URL + "/img/share.jpg",
               "description": BIZ["company_description"],
               "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"], "postalCode": BIZ["zip"], "addressRegion": BIZ["state"], "addressCountry": "US"},
               "areaServed": "Metro Detroit, Michigan"}
        schema = '\n  <script type="application/ld+json">' + json.dumps(biz) + "</script>"
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Vista Vending">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE_URL}/img/share.jpg">
  <meta name="twitter:card" content="summary_large_image">{schema}
  <link rel="icon" href="img/favicon.png">
  <link rel="apple-touch-icon" href="img/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700&family=Open+Sans:wght@400;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/styles.css">
</head>
<body>
{header(slug)}
<main>
{body}
</main>
{footer()}
{contact_bubble()}
<script src="js/main.js"></script>
</body>
</html>
'''
    html = re.sub(r'(src|href)="(css|img|js)/', r'\1="/\2/', html)
    html = html.replace("url('img/", "url('/img/")
    html = re.sub(r'href="([a-z0-9-]+\.html)(#[^"]*)?"', r'href="/\1\2"', html)
    if slug == "404":
        html = re.sub(r'  <link rel="canonical"[^>]*>', '  <meta name="robots" content="noindex">', html)
    (SITE / f"{slug}.html").write_text(html)
    print("built", slug)


# ---------------------------------------------------------------------------- blocks
def banner(img, title, crumb):
    return f'''<section class="page-banner" style="background-image:url('{P(img)}')">
  <div class="container"><h1>{title}</h1><div class="crumbs"><a href="index.html">Home</a> / {crumb}</div></div>
</section>'''


def card(slug):
    s = next(x for x in SERVICES if x[0] == slug)
    return (f'<a class="card reveal" href="{slug}.html"><div class="card-img"><img src="{P(s[4], 900)}" alt="{s[2]}" loading="lazy"></div>'
            f'<div class="card-label">{s[2]} {ICON["arrow"]}</div><div class="card-body"><p>{s[3]}</p></div></a>')


def quote_card():
    return ('<div class="card cta-card reveal"><h3>Not sure what you need?</h3>'
            '<p>We\'ll visit your location and recommend the right mix, at no obligation.</p>'
            '<a class="btn btn-white" href="contact.html">Let\'s Talk</a></div>')


def checklist(items, cls=""):
    return f'<ul class="checklist {cls}">' + "".join(f"<li>{ICON['check']}<span>{i}</span></li>" for i in items) + "</ul>"


def photo_cta(img="cafeteria", h="Ready to upgrade your break room?",
              p="Tell us about your location and we'll put together a free quote with the right mix of vending, micro market, coffee and water service."):
    return f'''<section class="photo-cta" style="background-image:url('{P(img)}')">
  <div class="container"><div class="inner reveal">
    <h2>{h}</h2><p>{p}</p>
    <a class="phone" href="tel:{TEL}">{PHONE}</a><br>
    <a class="btn btn-green" href="contact.html">Contact Us Today</a>
  </div></div>
</section>'''


def area_strip():
    return f'<section class="section" style="padding:2.5rem 0"><div class="container"><div class="area-strip">{AREA_TEXT}</div></div></section>'


def faq(faqs):
    items = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)
    return f'''<section class="section gray"><div class="container">
  <h2 class="center">Frequently Asked Questions</h2><div class="divider"></div>
  <div class="faq">{items}</div>
</div></section>'''


# Bottom call-to-action band on each service page: its own photo, so it reads as part of that service.
SERVICE_BAND_PHOTO = {"micro-markets": "kitchen-bright", "vending": "window-bar", "coffee": "lounge-cafe",
                      "water": "water-bottles", "break-rooms": "office-kitchen"}


def feats_of(items):
    return [(f.get("icon") if f.get("icon") in ICON else "layers", e(f["heading"]), e(f["text"])) for f in items]


def faqs_of(items):
    return [(e(q["question"]), e(q["answer"])) for q in items]


def service_page(slug, title, desc, banner_img, body_img):
    c = SVC[slug]
    intro_h, intro_p = e(c["intro_heading"]), e(c["intro_text"])
    includes = [e(i) for i in c["includes"]]
    feats, faqs = feats_of(c["features"]), faqs_of(c["faqs"])
    name = next(s[1] for s in SERVICES if s[0] == slug)
    feat_html = "".join(f'<div class="feature reveal"><div class="ic">{ICON[ic]}</div><h3>{h}</h3><p>{p}</p></div>' for ic, h, p in feats)
    others = "".join(card(s[0]) for s in SERVICES if s[0] != slug)
    body = f'''{banner(banner_img, name, name)}

<section class="section"><div class="container split">
  <div class="reveal">
    <h2>{intro_h}</h2><div class="divider left"></div>
    <p>{intro_p}</p>
    {checklist(includes, "plain two")}
    <p style="margin-top:1.8rem"><a class="btn btn-green" href="contact.html">{e(c["button"])}</a></p>
  </div>
  <img class="reveal" src="{P(body_img, 1200)}" alt="{name}" loading="lazy">
</div></section>

<section class="section gray"><div class="container">
  <h2 class="center">Why Choose Vista Vending</h2><div class="divider"></div>
  <div class="features">{feat_html}</div>
</div></section>

{faq(faqs).replace(' gray', '')}
{photo_cta(SERVICE_BAND_PHOTO[slug], e(c["band_heading"]), e(c["band_text"]))}

<section class="section"><div class="container">
  <h2 class="center">Our Other Services</h2><div class="divider"></div>
  <div class="cards four">{others}</div>
</div></section>
{area_strip()}'''
    page(slug, title, desc, body)


# ---------------------------------------------------------------------------- pages
def build_home():
    # Photo and link of each slide stay fixed; the wording comes from content/home.json.
    fixed = [("kitchen-bright", "#services"), ("cafe-market", "micro-markets.html"),
             ("vending-2", "vending.html"), ("coffee-bar", "coffee.html")]
    slides = [(img, e(t["title"]), e(t["text"]), link, e(t["button"])) for (img, link), t in zip(fixed, HOME["slides"])]
    first, rest = 'fetchpriority="high"', 'loading="lazy"'
    slide_html = "".join(
        f'<div class="slide{" active" if k == 0 else ""}"><img src="{P(img, 2000)}" alt="" {first if k == 0 else rest}>'
        f'<div class="slide-text"><div class="container"><div class="inner"><div class="slide-title">{h}</div><p>{p}</p>'
        f'<a class="btn btn-green" href="{link}">{btn}</a></div></div></div></div>'
        for k, (img, h, p, link, btn) in enumerate(slides))
    dots = "".join(f'<button class="{"active" if k == 0 else ""}" aria-label="Slide {k + 1}"></button>' for k in range(len(slides)))
    cards = "".join(card(s[0]) for s in SERVICES) + quote_card()
    body = f'''<section class="slider" aria-label="Featured services">
  {slide_html}
  <button class="slider-arrow prev" aria-label="Previous slide">{ICON["left"]}</button>
  <button class="slider-arrow next" aria-label="Next slide">{ICON["right"]}</button>
  <div class="dots">{dots}</div>
</section>

<section class="section"><div class="container intro reveal">
  <h1>{e(HOME["intro_heading"])}</h1>
  <div class="divider"></div>
  <p>{TAGLINE}</p>
</div></section>

<section class="section gray" id="services"><div class="container">
  <h2 class="center">Our Services</h2><div class="divider"></div>
  <div class="cards">{cards}</div>
</div></section>

<section class="section"><div class="container split">
  <img class="reveal" src="{P("office-kitchen", 1200)}" alt="Modern office break room kitchen" loading="lazy">
  <div class="reveal">
    <h2>{e(HOME["partner_heading"])}</h2><div class="divider left"></div>
    <p>{e(HOME["partner_text"])}</p>
    {checklist([e(i) for i in HOME["partner_checklist"]])}
  </div>
</div></section>

<section class="section gray"><div class="container split rev">
  <img class="reveal" src="{P("nuts", 1200)}" alt="Bowls of nuts and dried fruit" loading="lazy">
  <div class="reveal">
    <h2>{e(HOME["options_heading"])}</h2><div class="divider left"></div>
    <p>{e(HOME["options_text"])}</p>
    <p style="margin-top:1.5rem"><a class="btn btn-navy" href="break-rooms.html">Customized Break Rooms</a></p>
  </div>
</div></section>

{photo_cta("cafeteria", e(HOME["band_heading"]), e(HOME["band_text"]))}
{area_strip()}'''
    page("index", "Vista Vending | Micro Markets, Vending, Coffee &amp; Water Service in Troy, MI",
         "Locally owned, family-operated refreshment company in Troy, Michigan, serving Metro Detroit. Micro markets, vending machines, coffee, water and customized break rooms.",
         body)


def build_services():
    # Page title/description for Google, banner photo, side photo. Wording: content/services/<slug>.json
    service_page(
        "micro-markets", "Micro Markets | Vista Vending, Troy MI",
        "Self-checkout micro markets for Metro Detroit workplaces, with snacks, drinks and healthier choices, stocked and serviced by Vista Vending.",
        "grab-go", "cooler")
    service_page(
        "vending", "Traditional Vending Machines | Vista Vending, Troy MI",
        "Snack, beverage and combo vending machines for Metro Detroit businesses, stocked and serviced by Vista Vending.",
        "vending-2", "vending")
    service_page(
        "coffee", "Coffee Services | Vista Vending, Troy MI",
        "Office coffee service for Metro Detroit workplaces: coffee vending machines, drip brewers and supplies, stocked and maintained by Vista Vending.",
        "coffee-bar", "coffee-station")
    service_page(
        "water", "Bottled Water &amp; Water Solutions | Vista Vending, Troy MI",
        "Bottled water delivery and filtered water coolers for Metro Detroit businesses from Vista Vending.",
        "jugs", "water-dispenser")
    service_page(
        "break-rooms", "Customized Break Rooms | Vista Vending, Troy MI",
        "Customized break rooms designed around your space and preferences, combining micro markets, vending, coffee and water.",
        "breakroom-2", "lounge-bright")


def build_about():
    feats = feats_of(ABOUT["features"])
    paras = "\n".join(f"    <p>{e(x)}</p>" for x in ABOUT["paragraphs"])
    feat_html = "".join(f'<div class="feature reveal"><div class="ic">{ICON[ic]}</div><h3>{h}</h3><p>{p}</p></div>' for ic, h, p in feats)
    body = f'''{banner("lounge-cafe", "About Vista Vending", "About")}

<section class="section"><div class="container split">
  <img class="reveal" src="{P("detroit", 1200)}" alt="Detroit skyline from the river" loading="lazy">
  <div class="reveal">
    <h2>{e(ABOUT["heading"])}</h2><div class="divider left"></div>
    <p>{TAGLINE}</p>
{paras}
    <p style="margin-top:1.5rem"><a class="btn btn-green" href="contact.html">Contact Us Today</a></p>
  </div>
</div></section>

<section class="section gray"><div class="container">
  <h2 class="center">{e(ABOUT["features_heading"])}</h2><div class="divider"></div>
  <div class="features">{feat_html}</div>
</div></section>

{photo_cta("coffee-station", e(ABOUT["band_heading"]), e(ABOUT["band_text"]))}
{area_strip()}'''
    page("about", "About Us | Vista Vending, Troy MI",
         "Vista Vending is a locally owned, family-operated refreshment company in Troy, Michigan, with industry experience dating back to 2009.", body)


def build_contact():
    picks = "".join(f'<label><input type="checkbox" name="interest" value="{s[1].replace("&", "&amp;")}"> {s[1]}</label>' for s in SERVICES)
    body = f'''{banner("lounge-tables", "Contact Us", "Contact")}

<section class="section"><div class="container split contact-split" style="align-items:start">
  <div class="form-box reveal">
    <h2>{e(CONTACT["form_heading"])}</h2>
    <p class="muted">{e(CONTACT["form_intro"])}</p>
    <form class="form" name="quote" method="POST" action="/" data-netlify="true" netlify-honeypot="company-website" data-ajax>
      <input type="hidden" name="form-name" value="quote">
      <p class="hp" aria-hidden="true"><label>Leave this empty <input name="company-website" tabindex="-1" autocomplete="off"></label></p>
      <div class="row">
        <div><label for="c-name">Name</label><input id="c-name" name="name" autocomplete="name" required></div>
        <div><label for="c-co">Company</label><input id="c-co" name="company" autocomplete="organization"></div>
      </div>
      <div class="row">
        <div><label for="c-email">Email</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
        <div><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" autocomplete="tel"></div>
      </div>
      <div class="row">
        <div><label for="c-city">City</label><input id="c-city" name="city"></div>
        <div><label for="c-size">Employees or daily foot traffic</label><select id="c-size" name="size"><option value="">Select…</option><option>Under 25</option><option>25–50</option><option>50–100</option><option>100–250</option><option>250+</option></select></div>
      </div>
      <div><label for="c-reason">How can we help?</label><select id="c-reason" name="reason"><option>Get a quote for my workplace</option><option>Service or refund for a machine</option><option>Something else</option></select></div>
      <fieldset class="pick-set"><legend>Interested in</legend><div class="pick">{picks}</div></fieldset>
      <div><label for="c-msg">Message <span class="muted">(optional)</span></label><textarea id="c-msg" name="message" placeholder="Favorite snacks or drinks, healthy options, space limits, anything else"></textarea></div>
      <button class="btn btn-green" type="submit">Send Request</button>
      <div class="form-ok" role="status" aria-live="polite">Thank you! We'll be in touch shortly.</div>
      <div class="form-err" role="alert" aria-live="assertive">Sorry, your message didn't go through. Please call us at {PHONE} or email {EMAIL}.</div>
    </form>
  </div>
  <div class="reveal contact-side">
    <h2>{e(CONTACT["side_heading"])}</h2><div class="divider left"></div>
    <p>{e(CONTACT["side_text"])}</p>
    <div class="contact-info">
      <div class="item"><span class="ic">{ICON["phone"]}</span><div><strong>Phone</strong><a href="tel:{TEL}">{PHONE}</a></div></div>
      <div class="item"><span class="ic">{ICON["mail"]}</span><div><strong>Email</strong><a href="mailto:{EMAIL}">{EMAIL}</a></div></div>
      <div class="item"><span class="ic">{ICON["pin"]}</span><div><strong>Address</strong>{ADDRESS_HTML}<br><span class="muted">{e(CONTACT["service_area_note"])}</span></div></div>
    </div>
  </div>
</div></section>
{area_strip()}'''
    page("contact", "Contact Us | Vista Vending, Troy MI",
         "Contact Vista Vending in Troy, MI for a free quote on micro markets, vending, coffee and water service.", body)


def build_404():
    body = f'''<section class="section"><div class="container intro">
  <h1>Page Not Found</h1><div class="divider"></div>
  <p>Sorry, that page doesn't exist. It may have moved, or the link may be mistyped.</p>
  <p style="margin-top:1.5rem"><a class="btn btn-green" href="index.html">Go to the Home Page</a></p>
</div></section>'''
    page("404", "Page Not Found | Vista Vending", "This page could not be found.", body)


def build_seo_files():
    slugs = ["index"] + [s[0] for s in SERVICES] + ["about", "contact"]
    urls = "".join(f"  <url><loc>{SITE_URL}{'/' if s == 'index' else '/' + s}</loc></url>\n" for s in slugs)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")


if __name__ == "__main__":
    build_home()
    build_services()
    build_about()
    build_contact()
    build_404()
    build_seo_files()
