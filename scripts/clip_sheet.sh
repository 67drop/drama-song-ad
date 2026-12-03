#!/bin/bash
# Contact sheet of a clip for review: the first second at 6 fps (catches a storyboard grid at the start),
# then one frame per second, each frame stamped with its time.
# usage: clip_sheet.sh <clip.mp4> <out.jpg>
set -e
F="$1"; OUT="$2"; T="$(mktemp -d)"
ffmpeg -nostdin -loglevel error -y -t 1 -i "$F" -vf "fps=6,scale=200:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=6x1" -frames:v 1 "$T/a.jpg"
ffmpeg -nostdin -loglevel error -y -ss 1 -i "$F" -vf "fps=1,scale=200:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=8x2" -frames:v 1 "$T/b.jpg"
ffmpeg -nostdin -loglevel error -y -i "$T/a.jpg" -i "$T/b.jpg" -filter_complex "[0:v]pad=1600:ih:0:0:white[a];[a][1:v]vstack" "$OUT"
rm -rf "$T"; echo "$OUT"
