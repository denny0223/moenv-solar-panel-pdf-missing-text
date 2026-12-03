#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
series=${1:?Usage: ./run.sh jammy|noble [source.pdf] [output-directory]}
source_pdf=${2:-}
out=${3:-"$root/results/$series"}
mkdir -p "$out"
out=$(cd "$out" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mapfile -t settings < <(python3 - "$root/experiment/cases.json" "$series" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for v in [d["guests"][sys.argv[2]]["container"], d["apt_snapshot"], d["pdf_url"], d["pdf_sha256"]]:
 print(v)
PY
)
base=${settings[0]:?unknown Ubuntu series}
snapshot=${settings[1]}
if [[ -n "$source_pdf" ]]; then
  cp "$source_pdf" "$work/source.pdf"
else
  curl --fail --location --retry 3 --connect-timeout 20 --max-time 150 \
    --output "$work/source.pdf" "${settings[2]}"
fi
printf '%s  %s\n' "${settings[3]}" "$work/source.pdf" | sha256sum --check -
ca=${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}
if [[ ! -r "$ca" ]]; then ca=/etc/ssl/cert.pem; fi
docker build --platform linux/amd64 --secret "id=ca,src=$ca" \
  --build-arg "VIEWER_UID=$(id -u)" --build-arg "BASE=$base" --build-arg "SNAPSHOT=$snapshot" \
  --iidfile "$work/image-id" -f "$root/Dockerfile" "$root"
image=$(cat "$work/image-id")
printf '%s\n' "container=$base" "image=$image" "snapshot=$snapshot" > "$out/container.txt"
# Each run gets a new home directory, an isolated D-Bus session and a virtual X display.
docker run --rm --platform linux/amd64 --network none \
  --user "$(id -u):$(id -g)" -e HOME=/tmp/viewer-home -e XDG_RUNTIME_DIR=/tmp/viewer-runtime \
  -v "$root/experiment:/experiment:ro" -v "$work/source.pdf:/input/source.pdf:ro" \
  -v "$out:/out" "$image" bash /experiment/session.sh
