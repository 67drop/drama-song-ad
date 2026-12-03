#!/bin/bash
# Check a sung take: separate the vocal with demucs, then run check_take.py on the vocal stem.
# usage: check_vocal.sh <take.mp3> <lyrics-sung.txt> <out.json> [model=medium] [language=ja]
# Needs: pip install demucs faster-whisper pykakasi (CPU torch is enough, about 1 minute per 2-minute take).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
TAKE="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
LYR="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
OUT="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
WORK="$(mktemp -d)"
name="$(basename "$TAKE")"; name="${name%.*}"
(cd "$WORK" && python3 -m demucs -n htdemucs --two-stems vocals -o "$WORK/stems" "$TAKE" >/dev/null 2>&1)
(cd "$WORK" && python3 -I "$HERE/check_take.py" "$WORK/stems/htdemucs/$name/vocals.wav" "$LYR" "$OUT" "${4:-medium}" "${5:-ja}" 2>&1 | grep -v -i warn)
echo "vocal stem kept at $WORK/stems/htdemucs/$name/vocals.wav"
