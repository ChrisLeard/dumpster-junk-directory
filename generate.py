#!/usr/bin/env python3
"""Build static HTML into public/ from templates/ and content/."""

from __future__ import annotations

import re
import shutil
import sys
from datetime import date
from pathlib import Path

from config import BASE_URL, SITE_NAME, SITE_TAGLINE

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
PUBLIC = ROOT / "public"

FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def fail(message: str) -> None:
    print(f"generate.py: {message}", file=sys.stderr)
    sys.exit(1)


def parse_front_matter(text: str, path: Path) -> tuple[dict[str, str], str]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        fail(f"{path} must start with YAML-like front matter between --- lines")
    meta: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            fail(f"{path} has a front-matter line without a colon: {raw_line!r}")
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    return meta, match.group(2).lstrip("\n")


def rel_prefix(slug: str) -> str:
    slug = slug.strip("/")
    if not slug:
        return ""
    depth = len(Path(slug).parts)
    return "../" * depth


def load_pages() -> list[dict]:
    pages = []
    for path in sorted(CONTENT.rglob("*.html")):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
        for required in ("title", "slug", "description"):
            if required not in meta:
                fail(f"{path} is missing front-matter field {required!r}")
        slug = meta["slug"].strip("/")
        pages.append(
            {
                "title": meta["title"],
                "slug": slug,
                "description": meta["description"],
                "nav_label": meta.get("nav_label", ""),
                "nav_order": int(meta["nav_order"]) if meta.get("nav_order") else None,
                "body": body,
                "source": path,
            }
        )
    slugs = [p["slug"] for p in pages]
    if len(slugs) != len(set(slugs)):
        fail(f"duplicate slugs: {slugs}")
    return pages


def render_nav(current_slug: str, pages: list[dict], prefix: str) -> str:
    items = [p for p in pages if p["nav_label"] and p["nav_order"] is not None]
    items.sort(key=lambda p: p["nav_order"])
    parts = ['<ul class="nav-list">']
    for page in items:
        href = prefix if page["slug"] == "" else f"{prefix}{page['slug']}/"
        if href == "":
            href = "./"
        current = " aria-current=\"page\"" if page["slug"] == current_slug else ""
        parts.append(
            f'<li><a href="{href}"{current}>{page["nav_label"]}</a></li>'
        )
    parts.append("</ul>")
    return "\n".join(parts)


def fill(template: str, values: dict[str, str]) -> str:
    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            fail(f"template has unknown placeholder {{{{{key}}}}}")
        return values[key]

    return re.sub(r"\{\{\s*([a-z_]+)\s*\}\}", repl, template)


def write_robots() -> None:
    text = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )
    (PUBLIC / "robots.txt").write_text(text, encoding="utf-8")


def write_sitemap(pages: list[dict]) -> None:
    today = date.today().isoformat()
    urls = []
    for page in pages:
        loc = f"{BASE_URL}/" if page["slug"] == "" else f"{BASE_URL}/{page['slug']}/"
        urls.append(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            "  </url>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (PUBLIC / "sitemap.xml").write_text(xml, encoding="utf-8")


def main() -> None:
    if not BASE_URL or BASE_URL.endswith("/"):
        fail("BASE_URL must be set in config.py and must not have a trailing slash")
    template = (TEMPLATES / "base.html").read_text(encoding="utf-8")
    pages = load_pages()
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir(parents=True)
    if ASSETS.exists():
        shutil.copytree(ASSETS, PUBLIC, dirs_exist_ok=True)

    for page in pages:
        prefix = rel_prefix(page["slug"])
        home_href = prefix if prefix else "./"
        shared = {
            "site_name": SITE_NAME,
            "site_tagline": SITE_TAGLINE,
            "base_url": BASE_URL,
            "rel_prefix": prefix,
            "home_href": home_href,
            "year": str(date.today().year),
        }
        body = fill(page["body"], shared)
        html = fill(
            template,
            {
                **shared,
                "title": page["title"],
                "description": page["description"],
                "canonical": (
                    f"{BASE_URL}/"
                    if page["slug"] == ""
                    else f"{BASE_URL}/{page['slug']}/"
                ),
                "css_href": f"{prefix}css/site.css",
                "nav": render_nav(page["slug"], pages, prefix),
                "content": body,
            },
        )
        if "—" in html:
            fail(f"{page['source']} (or the template) contains an em dash")
        out_dir = PUBLIC if page["slug"] == "" else PUBLIC / page["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        print(f"wrote {out_dir.relative_to(ROOT)}/index.html")

    write_robots()
    write_sitemap(pages)
    (PUBLIC / ".nojekyll").write_text("", encoding="utf-8")
    print(f"wrote public/robots.txt and public/sitemap.xml using BASE_URL={BASE_URL}")
    print(f"built {len(pages)} pages")


if __name__ == "__main__":
    main()
