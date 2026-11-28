# Dumpster and Junk Directory

Static site sources and generated files for an early directory about dumpster rental and junk removal.

- Edit pages in `content/`
- Shared layout: `templates/base.html`
- Public origin and site name: `config.py` (`BASE_URL` is a placeholder until hosting exists)
- Build: `python3 generate.py` (output is `public/`)
- Nightly instructions: [README-nightly.md](README-nightly.md)

Intended GitHub Pages URL: https://chrisleard.github.io/dumpster-junk-directory/  
Intended repo: https://github.com/ChrisLeard/dumpster-junk-directory  
See [README-nightly.md](README-nightly.md) for how to publish `public/` to the `gh-pages` branch.
