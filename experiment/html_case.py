"""Inspect both files produced by Poppler's ordinary complex-layout HTML export."""
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unicodedata

from measure import record


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.in_paragraph = False
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append(dict(attrs)["src"])
        if tag == "p":
            self.in_paragraph = True

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_paragraph = False

    def handle_data(self, data):
        if self.in_paragraph:
            self.text.append(data)


def export_html(source, out):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        subprocess.run(["pdftohtml", "-c", "-f", "27", "-l", "27", str(source),
                        str(path/"slide.html")], check=True, timeout=40)
        html = path / "slide-27.html"
        page = Page()
        page.feed(html.read_text())
        if page.images != ["slide027.png"]:
            raise ValueError("Unexpected HTML image sources: " + str(page.images))
        for file in [html, path/page.images[0]]:
            shutil.copyfile(file, out/file.name)
    text = "".join(unicodedata.normalize("NFKC", "".join(page.text)).split())
    terms = ["浸泡情境下模擬溶出結果", "單位:mg/L", "浸泡試劑水(pH6-7)", "浸泡TCLP萃取液(pH2.88,酸性)"]
    present = {term: term in text for term in terms}
    background = record(out / "slide027.png")
    (out / "html-text.json").write_text(json.dumps({"html":html.name, "img":page.images[0],
        "positioned_text":page.text, "contains":present}, ensure_ascii=False, indent=2) + "\n")
    if not all(present.values()):
        raise RuntimeError("HTML text differs from the source; review the exported HTML")
    print("HTML background:", background["result"], "and all four HTML text regions exist", flush=True)
