"""Exercise the real GTK application and preserve independent renders of its outputs."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk
from PIL import Image, ImageChops, ImageDraw, ImageStat

from capture import capture, find_page
from html_case import export_html
from measure import TARGETS, measure, normalize, record

OUT = Path("/out")
SOURCE = Path("/input/source.pdf")
HOME = Path.home()
RUN = Path(tempfile.mkdtemp(prefix="page27-"))
COPY = RUN / "saved-copy.pdf"
LOG = (OUT / "viewer.log").open("w")
status = {}


def command(args, **kw):
    return subprocess.run(args, check=True, timeout=90, **kw)


def wait_for(check, what, seconds=25):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        result = check()
        if result:
            return result
        time.sleep(0.3)
    raise RuntimeError("Timed out: " + what)


def windows():
    return subprocess.check_output(["wmctrl", "-lx"], text=True).splitlines()


def window(pattern, exclude=()):
    for line in windows():
        if re.search(pattern, line, re.I) and line.split()[0] not in exclude:
            return line.split()[0]
    return None


def activate(wid):
    command(["xdotool", "windowactivate", "--sync", str(int(wid, 16))])


def key(name):
    command(["xdotool", "key", "--clearmodifiers", name])


def opened(path, page):
    already = [line.split()[0] for line in windows()]
    subprocess.Popen(["evince", "--page-index", str(page), str(path)], stdout=LOG, stderr=LOG)
    wid = wait_for(lambda: window(r"\bevince\.evince\b", already), "document window")
    command(["wmctrl", "-ir", wid, "-b", "add,maximized_vert,maximized_horz"])
    activate(wid)
    command(["xdotool", "mousemove", "1", "1"])
    return wid


def valid_pdf(path):
    if not path.is_file() or path.stat().st_size < 300:
        return False
    return subprocess.run(["pdfinfo", str(path)], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode == 0


def fill_path(path):
    key("ctrl+l")
    time.sleep(0.25)
    key("ctrl+a")
    command(["xdotool", "type", "--clearmodifiers", str(path)])
    key("Return")


def save_table_image(wid):
    activate(wid)
    with Image.open(OUT / "open.screen.png") as screen:
        box = find_page(screen)
    if not box:
        raise RuntimeError("The displayed table could not be located")
    x0, y0, x1, y1 = box
    command(["xdotool", "mousemove", str(round(x0 + (x1-x0)*0.32)),
             str(round(y0 + (y1-y0)*0.54)), "click", "3"])
    time.sleep(0.35)
    command(["scrot","-o",str(OUT / "table-menu.screen.png")])
    import pyatspi
    def choose_menu_item():
        def match(obj):
            return (obj.getRole() == pyatspi.ROLE_MENU_ITEM and
                    (obj.name or "").replace("_","").startswith("Save Image As"))
        for app in pyatspi.Registry.getDesktop(0):
            if app and (app.name or "").lower() == "evince":
                item = pyatspi.findDescendant(app, match)
                if item and item.queryAction().doAction(0):
                    return True
        return False
    try:
        wait_for(choose_menu_item, "Save Image As menu item", 4)
    except Exception:
        # From the menu end: Open Containing Folder, Copy Image, Save Image As.
        key("End")
        key("Up")
        key("Up")
        key("Return")
    dialog = wait_for(lambda: window(r"Save Image"), "Save Image dialog", 8)
    activate(dialog)
    # GTK's Save Image dialog opens the Pictures folder, or the user's home.
    # Give its Name entry a basename, then physically press the displayed Save button.
    filename = "page27-embedded-table.png"
    geometry = subprocess.check_output(
        ["xdotool", "getwindowgeometry", "--shell", str(int(dialog, 16))], text=True)
    dim = dict(line.split("=", 1) for line in geometry.splitlines() if "=" in line)
    width, height = int(dim["WIDTH"]), int(dim["HEIGHT"])
    def click(x, y):
        command(["xdotool", "mousemove", "--window", str(int(dialog, 16)),
                 str(x), str(y), "click", "1"])
    click(width // 2, 29)
    key("ctrl+a")
    command(["xdotool", "type", "--clearmodifiers", filename])
    time.sleep(0.5)
    command(["scrot", "-o", str(OUT / "image-dialog.screen.png")])
    def saved_image():
        for folder in (HOME, RUN):
            for path in folder.rglob(filename):
                if path.is_file() and path.stat().st_size > 0:
                    return path
        return None
    for _ in range(3):
        click(width - 47, height - 19)
        try:
            destination = wait_for(saved_image, "image written in the user's folder", 3)
            break
        except RuntimeError:
            # Some GTK file choosers first accept a filename completion.
            if window(r"Save Image$"):
                key("Return")
    else:
        print("Image export files:", [str(path) for base in (HOME, RUN)
              for path in base.rglob("*.png")], flush=True)
        raise RuntimeError("The Save Image chooser did not write the requested PNG")
    with Image.open(destination) as saved:
        pixels = saved.convert("RGB")
    command(["pdfimages", "-f", "27", "-l", "27", "-png", str(SOURCE), str(RUN/"embedded")])
    differences = []
    for candidate in RUN.glob("embedded-*.png"):
        with Image.open(candidate) as embedded:
            if embedded.size == pixels.size:
                difference = ImageChops.difference(embedded.convert("RGB"), pixels)
                differences.append(sum(ImageStat.Stat(difference).mean) / 3)
    pixels.save(OUT / "table-image.png")
    pixels.crop((0,0,pixels.width,min(pixels.height,130))).save(OUT / "table-image.crop.png")
    mae = min(differences) if differences else None
    result = {"size":list(pixels.size), "matches_embedded_pixels":mae == 0,
              "mean_absolute_rgb_difference":mae}
    (OUT / "table-image.json").write_text(json.dumps(result, indent=2)+"\n")


def save_copy(wid):
    activate(wid)
    key("ctrl+s")
    dialog = wait_for(lambda: window(r"Save (As|a Copy)"), "Save As dialog")
    activate(dialog)
    fill_path(COPY)
    wait_for(lambda: valid_pdf(COPY), "saved PDF")
    return COPY


def print_settings():
    # Match the source aspect so that GTK's printing margins can be registered.
    settings = Gtk.PrintSettings.new()
    settings.set_printer("Print to File")
    settings.set("output-file-format", "pdf")
    settings.set("output-dir", (HOME / "Documents").as_uri())
    settings.set("output-uri", (HOME / "Documents" / "printed.pdf").as_uri())
    settings.set("print-pages", "ranges")
    settings.set("page-ranges", "26")
    setup = Gtk.PageSetup.new()
    paper = Gtk.PaperSize.new_custom("slide", "Slide", 960, 540, Gtk.Unit.POINTS)
    setup.set_paper_size(paper)
    kf = GLib.KeyFile.new()
    settings.to_key_file(kf, "Print Settings")
    setup.to_key_file(kf, "Page Setup")
    config = HOME / ".config" / "evince"
    config.mkdir(parents=True, exist_ok=True)
    (config / "print-settings").write_text(kf.to_data()[0])


def click_print():
    import pyatspi
    desktop = pyatspi.Registry.getDesktop(0)
    for app in desktop:
        if not app or app.name.lower() != "evince":
            continue
        for top in app:
            if not top or top.name != "Print":
                continue
            def button(obj):
                return (obj.getRole() == pyatspi.ROLE_PUSH_BUTTON and
                        obj.name == "Print" and
                        obj.getState().contains(pyatspi.STATE_SENSITIVE))
            widget = pyatspi.findDescendant(top, button)
            if widget and widget.queryAction().doAction(0):
                return True
    return False


def print_file(wid):
    activate(wid)
    key("ctrl+p")
    dialog = wait_for(lambda: window(r"\bPrint$"), "GTK Print dialog")
    activate(dialog)
    command(["scrot", "-o", str(OUT / "print-dialog.screen.png")])
    try:
        wait_for(click_print, "accessible Print button", seconds=8)
    except RuntimeError:
        key("alt+p")
    def output():
        return next((p for p in HOME.rglob("*.pdf") if valid_pdf(p)), None)
    path = wait_for(output, "GTK print-to-file output", seconds=65)
    info = subprocess.check_output(["pdfinfo", str(path)], text=True)
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M)[1])
    if pages not in (1, 33):
        raise ValueError(f"Unexpected print page count {pages}")
    (OUT / "printed-pdfinfo.txt").write_text(info)
    if pages == 1:
        shutil.copyfile(path, OUT / "printed-page27.pdf")
    return path, (1 if pages == 1 else 27)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def independent(source, page, name, tool="mupdf"):
    target = OUT / (name + ".png")
    if tool == "mupdf":
        command(["mutool", "draw", "-q", "-r", "110", "-o", str(target), str(source), str(page)])
    else:
        command(["pdftocairo", "-png", "-singlefile", "-r", "110", "-f", str(page), "-l",
                 str(page), str(source), str(target.with_suffix(""))])
    with Image.open(target) as im:
        box = find_page(im)
        # Printed paper can have margins. Preserve the unregistered render too.
        if name.startswith("print") and box:
            full = target.with_suffix(".paper.png")
            im.save(full)
            page_image = im.crop(box)
        else:
            page_image = im.copy()
    page_image.save(target)
    return record(target)


def calibrate():
    with Image.open(OUT / "original-mupdf.png") as src:
        normal = normalize(src)
    absent = normal.copy()
    pen = ImageDraw.Draw(absent)
    for box in TARGETS.values():
        pen.rectangle(box, fill="white")
    partial = normal.copy()
    ImageDraw.Draw(partial).rectangle(TARGETS["water"], fill="white")
    probes = {"visible": normal, "candidate": absent, "partial": partial,
              "invalid_frame": Image.new("RGB", normal.size, "white")}
    observed = {key: measure(im)["result"] for key, im in probes.items()}
    (OUT / "calibration.json").write_text(json.dumps(observed, indent=2) + "\n")
    if any(expected != got for expected, got in observed.items()):
        raise RuntimeError(f"Detector calibration failed: {observed}")


def attempt(name, fn):
    print("Checking", name, flush=True)
    try:
        result = fn()
        status[name] = "ok"
        return result
    except Exception as exc:
        status[name] = str(exc)
        traceback.print_exc()
        print(windows(), flush=True)
        subprocess.run(["scrot", "-o", str(OUT / (name + ".error.screen.png"))])
        return None


def image_result(name):
    capture(OUT / (name + ".png"), 30)


def main():
    wm = subprocess.Popen(["openbox"], stdout=LOG, stderr=LOG)
    try:
        wait_for(lambda: subprocess.run(["wmctrl", "-m"], capture_output=True).returncode == 0,
                 "window manager")
        for key_name, value in {"sizing-mode":"fit-page", "show-sidebar":"false",
                                "continuous":"false"}.items():
            command(["gsettings", "set", "org.gnome.Evince.Default", key_name, value])
        print_settings()
        attempt("original-mupdf", lambda: independent(SOURCE, 27, "original-mupdf"))
        attempt("original-cairo", lambda: independent(SOURCE, 27, "original-cairo", "cairo"))
        attempt("calibration", calibrate)
        attempt("html-background", lambda: export_html(SOURCE, OUT))
        original = opened(SOURCE, 27)
        attempt("open", lambda: image_result("open"))
        saved = attempt("save-dialog", lambda: save_copy(original))
        key("Escape")
        printed = attempt("print-dialog", lambda: print_file(original))
        key("Escape")
        attempt("table-image", lambda: save_table_image(original))
        key("Escape")
        hashes = {"input": digest(SOURCE)}
        if saved:
            hashes["copy"] = digest(saved)
            attempt("copy-mupdf", lambda: independent(saved, 27, "copy-mupdf"))
            def view_copy():
                opened(saved, 27)
                image_result("copy")
            attempt("copy", view_copy)
        if printed:
            printed_pdf, page = printed
            hashes["print"] = digest(printed_pdf)
            attempt("print-mupdf", lambda: independent(printed_pdf, page, "print-mupdf"))
            def view_print():
                opened(printed_pdf, page)
                image_result("print")
            attempt("print", view_print)
        (OUT / "hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    finally:
        (OUT / "operations.json").write_text(json.dumps(status, indent=2) + "\n")
        wm.terminate()
    if not status or any(v != "ok" for v in status.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
