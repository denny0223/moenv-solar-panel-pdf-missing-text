"""Find the slide using its red table outline, then wait for two settled GUI frames."""
import argparse
import json
from pathlib import Path
import subprocess
import time

from PIL import Image
from measure import measure, normalize, record


def find_page(im):
    # Two long horizontal red lines in the PDF frame. The red stamp is much narrower.
    small = im.convert("RGB")
    small.thumbnail((800, 800))
    ratio = im.width / small.width
    pixels = small.load()
    bands = []
    for y in range(small.height):
        xs = []
        for x in range(small.width):
            r, g, b = pixels[x, y]
            if r > 130 and r - max(g, b) > 64:
                xs.append(x)
        if len(xs) < small.width * 0.21:
            continue
        if not bands or y - bands[-1][-1][0] > 3:
            bands.append([])
        bands[-1].append((y, (xs[0] + xs[-1]) / 2, len(xs)))
    if len(bands) != 2:
        return None
    top, bottom = (max(band, key=lambda row: row[2]) for band in bands)
    scale = (bottom[0] - top[0]) * ratio / 383
    cx = (top[1] + bottom[1]) * ratio / 2
    x0 = cx - 461.5 * scale
    y0 = top[0] * ratio - 123 * scale
    box = tuple(round(n) for n in (x0, y0, x0 + 960*scale, y0 + 540*scale))
    if scale < 0.45 or min(box[:2]) < -5 or box[2] > im.width+5 or box[3] > im.height+5:
        return None
    return box


def capture(out, seconds):
    raw = out.with_suffix(".screen.png")
    previous = None
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        subprocess.run(["scrot", "-o", str(raw)], check=True)
        with Image.open(raw) as im:
            box = find_page(im)
            if box:
                page = im.crop(box)
                result = measure(page)
                fingerprint = normalize(page).crop((210, 41, 781, 465)).tobytes()
                if result["result"] != "invalid_frame" and fingerprint == previous:
                    page.save(out)
                    record(out)
                    print(out.name, result["result"], box, flush=True)
                    return
                previous = fingerprint
        time.sleep(0.7)
    out.with_suffix(".json").write_text(json.dumps({"result":"invalid_frame"}) + "\n")
    raise RuntimeError("Page 27 could not be registered and captured twice: " + str(raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seconds", type=int, default=35)
    args = parser.parse_args()
    capture(args.out, args.seconds)
