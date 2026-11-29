#!/usr/bin/env python3
"""Check local links and heading anchors in the built mdBook.

Usage: python3 scripts/check-book-links.py [target/book]

Every relative href and src in the rendered chapters must point to a file in
the book, and every #fragment to an id on the page it names. External links
are not fetched. Exits with status 1 and lists the broken links otherwise.
"""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Pages mdBook generates around the chapters: the all-in-one print page
# repeats every chapter, 404.html uses site-absolute links, and toc.html is
# the sidebar, whose links are checked through the chapters themselves.
SKIP = {"print.html", "404.html", "toc.html"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.ids.add(attrs["name"])
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append((attr, attrs[attr], self.getpos()[0]))


def parse(path, cache):
    if path not in cache:
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        cache[path] = page
    return cache[path]


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "target/book").resolve()
    if not (root / "index.html").is_file():
        sys.exit(f"{root}/index.html not found: build the book first (mdbook build)")

    cache, broken, checked = {}, [], 0
    for page_path in sorted(root.rglob("*.html")):
        if page_path.name in SKIP and page_path.parent == root:
            continue
        page = parse(page_path, cache)
        for attr, link, line in page.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc or link.startswith(("mailto:", "javascript:")):
                continue
            checked += 1
            target = page_path if not parts.path else (page_path.parent / unquote(parts.path)).resolve()
            if target.is_dir():
                target = target / "index.html"
            where = f"{page_path.relative_to(root)}:{line}"
            if not target.is_file() or root not in target.parents and target != root:
                broken.append(f"{where}: {attr}={link!r}: no such file")
                continue
            if parts.fragment and target.suffix == ".html":
                if unquote(parts.fragment) not in parse(target, cache).ids:
                    broken.append(f"{where}: {attr}={link!r}: no such anchor")

    if broken:
        print("\n".join(broken))
        sys.exit(f"{len(broken)} broken of {checked} local links")
    print(f"{checked} local links OK")


if __name__ == "__main__":
    main()
