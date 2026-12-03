#!/bin/bash
# Make a 720p copy small enough to send in chat (default 25 MB), two-pass.
# usage: preview.sh <master.mp4> <out.mp4> [target_MB=25]
set -e
IN="$1"; OUT="$2"; MB="${3:-25}"; T="$(mktemp -d)"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
v=$(python3 -c "print(max(300, int($MB*8000/$d) - 128))")
ffmpeg -nostdin -v error -y -i "$IN" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v ${v}k -pass 1 -passlogfile "$T/p" -an -f null -
ffmpeg -nostdin -v error -y -i "$IN" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v ${v}k -pass 2 -passlogfile "$T/p" -c:a aac -b:a 128k -movflags +faststart "$OUT"
rm -rf "$T"; ls -la "$OUT"
