ARG BASE
FROM ${BASE}
ENV DEBIAN_FRONTEND=noninteractive
RUN set -eu; \
    apt-get -o APT::Update::Error-Mode=any -o Acquire::Retries=3 update; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends evince poppler-utils mupdf-tools \
      xvfb xauth openbox wmctrl xdotool scrot dbus-x11 at-spi2-core libatk-adaptor \
      python3 python3-pil python3-gi python3-pyatspi gir1.2-gtk-3.0 \
      dconf-gsettings-backend libglib2.0-bin fontconfig fonts-noto-cjk; \
    rm -rf /var/lib/apt/lists/*; \
    getent passwd 1000 >/dev/null || useradd --no-create-home --uid 1000 viewer
RUN install -d -m 0755 -o 1000 /out
USER 1000
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 GDK_BACKEND=x11
