# syntax=docker/dockerfile:1
ARG BASE
FROM ${BASE}
ARG SNAPSHOT
ENV DEBIAN_FRONTEND=noninteractive
RUN --mount=type=secret,id=ca,required=true,mode=0444 \
    set -eu; . /etc/os-release; \
    rm -f /etc/apt/sources.list.d/ubuntu.sources; \
    for pocket in "$VERSION_CODENAME" "$VERSION_CODENAME-updates" "$VERSION_CODENAME-security"; do \
      echo "deb https://snapshot.ubuntu.com/ubuntu/${SNAPSHOT}/ $pocket main universe"; \
    done > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::https::CaInfo "/run/secrets/ca";' 'Acquire::Check-Valid-Until "false";' 'Acquire::Retries "3";' > /etc/apt/apt.conf.d/90-repro; \
    apt-get update; \
    apt-get install -y --no-install-recommends evince poppler-utils mupdf-tools \
      xvfb xauth openbox wmctrl xdotool scrot dbus-x11 at-spi2-core libatk-adaptor \
      python3 python3-pil python3-gi python3-pyatspi gir1.2-gtk-3.0 \
      dconf-gsettings-backend libglib2.0-bin fontconfig fonts-noto-cjk; \
    rm /etc/apt/apt.conf.d/90-repro; rm -rf /var/lib/apt/lists/*
ARG VIEWER_UID=1000
RUN getent passwd "$VIEWER_UID" >/dev/null || useradd --no-create-home --uid "$VIEWER_UID" viewer
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 GDK_BACKEND=x11
