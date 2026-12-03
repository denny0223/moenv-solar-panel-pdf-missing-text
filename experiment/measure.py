"""Compare a full 16:9 page capture with calibrated marks on the official PDF."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SIZE = (960, 540)
RESAMPLE = getattr(Image, "Resampling", Image)
# PDF points, origin at top left. Stay clear of the cell edges and background numeral.
TARGETS = {
    "title": (234, 41, 725, 97),
    "water": (285, 130, 435, 155),
    "acid": (540, 129, 670, 171),
    "unit": (681, 96, 776, 116),
}
CONTROLS = {
    "months": (215, 177, 705, 199),
    "body": (210, 202, 687, 451),
    "right_header": (738, 128, 950, 172),
    "stamp": (695, 310, 779, 462),
}
REGIONS = {**TARGETS, **CONTROLS}


def signature(im, name):
    crop = im.crop(REGIONS[name])
    if name == "stamp":
        mask = Image.new("L", crop.size)
        mask.putdata([255 if r > 130 and r > g * 1.45 and r > b * 1.35 else 0
                      for r, g, b in crop.getdata()])
    else:
        mask = crop.convert("L").point(lambda p: 255 if p < 160 else 0)
    ink = mask.histogram()[255] / (mask.width * mask.height)
    shape = list(mask.resize((12, 6), RESAMPLE.BOX).getdata())
    return {"ink": ink, "shape": shape}


def normalize(image):
    return image.convert("RGB").resize(SIZE, RESAMPLE.LANCZOS)


def cosine(a, b):
    norm = math.sqrt(sum(x*x for x in a) * sum(y*y for y in b))
    return sum(x*y for x, y in zip(a, b)) / norm if norm else 0


def measure(image):
    reference = json.loads((HERE / "reference.json").read_text())
    im = normalize(image)
    regions = {}
    for name in REGIONS:
        observed = signature(im, name)
        baseline = reference[name]
        ratio = observed["ink"] / baseline["ink"]
        similarity = cosine(observed["shape"], baseline["shape"])
        if ratio < 0.055:
            state = "absent"
        elif 0.36 <= ratio <= 2.0 and similarity >= 0.82:
            state = "present"
        else:
            state = "uncertain"
        regions[name] = {"state": state, "ink_ratio": round(ratio, 3),
                         "shape_cosine": round(similarity, 3)}
    controls_ok = all(regions[name]["state"] == "present" for name in CONTROLS)
    states = {regions[name]["state"] for name in TARGETS}
    if abs(image.width / image.height - 16/9) > 0.01 or not controls_ok:
        result = "invalid_frame"
    elif states == {"absent"}:
        result = "candidate"
    elif states == {"present"}:
        result = "visible"
    else:
        result = "partial"
    return {"result": result, "size": list(image.size), "regions": regions,
            "footer_rgb": list(im.getpixel((480, 530)))}


def record(path):
    with Image.open(path) as im:
        result = measure(im)
        if result["result"] != "invalid_frame":
            normalize(im).crop((201, 36, 779, 201)).save(path.with_suffix(".crop.png"))
    path.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path)
    args = parser.parse_args()
    print(json.dumps(record(args.png)))
