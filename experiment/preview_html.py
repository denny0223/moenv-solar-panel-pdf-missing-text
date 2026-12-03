"""Capture the complete, local Poppler HTML page using the host Chromium browser."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image
from capture import find_page
from measure import normalize


def main(out):
    chrome = next((shutil.which(name) for name in ("google-chrome", "chromium", "chromium-browser")
                   if shutil.which(name)), None)
    if not chrome:
        raise SystemExit("Rendering the HTML preview requires Chrome or Chromium")
    out = out.resolve()
    html = out / "slide-27.html"
    raw = out / "html.screen.png"
    if not html.is_file() or not (out/"slide027.png").is_file():
        raise ValueError("Missing Poppler HTML or its background image")
    with tempfile.TemporaryDirectory() as temp:
        options = ["--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                   "--disable-background-networking", "--disable-sync", "--hide-scrollbars",
                   "--force-device-scale-factor=1", "--window-size=1520,940", "--virtual-time-budget=1500",
                   "--user-data-dir="+temp, "--screenshot="+str(raw)]
        subprocess.run([chrome, *options, html.as_uri()], check=True, timeout=55)
    with Image.open(raw) as im:
        box = find_page(im)
        if not box:
            raise RuntimeError("Could not locate the table in Chromium's HTML screenshot")
        page = normalize(im.crop(box))
        page.crop((201,36,779,201)).save(out/"html.crop.png")
    (out/"browser.txt").write_text(subprocess.check_output([chrome, "--version"], text=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
