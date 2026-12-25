#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import hashlib
import html
import json
import re
import shutil
import statistics
from datetime import date
from pathlib import Path

from code_listings import load_definitions, render_listing
from hero_artwork import render_hero_artwork
from resource_links import describe_resources, load_resources, render_contents, render_groups, render_page_links
from worked_examples import render_demo, render_reply_table, render_stage

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_SOURCE = REPO_ROOT / "site-src"
PAGES_SOURCE = SITE_SOURCE / "pages"
DATA_SOURCE = SITE_SOURCE / "data"
STATIC_SOURCE = SITE_SOURCE / "static"
ABSTRACT_MODEL = REPO_ROOT / "abstract" / "rwep_abstract.py"
OUTPUT_DIRECTORY = REPO_ROOT / "site"

SITE_URL = "https://rwep2.github.io"
REPOSITORY_URL = "https://github.com/RWEP2/RWEP2.github.io"
SITE_NAME = "RWEP"
AUTHOR_NAME = "Abhishek Sengar"
AUTHOR_PROFILES = ["https://www.linkedin.com/in/abhishek-sengar", "https://github.com/monad-one"]
AUTHOR = {"@type": "Person", "name": AUTHOR_NAME, "url": f"{SITE_URL}/site/about/", "sameAs": AUTHOR_PROFILES}
LICENSE_URL = "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"
SOCIAL_IMAGE_PATH = "/site/media/social-card.png"
PAPER_PDF_PATH = "/site/paper/rwep-paper.pdf"

LONGEST_TITLE = 65
SHORTEST_DESCRIPTION = 70
LONGEST_DESCRIPTION = 165
FINGERPRINT_LENGTH = 8

TOKEN_PATTERN = re.compile(r"\{\{([\w-]+)((?: [\w-]+)*)\}\}")
REFERENCE_PATTERN = re.compile(r'(?:href|src)="(/(?!/)[^"#?]*)?(?:\?[^"#]*)?(?:#([\w-]+))?"')
ID_PATTERN = re.compile(r'\bid="([^"]+)"')
IMAGE_PATTERN = re.compile(r"<img\b[^>]*>")
HEADING_PATTERN = re.compile(r"<h1\b")


def build_site(check_files=True):
    site = load_site()
    refuse_incomplete_dates(site["pages"])
    reset_output()
    rendered_pages = [write_page(page, site) for page in site["pages"]]
    refuse_poor_search_metadata(site["pages"])
    refuse_malformed_pages(rendered_pages)
    if check_files:
        refuse_broken_links(rendered_pages)
    write_sitemap([page for page in site["pages"] if page["indexed"]])
    write_robots()
    print(f"built {len(rendered_pages)} pages")


def load_site():
    pages = [{"indexed": True, "kind": "WebPage", **page} for page in read_json(SITE_SOURCE / "pages.json")]
    return {
        "pages": pages,
        "layout": (SITE_SOURCE / "layout.html").read_text(),
        "definitions": load_definitions(ABSTRACT_MODEL),
        "questions": read_json(DATA_SOURCE / "questions.json"),
        "reply_times": read_json(DATA_SOURCE / "reply-times.json"),
        "faq": read_json(DATA_SOURCE / "faq.json"),
        "resources": load_resources(DATA_SOURCE / "resources.json"),
    }


def read_json(path):
    return json.loads(path.read_text())


def reset_output():
    if OUTPUT_DIRECTORY.exists():
        shutil.rmtree(OUTPUT_DIRECTORY)
    shutil.copytree(STATIC_SOURCE, OUTPUT_DIRECTORY, ignore=shutil.ignore_patterns(".*"))
    (REPO_ROOT / ".nojekyll").write_text("")


def write_page(page, site):
    content = fill_tokens((PAGES_SOURCE / page["source"]).read_text(), site)
    values = {
        "title": html.escape(page["title"]),
        "description": html.escape(page["description"]),
        "canonical": SITE_URL + page["path"],
        "robots": "index, follow, max-image-preview:large" if page["indexed"] else "noindex",
        "social-title": html.escape(page.get("social_title", page["title"])),
        "social-type": "article" if page["kind"] == "ScholarlyArticle" else "website",
        "social-image": SITE_URL + SOCIAL_IMAGE_PATH,
        "body-class": page["body_class"],
        "citation": render_citation_tags(page) if page["kind"] == "ScholarlyArticle" else "",
        "structured-data": render_structured_data(page, site),
        "styles": fingerprinted("/site/styles.css"),
        "script": fingerprinted("/site/site.js"),
        "repository": REPOSITORY_URL,
        "content": content,
    }
    markup = mark_current_link(replace_values(site["layout"], values), page["path"])
    target = output_path_for(page["path"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(markup)
    return {"path": page["path"], "html": markup}


def output_path_for(url_path):
    relative_path = url_path.lstrip("/")
    return REPO_ROOT / (relative_path + "index.html" if relative_path == "" or url_path.endswith("/") else relative_path)


def fingerprinted(url_path):
    source = STATIC_SOURCE / url_path.removeprefix("/site/")
    return f"{url_path}?v={hashlib.sha256(source.read_bytes()).hexdigest()[:FINGERPRINT_LENGTH]}"


def replace_values(layout, values):
    return TOKEN_PATTERN.sub(lambda match: values[match.group(1)], layout)


def fill_tokens(markup, site):
    questions = site["questions"]
    renderers = {
        "listing": lambda *names: f"<code>{render_listing(site['definitions'], names)}</code>",
        "hero-artwork": render_hero_artwork,
        "demo": lambda: render_demo(questions["demo"]),
        "stage": lambda stage: render_stage(questions["walkthrough"], stage),
        "walkthrough-question": lambda: html.escape(questions["walkthrough"]),
        "reply-table": lambda: render_reply_table(questions["demo"]),
        "reply-times": lambda: render_reply_times(site["reply_times"]),
        "median-reply": lambda: str(round(statistics.median(all_reply_times(site["reply_times"])))),
        "fastest-reply": lambda: str(round(min(all_reply_times(site["reply_times"])))),
        "slowest-reply": lambda: str(round(max(all_reply_times(site["reply_times"])))),
        "message-kinds": lambda: str(len(all_reply_times(site["reply_times"]))),
        "faq": lambda: render_faq(site["faq"]),
        "faq-highlights": lambda: render_faq([entry for entry in site["faq"] if entry.get("highlight")]),
        "resource-contents": lambda: render_contents(site["resources"]),
        "resource-groups": lambda: render_groups(site["resources"]),
        "official-links": lambda page_name: render_page_links(site["resources"], page_name),
        "repository": lambda: REPOSITORY_URL,
        "origin": lambda: SITE_URL,
    }

    def render(match):
        name, arguments = match.group(1), match.group(2).split()
        if name not in renderers:
            raise SystemExit(f"unknown token {match.group(0)}")
        return renderers[name](*arguments)

    return TOKEN_PATTERN.sub(render, markup)


def all_reply_times(reply_times):
    return [row[column] for row in reply_times["rows"] for column in ("shop_ms", "open_ms")]


def render_reply_times(reply_times):
    rows = "".join(
        f'<tr><th scope="row">{html.escape(row["message"])}</th><td>{row["shop_ms"]:.1f}</td><td>{row["open_ms"]:.1f}</td></tr>'
        for row in reply_times["rows"]
    )
    return ('<table class="numeric"><thead><tr><th scope="col">Kind of message</th><th scope="col">Shop (ms)</th>'
            f'<th scope="col">General (ms)</th></tr></thead><tbody>{rows}</tbody></table>')


def render_faq(entries):
    return '<div class="faq-list">' + "".join(
        f'<section><h3>{html.escape(entry["question"])}</h3><p>{html.escape(entry["answer"])}</p></section>'
        for entry in entries
    ) + "</div>"


def render_citation_tags(page):
    tags = {
        "citation_title": page["headline"],
        "citation_author": AUTHOR_NAME,
        "citation_publication_date": page["published"].replace("-", "/"),
        "citation_pdf_url": SITE_URL + PAPER_PDF_PATH,
        "citation_language": "en",
    }
    return "\n".join(f'<meta name="{name}" content="{html.escape(value)}">' for name, value in tags.items())


def render_structured_data(page, site):
    if not page["indexed"]:
        return ""
    graph = [describe_page(page, site)]
    if page["path"] == "/":
        graph += [describe_website(), describe_abstract_model()]
    else:
        graph.append(describe_breadcrumbs(page))
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{payload}</script>'


def describe_page(page, site):
    url = SITE_URL + page["path"]
    description = {
        "@type": page["kind"],
        "@id": f"{url}#page",
        "url": url,
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
    }
    if page["kind"] in ("TechArticle", "ScholarlyArticle"):
        description |= {
            "headline": page["headline"],
            "author": AUTHOR,
            "datePublished": page["published"],
            "image": SITE_URL + SOCIAL_IMAGE_PATH,
            "license": LICENSE_URL,
        }
    if page["kind"] == "CollectionPage":
        description["mainEntity"] = describe_resources(site["resources"])
    if page["kind"] == "ProfilePage":
        description["mainEntity"] = AUTHOR | {"image": f"{SITE_URL}/site/media/author.jpg"}
    if page["kind"] == "FAQPage":
        description["mainEntity"] = [
            {"@type": "Question", "name": entry["question"], "acceptedAnswer": {"@type": "Answer", "text": entry["answer"]}}
            for entry in site["faq"]
        ]
    return description


def describe_website():
    return {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "url": f"{SITE_URL}/",
        "name": SITE_NAME,
        "alternateName": ["RWEP Engine", "Read-Wire-Execute-Print"],
        "inLanguage": "en",
    }


def describe_abstract_model():
    return {
        "@type": "SoftwareSourceCode",
        "name": "RWEP abstract model",
        "description": "A small, runnable model of the Read-Wire-Execute-Print cycle.",
        "codeRepository": REPOSITORY_URL,
        "programmingLanguage": "Python",
        "license": LICENSE_URL,
        "author": AUTHOR,
    }


def describe_breadcrumbs(page):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": page["breadcrumb"], "item": SITE_URL + page["path"]},
        ],
    }


def mark_current_link(markup, url_path):
    return markup.replace(f'<a data-nav href="{url_path}"', f'<a data-nav aria-current="page" href="{url_path}"')


def refuse_incomplete_dates(pages):
    stop_on("dates must be written as YYYY-MM-DD", [
        f"{page['path']} {field} is {page[field]}"
        for page in pages
        for field in ("published", "updated")
        if field in page and not is_complete_date(page[field])
    ])


def is_complete_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def refuse_poor_search_metadata(pages):
    problems = []
    indexed_pages = [page for page in pages if page["indexed"]]
    for page in indexed_pages:
        if len(page["title"]) > LONGEST_TITLE:
            problems.append(f"{page['path']} title has {len(page['title'])} characters, the limit is {LONGEST_TITLE}")
        if not SHORTEST_DESCRIPTION <= len(page["description"]) <= LONGEST_DESCRIPTION:
            problems.append(f"{page['path']} description has {len(page['description'])} characters")
    for field in ("title", "description"):
        if len({page[field] for page in indexed_pages}) < len(indexed_pages):
            problems.append(f"two pages share a {field}")
    stop_on("poor search metadata", problems)


def refuse_malformed_pages(rendered_pages):
    problems = []
    for page in rendered_pages:
        ids = ID_PATTERN.findall(page["html"])
        repeated_ids = sorted({name for name in ids if ids.count(name) > 1})
        if repeated_ids:
            problems.append(f"{page['path']} repeats ids: {', '.join(repeated_ids)}")
        if len(HEADING_PATTERN.findall(page["html"])) != 1:
            problems.append(f"{page['path']} must have exactly one h1")
        if any("alt=" not in image for image in IMAGE_PATTERN.findall(page["html"])):
            problems.append(f"{page['path']} has an image without alt text")
    stop_on("malformed pages", problems)


def refuse_broken_links(rendered_pages):
    ids_by_path = {page["path"]: set(ID_PATTERN.findall(page["html"])) for page in rendered_pages}
    problems = []
    for page in rendered_pages:
        for path, fragment in REFERENCE_PATTERN.findall(page["html"]):
            target = path or page["path"]
            if not output_path_for(target).is_file():
                problems.append(f"{page['path']} -> {target}")
            elif fragment and target in ids_by_path and fragment not in ids_by_path[target]:
                problems.append(f"{page['path']} -> {target}#{fragment}")
    if not (REPO_ROOT / SOCIAL_IMAGE_PATH.lstrip("/")).is_file():
        problems.append(f"missing {SOCIAL_IMAGE_PATH}, run scripts/render_media.py")
    stop_on("broken links", problems)


def stop_on(heading, problems):
    if problems:
        raise SystemExit(f"{heading}:\n  " + "\n  ".join(problems))


def write_sitemap(pages):
    entries = "".join(
        f"  <url><loc>{SITE_URL}{page['path']}</loc><lastmod>{page['updated']}</lastmod></url>\n" for page in pages
    )
    (REPO_ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}</urlset>\n'
    )


def write_robots():
    (REPO_ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")


if __name__ == "__main__":
    build_site()
