# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import html
import json
from urllib.parse import urlsplit


def load_resources(source_path):
    resources = json.loads(source_path.read_text())
    links = all_links(resources)
    problems = [f"{link['url']} must use https" for link in links if not link["url"].startswith("https://")]
    for field in ("name", "url"):
        values = [link[field] for link in links]
        problems += [f"{value} is listed twice" for value in sorted(set(values)) if values.count(value) > 1]
    known_names = {link["name"] for link in links}
    problems += [
        f"{page_name} links to unknown resource {name}"
        for page_name, names in resources["page_links"].items()
        for name in names
        if name not in known_names
    ]
    if problems:
        raise SystemExit(f"{source_path.name}:\n  " + "\n  ".join(problems))
    return resources


def all_links(resources):
    return [link for group in resources["groups"] for link in group["links"]]


def render_contents(resources):
    entries = "".join(
        f'<li><a href="#{group["id"]}">{html.escape(group["title"])}</a></li>' for group in resources["groups"]
    )
    return f"<ul>{entries}</ul>"


def render_groups(resources):
    return "".join(
        f'<section class="resource-group" aria-labelledby="{group["id"]}">'
        f'<div><h2 id="{group["id"]}">{html.escape(group["title"])}</h2><p>{html.escape(group["lead"])}</p></div>'
        f'{render_links(group["links"])}</section>'
        for group in resources["groups"]
    )


def render_page_links(resources, page_name):
    links_by_name = {link["name"]: link for link in all_links(resources)}
    return render_links([links_by_name[name] for name in resources["page_links"][page_name]])


def render_links(links):
    rows = "".join(
        f'<li><a href="{html.escape(link["url"])}" rel="noopener external">{html.escape(link["name"])}</a>'
        f'<span class="resource-host">{html.escape(host_of(link["url"]))}</span>'
        f'<p>{html.escape(link["summary"])}</p></li>'
        for link in links
    )
    return f'<ul class="resource-links">{rows}</ul>'


def host_of(url):
    return urlsplit(url).netloc.removeprefix("www.")


def describe_resources(resources):
    return {
        "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": link["name"], "url": link["url"]}
            for position, link in enumerate(all_links(resources), start=1)
        ],
    }
