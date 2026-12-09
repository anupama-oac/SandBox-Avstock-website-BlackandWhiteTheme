#!/usr/bin/env python3
"""
Build script for AVSTOCK website.
Inlines shared header.html and footer.html directly into all HTML pages at build time,
eliminating runtime JavaScript fetch calls, layout shifts (CLS), and SEO crawling issues.

Run:
    python build.py
"""

import re
import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

HEADER_FILE = os.path.join(ROOT_DIR, "header.html")
FOOTER_FILE = os.path.join(ROOT_DIR, "footer.html")

PAGES = [
    "index.html",
    "about.html",
    "spare.html",
    "aog.html",
    "contact.html",
    "repair-service.html",
    "exchange-service.html",
    "surplus-service.html",
    "pooling-service.html",
    "maintenance-service.html",
    "consignment-service.html",
]

def load_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def build_page(page_name, header_html, footer_html):
    file_path = os.path.join(ROOT_DIR, page_name)
    if not os.path.exists(file_path):
        print(f"Skipping {page_name} (file not found)")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Replace or insert Header
    if "<!-- Header Start -->" in content and "<!-- Offcanvas End -->" in content:
        header_pattern = re.compile(
            r"<!-- Header Start -->.*?(?:<!-- Offcanvas End -->\s*(?:<!--[^\n]*-->\s*)?<script>.*?applyInlineActiveHighlight.*?</script>|<!-- Offcanvas End -->)",
            re.DOTALL
        )
        content = header_pattern.sub(header_html, content, count=1)
    elif '<div id="header-placeholder"></div>' in content:
        old_offcanvas_pattern = re.compile(
            r'<div id="header-placeholder"></div>\s*(?:<!--\s*Offcanvas Start\s*-->.*?<!--\s*Offcanvas End\s*-->)?',
            re.DOTALL
        )
        content = old_offcanvas_pattern.sub(header_html, content, count=1)

    # 2. Replace or insert Footer
    if "<!-- Footer Section Start -->" in content and "<!-- Footer Section End -->" in content:
        footer_pattern = re.compile(
            r"<!-- Footer Section Start -->.*?<!-- Footer Section End -->",
            re.DOTALL
        )
        content = footer_pattern.sub(footer_html, content, count=1)
    elif '<div id="footer-placeholder"></div>' in content:
        content = content.replace('<div id="footer-placeholder"></div>', footer_html, 1)

    # 3. Remove runtime fetch('header.html') / fetch('footer.html') script
    fetch_pattern = re.compile(
        r"<!--\s*(?:SCRIPT TO LOAD|Auto Load)[^>]*-->\s*<script>\s*fetch\(['\"]\.\./header\.html['\"]\).*?</script>\s*",
        re.DOTALL | re.IGNORECASE
    )
    content = fetch_pattern.sub("", content)

    fetch_pattern2 = re.compile(
        r"<!--\s*(?:SCRIPT TO LOAD|Auto Load)[^>]*-->\s*<script>\s*fetch\(['\"]header\.html['\"]\).*?</script>\s*",
        re.DOTALL | re.IGNORECASE
    )
    content = fetch_pattern2.sub("", content)

    plain_fetch_pattern = re.compile(
        r"<script>\s*fetch\(['\"](?:\.\./)?header\.html['\"]\).*?</script>\s*",
        re.DOTALL | re.IGNORECASE
    )
    content = plain_fetch_pattern.sub("", content)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Built: {page_name}")

def main():
    print("Loading shared components...")
    header_html = load_file(HEADER_FILE)
    footer_html = load_file(FOOTER_FILE)

    print(f"Inlining shared navigation and footer into {len(PAGES)} pages...")
    for page in PAGES:
        build_page(page, header_html, footer_html)

    print("Build complete! All pages now contain shared navigation and footer in initial HTML.")

if __name__ == "__main__":
    main()
