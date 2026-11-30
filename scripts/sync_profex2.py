"""Publish approved ProfEx 2 Drive files in a separate website directory."""
import json
import os
import re
import shutil
from collections import defaultdict
from pathlib import Path

from sync_media import api_json, esc, sync_doc_images, sync_sheet, sync_slides
from site_links import rewrite_html

SOURCE = Path(__file__).with_name("profex2-files.json").resolve()
CATEGORIES = {
    "02 Observations": ("observations.html", "Observations", "School observations, student feedback and mentor feedback."),
    "03 Professional Goals": ("goals.html", "Professional goals", "Goals, action steps, evaluations and evidence."),
    "04 Weekly Reflections": ("reflections.html", "Weekly reflections", "Reflections on teaching and learning during the placement."),
    "05 Professional Standards": ("standards.html", "Professional standards", "Evidence for Standards 1, 4 and 5."),
    "06 Teaching & Planning": ("teaching.html", "Teaching & planning", "Unit planning, lesson plans, resources and learning events."),
    "07 References": ("references.html", "References", "Professional reading and supporting sources."),
}
DRIVE_FILES = "https://www.googleapis.com/drive/v3/files"
EMPTY = "<p>No content has been published here yet.</p>"


def page(title, body, description=""):
    nav = "".join(
        f'<a href="{slug}">{esc(label)}</a>' for slug, label, _ in CATEGORIES.values()
    )
    intro = f"<p>{esc(description)}</p>" if description else ""
    return f"""<!doctype html>
<html lang="en-NZ">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | ProfEx 2</title><link rel="stylesheet" href="../portfolio-v2.css">
<script defer src="../script.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="sitehead"><div class="headinner">
<a class="brand" href="../index.html"><span class="monogram">HJ</span><span>Haaris Jamil <small>Professional Experience 2</small></span></a>
<button class="menu" aria-controls="nav" aria-expanded="false">Menu ☰</button>
<nav id="nav" aria-label="Main navigation"><a href="../index.html">Home</a><a href="../about.html">About Me</a>{nav}</nav>
</div></header>
<main id="main"><section class="section"><div class="shell">
<div class="sectionhead"><p class="eyebrow"><a href="index.html">Professional Experience 2</a></p>
<h2>{esc(title)}</h2>{intro}</div>
{body}
</div></section></main>
<footer><div class="shell footinner"><strong>Haaris Jamil · ProfEx 2</strong>
<a href="../profex1.html">Professional Experience 1</a></div></footer></body></html>
"""


def file_page(item):
    name = item["name"]
    category = item["folders"][0]
    if re.fullmatch(r"Week \d+", name) and category == "04 Weekly Reflections":
        return f"reflection-week-{name.split()[-1]}.html"
    if re.fullmatch(r"(?:Goal|Standard) \d+", name) and category in ("03 Professional Goals", "05 Professional Standards"):
        return name.lower().replace(" ", "-") + ".html"
    if name == "00 Learning Events Register":
        return "learning-events.html"
    return f'{item["type"]}-{item["id"]}.html'


def write(path, content):
    dest = Path(path)
    if not dest.exists() or dest.read_text(encoding="utf-8") != content:
        dest.write_text(content, encoding="utf-8")


def write_hubs(items, published):
    cards = "".join(
        f'<a class="topic-card" href="{slug}"><h3>{esc(label)}</h3><p>{esc(desc)}</p></a>'
        for slug, label, desc in CATEGORIES.values()
    )
    report_cards = []
    for item in items:
        if item["folders"][-1] != "Placement reports":
            continue
        route = published.get(item["id"])
        title = esc(item["name"])
        label = f'<a class="report-link" href="{route}">{title}</a>' if route else title
        report_cards.append(f'<article class="report-card"><h3>{label}</h3></article>')
    status = "" if any(item["id"] in published for item in items if item["folders"][-1] == "Placement reports") else EMPTY
    reports = (
        '<section class="portfolio-source-group" aria-labelledby="placement-reports">'
        '<h3 id="placement-reports">Placement reports</h3>' + status
        + '<div class="topic-card-grid">' + "".join(report_cards) + '</div></section>'
    )
    write("index.html", page("Professional Experience 2", f'<div class="topic-card-grid">{cards}</div>' + reports))
    for category, (slug, label, desc) in CATEGORIES.items():
        groups = defaultdict(list)
        for item in items:
            if item["folders"][0] == category and item["id"] in published:
                folders = item["folders"][1:]
                if len(folders) > 1 and folders[-1] in ("Class 1", "Class 2"):
                    folders = [folders[-1], *folders[:-1]]
                groups[" / ".join(folders)].append(item)
        if category in ("03 Professional Goals", "04 Weekly Reflections", "05 Professional Standards"):
            cards = "".join(
                f'<a class="topic-card" href="{published[item["id"]]}"><h3>{esc(item["name"])}</h3></a>'
                for entries in groups.values() for item in entries
            )
            write(slug, page(label, f'<div class="topic-card-grid">{cards}</div>' if cards else EMPTY, desc))
            continue
        sections = []
        for group, entries in sorted(groups.items()):
            list_items = "".join(
                f'<li><a href="{published[item["id"]]}">{esc(item["name"])}</a></li>'
                for item in entries
            )
            heading = f"<h3>{esc(group)}</h3>" if group else ""
            sections.append(f'<section class="portfolio-source-group">{heading}<ul class="observation-links">{list_items}</ul></section>')
        body = f'<div class="portfolio-sources">{"".join(sections)}</div>' if sections else EMPTY
        write(slug, page(label, body, desc))


def render_file(session, item, modified, previous, render_doc):
    file_id, name = item["id"], item["name"]
    entry = {"id": file_id, "name": name, "modifiedTime": modified}
    state = {}
    if item["type"] == "document":
        doc = api_json(session, f"https://docs.googleapis.com/v1/documents/{file_id}", params={"includeTabsContent": "true"})
        body = render_doc(doc).strip()
        if body:
            body, warnings = sync_doc_images(doc, body, file_id, modified, previous)
            if warnings:
                raise RuntimeError("Some document images could not be published")
            body = f'<article class="native-reflection"><div class="reflection-prose">{body}</div></article>'
    elif item["type"] == "spreadsheet":
        _, _, body, warnings = sync_sheet(session, entry, previous)
        if warnings:
            print(f"ProfEx 2 sheet limits for {name}: {', '.join(warnings)}", flush=True)
        if '<table class="sheet-table">' not in body:
            body = ""
    else:
        deck = api_json(session, f"https://slides.googleapis.com/v1/presentations/{file_id}", params={"fields": "slides(pageElements(objectId))"})
        if any(slide.get("pageElements") for slide in deck.get("slides", [])):
            _, _, body, state = sync_slides(session, entry, {file_id: previous})
        else:
            body = ""
    return body, state


def sync(session, render_doc):
    items = json.loads(SOURCE.read_text(encoding="utf-8"))
    directory = Path("profex2")
    directory.mkdir(exist_ok=True)
    previous_cwd = Path.cwd()
    os.chdir(directory)
    try:
        manifest = Path("../.sync-manifest/profex2.json")
        manifest.parent.mkdir(exist_ok=True)
        previous = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
        active = {}
        published = {}
        failures = 0
        for original in items:
            file_id = original["id"]
            route = file_page(original)
            old = previous.get(file_id, {})
            try:
                data = api_json(session, f"{DRIVE_FILES}/{file_id}", params={"fields": "name,mimeType,modifiedTime,trashed"})
                if data.get("trashed"):
                    continue
                if data["mimeType"] != f'application/vnd.google-apps.{original["type"]}':
                    raise RuntimeError("Drive file type changed")
                modified = data["modifiedTime"]
                item = {**original, "name": data["name"]}
                if old.get("modifiedTime") == modified and (not old.get("page") or Path(route).is_file()):
                    active[file_id] = old
                else:
                    body, cache = render_file(session, item, modified, old, render_doc)
                    active[file_id] = {**cache, "modifiedTime": modified, "name": item["name"]}
                    if body:
                        back = CATEGORIES[item["folders"][0]][0]
                        write(route, page(item["name"], body + f'<p><a href="{back}">← Back to section</a></p>'))
                        active[file_id]["page"] = route
                if active[file_id].get("page"):
                    published[file_id] = route
            except Exception as error:
                failures += 1
                print(f'ProfEx 2 could not sync {original["name"]}: {error}', flush=True)
                if old.get("page") and Path(route).is_file():
                    active[file_id] = old
                    published[file_id] = route
        for item in items:
            file_id = item["id"]
            if file_id in published:
                path = Path(published[file_id])
                markup, _ = rewrite_html(path.read_text(encoding="utf-8"), published, {})
                write(path, markup)
            elif file_id in active or file_id in previous:
                Path(file_page(item)).unlink(missing_ok=True)
                for media in ("doc-images", "slides"):
                    shutil.rmtree(Path("assets") / media / file_id, ignore_errors=True)
        write_hubs([{**item, "name": active.get(item["id"], {}).get("name", item["name"])} for item in items], published)
        write(manifest, json.dumps(active, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        print(f"ProfEx 2 checked {len(items)} source files: {len(published)} published, {failures} errors.", flush=True)
    finally:
        os.chdir(previous_cwd)
