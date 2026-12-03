from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.images = []
        self.headings = []
        self.in_heading = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "img":
            self.images.append(attrs)
        if tag == "h1":
            self.in_heading = True
    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_heading = False
    def handle_data(self, data):
        if self.in_heading and data.strip():
            self.headings.append(data.strip())

def test_local_assets_and_anchor_links_exist():
    html = (ROOT / "index.html").read_text()
    parser = SiteParser()
    parser.feed(html)
    assert {"main", "work", "path", "about", "contact"}.issubset(parser.ids)
    assert parser.headings
    for href in parser.links:
        parts = urlsplit(href)
        if parts.scheme or parts.netloc:
            continue
        if parts.path:
            assert (ROOT / parts.path.split("?", 1)[0]).exists(), href
        if parts.fragment:
            assert parts.fragment in parser.ids, href
    assert parser.images and all(image.get("alt") for image in parser.images)

def test_page_metadata_accessibility_and_reduced_motion():
    html = (ROOT / "index.html").read_text()
    css = (ROOT / "styles.css").read_text()
    assert '<html lang="en">' in html
    assert 'name="description"' in html
    assert 'href="#main"' in html and 'id="main"' in html
    assert "prefers-reduced-motion: reduce" in css
    assert "aria-expanded" in html
    assert "Source repository is private" in html
    assert "Task-Manager-App" not in html
    assert "stock-portfolio-manager-web-app" in html
