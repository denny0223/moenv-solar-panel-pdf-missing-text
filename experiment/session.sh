#!/usr/bin/env bash
set -euo pipefail
umask 022
mkdir -p "$HOME/Documents" "$HOME/Pictures" "$HOME/.config/gtk-3.0" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
export XDG_CONFIG_HOME="$HOME/.config" XDG_CACHE_HOME="$HOME/.cache" GDK_BACKEND=x11
export GTK_USE_PORTAL=0 GSETTINGS_BACKEND=keyfile GDK_SCALE=1 GDK_DPI_SCALE=1
export XDG_SESSION_TYPE=x11 GTK_MODULES=gail:atk-bridge
printf '%s\n' '[Settings]' 'gtk-print-backends=file' > "$XDG_CONFIG_HOME/gtk-3.0/settings.ini"
printf '%s\n' 'XDG_DOCUMENTS_DIR="$HOME/Documents"' 'XDG_PICTURES_DIR="$HOME/Pictures"' > "$XDG_CONFIG_HOME/user-dirs.dirs"
dpkg-query -W -f='${binary:Package}\t${Version}\n' > /out/packages.tsv
cp /etc/os-release /out/os-release.txt
printf '%s\n' "$(uname -srm)" "x11/Xvfb; 1440x900; GTK scale 1; LC_ALL=$LC_ALL" > /out/session.txt
sha256sum /input/source.pdf > /out/input.sha256
pdfinfo -rawdates /input/source.pdf > /out/source-info.txt
pdfinfo -meta /input/source.pdf > /out/source-xmp.xml
pdffonts -f 27 -l 27 /input/source.pdf > /out/pdf-fonts.txt
mutool trace /input/source.pdf 27 > /out/page27.trace.xml
fc-list | sort > /out/fontconfig.txt
export DISPLAY=:93
echo "Starting the virtual X11 display"
Xvfb "$DISPLAY" -screen 0 1440x900x24 -nolisten tcp -ac > /out/xvfb.log 2>&1 &
xpid=$!
trap 'kill "$xpid" 2>/dev/null || true' EXIT
python3 - <<'DISPLAY_CHECK'
import ctypes
import time
x = ctypes.CDLL("libX11.so.6")
x.XOpenDisplay.argtypes = [ctypes.c_char_p]
x.XOpenDisplay.restype = ctypes.c_void_p
for _ in range(80):
    if x.XOpenDisplay(None):
        break
    time.sleep(0.15)
else:
    raise SystemExit("Xvfb did not accept connections")
DISPLAY_CHECK
echo "Starting desktop checks in a new D-Bus session"
timeout --kill-after=6s 360s dbus-run-session -- python3 -u /experiment/desktop.py
