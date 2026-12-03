"""Boot the official 22.04.5 desktop ISO and capture Evince from the QEMU display."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiment"))
from capture import find_page
from measure import measure, normalize, record

ISO_SHA = "bfd1cee02bc4f35db939e69b934ba49a39a378797ce9aee20f6e3e3e728fefbf"
ISO_URL = "https://releases.ubuntu.com/22.04.5/ubuntu-22.04.5-desktop-amd64.iso"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4*1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(path, url, expected):
    if not path.exists():
        partial = path.with_suffix(".part-" + str(os.getpid()))
        try:
            subprocess.run(["curl", "-fL", "--retry", "3", "--connect-timeout", "20", "-o", str(partial), url], check=True)
            if sha(partial) != expected:
                raise RuntimeError("Checksum mismatch: " + url)
            partial.replace(path)
        finally:
            partial.unlink(missing_ok=True)
    elif sha(path) != expected:
        raise ValueError("Unexpected input SHA-256: " + str(path))


def connect(path):
    for _ in range(100):
        s = socket.socket(socket.AF_UNIX)
        try:
            s.connect(str(path))
            return s
        except (FileNotFoundError, ConnectionRefusedError):
            s.close()
            time.sleep(0.15)
    raise RuntimeError("QEMU socket did not open: " + str(path))


class Monitor:
    def __init__(self, path):
        self.sock = connect(path)
        self.sock.settimeout(15)
        self.stream = self.sock.makefile("rwb")
        json.loads(self.stream.readline())
        self.execute("qmp_capabilities")

    def execute(self, name, args=None):
        self.stream.write(json.dumps({"execute": name, "arguments": args or {}}).encode() + b"\n")
        self.stream.flush()
        while True:
            response = json.loads(self.stream.readline())
            if "return" in response:
                return response["return"]
            if "error" in response:
                raise RuntimeError(response["error"])


def serial_setup(s, out, timeout):
    s.settimeout(1)
    buf = b""
    deadline = time.monotonic() + timeout
    sent = False
    probe = 0
    while time.monotonic() < deadline:
        if not sent and time.monotonic() > probe:
            s.sendall(b"\necho PAGE27_UID_$(id -u)\n")
            probe = time.monotonic() + 5
        try:
            chunk = s.recv(65536)
            if not chunk:
                raise RuntimeError("Guest serial port closed")
            buf += chunk
        except socket.timeout:
            continue
        if not sent and re.search(rb"PAGE27_UID_0\r?\n", buf):
            cmd = ("mkdir -p /tmp/page27-seed && mount -t iso9660 -o ro LABEL=PAGE27 /tmp/page27-seed "
                   "&& python3 /tmp/page27-seed/guest.py\n")
            s.sendall(cmd.encode())
            sent = True
        if b"PAGE27_LAUNCHED" in buf:
            meta = re.search(rb"PAGE27_META ([A-Za-z0-9+/=]+)", buf)
            if not meta:
                raise ValueError("Missing guest metadata")
            result = json.loads(base64.b64decode(meta[1]))
            (out / "guest.json").write_text(json.dumps(result, indent=2) + "\n")
            return
        if b"Traceback (most recent call last):" in buf:
            time.sleep(0.5)
            try:
                buf += s.recv(8192)
            except socket.timeout:
                pass
            break
    (out / "serial.txt").write_text(buf.decode(errors="replace")[-30000:])
    raise RuntimeError("Guest setup failed; see serial.txt")


def grab(monitor, work, out):
    ppm = work / "screen.ppm"
    monitor.execute("screendump", {"filename": str(ppm)})
    with Image.open(ppm) as image:
        frame = image.convert("RGB")
    frame.save(out / "open.screen.png")
    return frame


def run(args):
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    args.cache.mkdir(parents=True, exist_ok=True)
    source = args.pdf or args.cache / "source.pdf"
    config = json.loads((ROOT/"experiment/cases.json").read_text())
    fetch(source, config["pdf_url"], config["pdf_sha256"])
    iso = args.cache / "ubuntu-22.04.5-desktop-amd64.iso"
    fetch(iso, ISO_URL, ISO_SHA)
    kvm = os.access("/dev/kvm", os.R_OK | os.W_OK)
    accelerator = "kvm" if kvm else "tcg"
    qversion = subprocess.check_output(["qemu-system-x86_64","--version"], text=True).splitlines()[0]
    (out / "host.json").write_text(json.dumps(dict(iso_sha256=ISO_SHA, iso_url=ISO_URL,
        accelerator=accelerator, qemu=qversion, video="virtio-vga (2D)", memory_mib=4096,
        cpus=2, network="none"), indent=2) + "\n")
    with tempfile.TemporaryDirectory(prefix="evince-vm-") as tmp:
        work = Path(tmp)
        subprocess.run(["xorriso", "-osirrox", "on", "-indev", str(iso),
                        "-extract", "/casper/vmlinuz", str(work/"vmlinuz"),
                        "-extract", "/casper/initrd", str(work/"initrd")], check=True)
        subprocess.run(["xorriso", "-as", "mkisofs", "-quiet", "-R", "-J", "-V", "PAGE27",
                        "-o", str(work/"case.iso"), "-graft-points", "source.pdf="+str(source.resolve()),
                        "guest.py="+str(ROOT/"vm/guest.py")], check=True)
        params = ["qemu-system-x86_64", "-machine", "pc,accel="+accelerator,
                  "-cpu", "host" if kvm else "max", "-smp", "2", "-m", "4096", "-no-reboot",
                  "-nic", "none", "-vga", "none", "-device", "virtio-vga", "-display", "none",
                  "-drive", f"file={iso.resolve()},media=cdrom,readonly=on,index=2",
                  "-drive", f"file={work}/case.iso,media=cdrom,readonly=on,index=3",
                  "-kernel", str(work/"vmlinuz"), "-initrd", str(work/"initrd"),
                  "-append", "boot=casper noprompt noeject fsck.mode=skip systemd.debug_shell=ttyS0 console=tty0",
                  "-serial", f"unix:{work}/serial,server=on,wait=off",
                  "-qmp", f"unix:{work}/qmp,server=on,wait=off"]
        with (out / "qemu.log").open("w") as log:
            qemu = subprocess.Popen(params, stdout=log, stderr=log)
            monitor = None
            try:
                monitor = Monitor(work/"qmp")
                with connect(work/"serial") as serial:
                    serial_setup(serial, out, 360 if kvm else 1000)
                if json.loads((out/"guest.json").read_text())["input_sha256"] != config["pdf_sha256"]:
                    raise ValueError("Guest read different PDF bytes")
                previous = None
                for _ in range(50):
                    frame = grab(monitor, work, out)
                    box = find_page(frame)
                    if box:
                        page = frame.crop(box)
                        result = measure(page)["result"]
                        mark = normalize(page).crop((210,40,785,465)).tobytes()
                        if result != "invalid_frame" and mark == previous:
                            page.save(out/"open.png")
                            record(out/"open.png")
                            print("Evince guest display:", result, flush=True)
                            return
                        previous = mark
                    time.sleep(1)
                raise RuntimeError("No stable, aligned page 27 in the guest display")
            finally:
                if monitor and qemu.poll() is None:
                    try:
                        if not (out/"open.png").is_file():
                            grab(monitor, work, out)
                        monitor.execute("quit")
                    except (OSError, ValueError, RuntimeError):
                        pass
                if qemu.poll() is None:
                    qemu.terminate()
                qemu.wait(timeout=20)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--cache", type=Path, default=Path.home()/".cache/evince-page27-vm")
    parser.add_argument("--out", type=Path, default=Path("results/vm"))
    run(parser.parse_args())
