"""Find the slide using its red table outline, then wait for two settled GUI frames."""
import argparse
import json
from pathlib import Path
import subprocess
import time

from PIL import Image, ImageChops
from measure import measure, normalize, record


def find_page(im):
    # The PDF path's centreline is x=206..717, y=123.780..506.457 points.
    # Use the middle of each stroke, preserving subpixel positions from the actual display.
    r, g, b = im.convert("RGB").split()
    mask = ImageChops.subtract(r, ImageChops.lighter(g, b)).point(lambda v: 255 if v > 80 else 0)
    data = mask.tobytes()
    mark = bytes([255])
    bands = []
    for y in range(im.height):
        start = y * im.width
        end = start + im.width
        n = data.count(mark, start, end)
        if n < im.width * 0.21:
            continue
        if not bands or y - bands[-1][-1][0] > 3:
            bands.append([])
        left = data.find(mark, start, end) - start
        right = data.rfind(mark, start, end) - start
        bands[-1].append((y, (left + right + 1) / 2, n))
    if len(bands) != 2:
        return None
    def centre(band):
        weight = sum(n for y, x, n in band)
        return (sum((y+0.5)*n for y,x,n in band) / weight,
                sum(x*n for y,x,n in band) / weight)
    top, bottom = (centre(band) for band in bands)
    scale = (bottom[0] - top[0]) / (506.457-123.780)
    cx = (top[1] + bottom[1]) / 2
    x0 = cx - 461.5 * scale
    y0 = top[0] - 123.780 * scale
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
