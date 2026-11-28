"""Site-wide settings. Change BASE_URL once hosting exists."""

# Public origin with no trailing slash. Used in sitemap.xml, robots.txt,
# and canonical URLs. Keep this as a single constant so a nightly run
# (or a later domain decision) only has to edit this file and regenerate.
BASE_URL = "https://chrisleard.github.io/dumpster-junk-directory"

SITE_NAME = "Dumpster and Junk Directory"
SITE_TAGLINE = "Plain guides for dumpster rental and junk removal."
