#!/usr/bin/env bash
# Render chapters at 1080p30 into ../build/final (two at a time).
# Usage: ./render_all.sh [chapter-file ...]   (default: all chNN_*.py except ch09, dropped in round 10)
set -u
cd "$(dirname "$0")"
files=("$@")
[ ${#files[@]} -eq 0 ] && files=($(ls ch*_*.py | grep -v "^ch09_"))  # ch09 dropped (round 10)
printf '%s\n' "${files[@]}" | xargs -P 2 -I{} bash -c '
  f={}; n=${f:2:2}
  cls=$(grep -o "^class Ch[0-9A-Za-z]*" "$f" | head -1 | cut -d" " -f2)
  ../.venv/bin/manimgx render "$f" "$cls" -r 1920x1080 --fps 30 -o ../build/final/ch$n.mp4 > ../build/final/ch$n.log 2>&1
  echo "done ch$n: $(tail -1 ../build/final/ch$n.mp4 2>/dev/null | head -c0; grep -m1 "^ch" ../build/final/ch$n.log)"
'
