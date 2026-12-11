#!/usr/bin/env bash
# Cheap review renders: Kokoro voice, 854x480, 15 fps, into ../build/proxy (two at a time).
# Usage: ./render_proxy.sh chNN_file.py ...
set -u
cd "$(dirname "$0")"
mkdir -p ../build/proxy
export SS_VOICE=${SS_VOICE:-kokoro}
# Without access to the GPU (/dev/dri, groups render+video), ManimGX silently falls back to
# CPU rendering (lavapipe), which is ~60x slower.
if [ ! -r /dev/dri/renderD128 ]; then
  echo "warning: no GPU access (/dev/dri/renderD128): rendering on the CPU will be very slow." >&2
  echo "         log in again after 'usermod -aG render,video', or run via: sg render -c '$0 $*'" >&2
fi
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c '
  f={}; n=${f:2:2}
  cls=$(grep -o "^class Ch[0-9A-Za-z]*" "$f" | head -1 | cut -d" " -f2)
  ../.venv/bin/manimgx render "$f" "$cls" -r 854x480 --fps 15 -o ../build/proxy/ch$n.mp4 > ../build/proxy/ch$n.log 2>&1
  echo "done ch$n (exit $?)"
'
