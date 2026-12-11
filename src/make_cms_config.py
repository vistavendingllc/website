#!/usr/bin/env python3
"""Writes site/admin/config.yml: the editing dashboard's settings and its list of editable fields.

Every key in content/*.json must have a field here, or the dashboard drops it on save.
Run after changing either:  python3 src/make_cms_config.py
(The file is JSON, which is also valid YAML.)
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "vistavendingllc/website"   # GitHub repository the dashboard saves to

ICONS = [("Layers", "layers"), ("Clock", "clock"), ("Leaf (healthy)", "leaf"), ("Sliders (custom)", "sliders"),
         ("Wrench (service)", "wrench"), ("House", "home")]


def s(name, label, hint=None):
    f = {"label": label, "name": name, "widget": "string"}
    if hint: f["hint"] = hint
    return f


def t(name, label, hint=None):
    f = {"label": label, "name": name, "widget": "text"}
    if hint: f["hint"] = hint
    return f


def items(name, label, hint=None):
    f = {"label": label, "name": name, "widget": "list", "min": 1,
         "field": {"label": "Item", "name": "item", "widget": "string"}}
    if hint: f["hint"] = hint
    return f


def features(name="features", label="Three highlight boxes"):
    return {"label": label, "name": name, "widget": "list", "allow_add": False, "min": 3, "max": 3,
            "hint": "The three boxes with an icon, heading and short text.",
            "summary": "{{fields.heading}}",
            "fields": [{"label": "Icon", "name": "icon", "widget": "select",
                        "options": [{"label": a, "value": b} for a, b in ICONS]},
                       s("heading", "Heading"), t("text", "Text")]}


def faqs():
    return {"label": "Frequently asked questions", "name": "faqs", "widget": "list", "min": 1,
            "summary": "{{fields.question}}",
            "hint": "Add, remove or reorder questions. Drag to reorder.",
            "fields": [s("question", "Question"), t("answer", "Answer")]}


def band(hint="The dark photo banner near the bottom of the page, above the phone number."):
    return [s("band_heading", "Bottom banner heading", hint), t("band_text", "Bottom banner text")]


SERVICE_NAMES = [("micro-markets", "Micro Markets"), ("vending", "Vending Machines"), ("coffee", "Coffee Services"),
                 ("water", "Water Solutions"), ("break-rooms", "Customized Break Rooms")]

config = {
    "backend": {"name": "github", "repo": REPO, "branch": "main",
                "commit_messages": {"update": "Website edit: {{slug}} (from the dashboard)"}},
    "site_url": "https://vistavendingllc.com",
    "display_url": "https://vistavendingllc.com",
    "logo_url": "/img/logo-header.png",
    "media_folder": "site/img/uploads",
    "public_folder": "/img/uploads",
    "collections": [
        {"name": "general", "label": "Business info", "format": "json", "editor": {"preview": False},
         "files": [{"name": "business", "label": "Phone, email, address & company description",
                    "file": "content/business.json",
                    "fields": [
                        s("phone", "Phone number", "Shown in the top bar, footer and contact page. Calls go to this number."),
                        s("email", "Email address", "Shown on every page. Contact form messages are set up separately in Netlify."),
                        s("street", "Street address"), s("city", "City"), s("state", "State (2 letters)"), s("zip", "ZIP code"),
                        s("top_bar_left", "Top bar: left text", "Small text at the very top of every page, e.g. the response time."),
                        s("top_bar_right", "Top bar: right text"),
                        t("company_description", "Company description",
                          "Shown under the main heading on the Home page and as the first paragraph on the About page. Google also uses it."),
                        s("service_area", "Service area line", "The blue strip above the footer on every page."),
                        t("footer_text", "Footer text", "Short line under the logo in the footer.")]}]},
        {"name": "pages", "label": "Pages", "format": "json", "editor": {"preview": False},
         "files": [
             {"name": "home", "label": "Home page", "file": "content/home.json", "fields": [
                 {"label": "Slideshow at the top", "name": "slides", "widget": "list", "allow_add": False, "min": 4, "max": 4,
                  "hint": "Four slides, in order. The photos and where each button goes stay the same.",
                  "summary": "{{fields.title}}",
                  "fields": [s("title", "Slide heading"), s("text", "Slide text"), s("button", "Button text")]},
                 s("intro_heading", "Main heading", "The large heading under the slideshow. Important for Google."),
                 s("partner_heading", "\"One partner\" section: heading"),
                 t("partner_text", "\"One partner\" section: paragraph"),
                 items("partner_checklist", "\"One partner\" section: checkmark list"),
                 s("options_heading", "\"Options\" section: heading"),
                 t("options_text", "\"Options\" section: paragraph"),
                 *band()]},
             *[{"name": slug, "label": f"{label} page", "file": f"content/services/{slug}.json", "fields": [
                 t("card_text", "Short description", "Shown on this service's card on the Home page and other service pages."),
                 s("intro_heading", "Main heading"),
                 t("intro_text", "Main paragraph"),
                 items("includes", "Checkmark list", "The two-column list of what's included."),
                 s("button", "Main button text", "The green button under the checkmark list. It goes to the Contact page."),
                 features(),
                 faqs(),
                 *band()]} for slug, label in SERVICE_NAMES],
             {"name": "about", "label": "About page", "file": "content/about.json", "fields": [
                 s("heading", "Heading"),
                 {"label": "Paragraphs", "name": "paragraphs", "widget": "list", "min": 1,
                  "hint": "The first paragraph is the Company description from Business info. These follow it.",
                  "field": {"label": "Paragraph", "name": "paragraph", "widget": "text"}},
                 s("features_heading", "Highlight section heading"),
                 features(),
                 *band()]},
             {"name": "contact", "label": "Contact page", "file": "content/contact.json", "fields": [
                 s("form_heading", "Form heading"),
                 t("form_intro", "Text above the form"),
                 s("side_heading", "Right side heading"),
                 t("side_text", "Right side text"),
                 s("service_area_note", "Note under the address")]},
         ]},
    ],
}

out = ROOT / "site" / "admin" / "config.yml"
out.write_text(json.dumps(config, indent=2) + "\n")
print("wrote", out.relative_to(ROOT))
