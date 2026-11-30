"""Check citation exports against the rendered book's metadata and heading IDs."""
from html.parser import HTMLParser
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

BOOK = Path(__file__).resolve().parents[1] / "book" / "_book"


class CitationPage(HTMLParser):
    def __init__(self, filename):
        super().__init__()
        self.entries = []
        self.ids = set()
        self.url = None
        self.in_entry = False
        self.feed((BOOK / filename).read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "meta" and attrs.get("name") == "citation_fulltext_html_url":
            self.url = attrs["content"]
        if tag == "pre" and "cite-this-text" in attrs.get("class", "").split():
            self.entries.append("")
            self.in_entry = True

    def handle_data(self, text):
        if self.in_entry:
            self.entries[-1] += text

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_entry = False


with ZipFile(BOOK / "the-art-of-pivoting.epub") as epub:
    package = ElementTree.fromstring(epub.read(next(n for n in epub.namelist() if n.endswith(".opf"))))
    dc = {"dc": "http://purl.org/dc/elements/1.1/"}
    year = package.findtext(".//dc:date", namespaces=dc)[:4]
    isbn = package.findtext(".//dc:identifier", namespaces=dc).removeprefix("urn:isbn:")

home = CitationPage("index.html")
chapter = CitationPage("practice.html")
for page, fragment, entry_type in [
    (home, "", "book"), (home, "introduction", "incollection"),
    (chapter, "", "incollection"), (chapter, "trace-a-delivery", "incollection"),
]:
    assert not fragment or fragment in page.ids, f"Missing heading {fragment}"
    url = page.url + ("#" + fragment if fragment else "")
    entry, = [s for s in page.entries if re.search(r"\burl\s*= \{" + re.escape(url) + r"\}", s)]
    assert entry.startswith("@" + entry_type + "{"), url
    assert re.search(r"\byear\s*= \{" + year + r"\}", entry), url
    assert re.search(r"\bisbn\s*= \{" + isbn + r"\}", entry.replace("-", "")), url
    if fragment == "trace-a-delivery":
        assert "Trace a reported delivery" in entry and "booktitle" in entry, url

print("Book, chapter and section BibTeX match the edition metadata and published links.")
