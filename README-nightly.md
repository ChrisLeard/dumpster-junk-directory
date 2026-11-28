# How to add a page and republish (nightly)

This repo is a tiny static site. Page sources live in `content/`. A generator wraps them in `templates/base.html` and writes HTML into `public/` (not `dist/`, `build/`, or `out/`). Run all commands from this `site/` directory.

## 0. Once per machine

You need Python 3. No packages to install.

If a domain or host now exists, edit `config.py` and set `BASE_URL` to the public origin with no trailing slash (for example `https://www.example.org`). You can also change `SITE_NAME`. Then regenerate so `sitemap.xml`, `robots.txt`, and canonical URLs pick up the change.

## 1. Add a page

1. Copy `templates/new-page.example.html` to a new file under `content/`. Use a folder for guides, for example `content/guides/your-slug.html`.
2. Fill in the front matter between the `---` lines:
   - `title`: page title (also used in the browser tab).
   - `slug`: URL path without a leading or trailing slash. Use a blank `slug:` for the home page only. A slug of `guides/your-slug` becomes `public/guides/your-slug/index.html`.
   - `description`: one or two plain sentences.
   - `nav_label` and `nav_order`: include these only if the page should appear in the top navigation. Skip both (or leave `nav_label` empty) for pages that should stay out of the nav.
3. Write the HTML inside the `<article>`. Keep the tone factual. Cite sources with ordinary links. Do not invent prices, ratings, or statistics. Do not copy text from other sites. Do not use em dashes. Do not add affiliate tracking links unless the disclosure page has been updated and a program was actually joined.
4. For links to other pages on this site, use the `{{ rel_prefix }}` prefix, for example `href="{{ rel_prefix }}guides/dumpster-sizes/"`. That keeps links working when you open the files locally and when the site is served from a host.

## 2. Regenerate the site (this also rebuilds the sitemap)

```bash
python3 generate.py
```

The script will:

- Rebuild every page in `public/`
- Copy `assets/` (including `css/site.css`) into `public/`
- Write `public/sitemap.xml` and `public/robots.txt` from `BASE_URL` in `config.py`
- Stop with an error if a page is missing front matter, if a slug is duplicated, or if an em dash (`—`) slipped into the output

Open the new file under `public/` and click the nav, footer, and in-page links. Optional local server (from `public/`):

```bash
python3 -m http.server 8000
```

Then visit `http://127.0.0.1:8000/`.

## 3. Commit

```bash
git status
git add content templates assets generate.py config.py public README-nightly.md
git status
git commit -m "Add [page title] and regenerate public site."
```

Do not force-push, and do not change git history. Hosting is not set up yet, so a commit here is enough until someone connects GitHub Pages or Netlify to this repo.

## Checklist before you walk away

- [ ] Facts are cited; no invented prices or reviews
- [ ] `python3 generate.py` completed without errors
- [ ] New URL is in `public/sitemap.xml`
- [ ] Internal links work from the new page and from Home
- [ ] Changes are committed in this `site/` repo
