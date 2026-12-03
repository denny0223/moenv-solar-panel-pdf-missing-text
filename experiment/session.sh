#!/usr/bin/env bash
set -euo pipefail
umask 022
mkdir -p "$HOME/Documents" "$HOME/.config/gtk-3.0" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
export XDG_CONFIG_HOME="$HOME/.config" XDG_CACHE_HOME="$HOME/.cache" GDK_BACKEND=x11
export GTK_USE_PORTAL=0 GSETTINGS_BACKEND=keyfile GDK_SCALE=1 GDK_DPI_SCALE=1
export XDG_SESSION_TYPE=x11 GTK_MODULES=gail:atk-bridge
printf '%s\n' '[Settings]' 'gtk-print-backends=file' > "$XDG_CONFIG_HOME/gtk-3.0/settings.ini"
dpkg-query -W -f='${binary:Package}\t${Version}\n' > /out/packages.tsv
cp /etc/os-release /out/os-release.txt
printf '%s\n' "$(uname -srm)" "x11/Xvfb; 1440x900; GTK scale 1; LC_ALL=$LC_ALL" > /out/session.txt
sha256sum /input/source.pdf > /out/input.sha256
pdffonts -f 27 -l 27 /input/source.pdf > /out/pdf-fonts.txt
fc-list | sort > /out/fontconfig.txt
exec xvfb-run -a -s '-screen 0 1440x900x24 -nolisten tcp' \
  dbus-run-session -- python3 /experiment/desktop.py
