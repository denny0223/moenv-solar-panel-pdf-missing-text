#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
series=${1:?Usage: ./run.sh jammy|noble [source.pdf] [output-directory]}
source_pdf=${2:-}
out=${3:-"$root/results/$series"}
mkdir -p "$out"
out=$(cd "$out" && pwd)
stage=$(mktemp -d "$out/run.XXXXXXXX")
work=$(mktemp -d)
cid=
cleanup() {
  if [[ -n "$cid" ]]; then docker rm -f "$cid" >/dev/null 2>&1 || true; fi
  rm -rf "$work"
}
trap cleanup EXIT
# A new results directory for every attempt also preserves failed and concurrent runs.
python3 - "$stage" "$out" <<'PY'
import os, sys
from pathlib import Path
stage, out = map(Path, sys.argv[1:])
link = out / (".latest-" + stage.name)
link.symlink_to(stage.name)
os.replace(link, out / "latest")
PY
mapfile -t lock < <(python3 - "$root/experiment/cases.json" "$series" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
profile=d["guests"][sys.argv[2]]
for v in [d["pdf_url"], d["pdf_sha256"], profile["container"], d["release_url"], profile["archive_sha256"], profile["image_id"]]:
 print(v)
PY
)
input_url=${lock[0]:?unknown profile or missing lock}
input_sha=${lock[1]}
archive_url="${lock[3]}/$series.tar.gz"
image=${lock[5]}
printf '%s\n' "base=${lock[2]}" "archive=$archive_url" "archive_sha256=${lock[4]}" "image=$image" > "$stage/container.txt"
if [[ -n "$source_pdf" ]]; then
  cp "$source_pdf" "$work/source.pdf"
else
  curl -fL --retry 3 --connect-timeout 20 --max-time 160 -o "$work/source.pdf" "$input_url"
fi
chmod 644 "$work/source.pdf"
printf '%s  %s\n' "$input_sha" "$work/source.pdf" | sha256sum --check -
if ! docker image inspect "$image" >/dev/null 2>&1; then
  curl -fL --retry 3 --connect-timeout 20 -o "$work/image.tar.gz" "$archive_url"
  printf '%s  %s\n' "${lock[4]}" "$work/image.tar.gz" | sha256sum --check -
  docker load -i "$work/image.tar.gz"
fi
docker image inspect "$image" --format '{{.Id}}' | grep -Fqx "$image"
cid=$(docker create --init --tmpfs /tmp/.X11-unix:rw,mode=1777 --platform linux/amd64 --network none --user 1000 \
  -e HOME=/tmp/viewer-home -e XDG_RUNTIME_DIR=/tmp/viewer-runtime \
  -v "$root/experiment:/experiment:ro" -v "$work/source.pdf:/input/source.pdf:ro" \
  "$image" bash /experiment/session.sh)
docker start -a "$cid" 2>&1 | tee "$stage/run.log" || true
docker cp "$cid:/out/." "$stage/"
exit "$(docker inspect --format '{{.State.ExitCode}}' "$cid")"
