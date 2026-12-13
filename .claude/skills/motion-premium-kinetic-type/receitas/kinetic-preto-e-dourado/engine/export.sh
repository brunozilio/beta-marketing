#!/usr/bin/env bash
# Final export ('s spec): concat parts + mixed audio -> 30 fps HEVC hvc1 yuv420p crf18, AAC, faststart.
# <skill>/engine/export.sh <out.mp4> <audio.wav|none> part1.mov [part2.mov ...]
# Video length = sum of parts = ends on the last spoken line (no freeze); audio is cut with -shortest (music cuts, no fade-out tail).
set -e
OUT=$1; AUD=$2; shift 2
L=$(mktemp --suffix=.txt); for p in "$@"; do P=$(readlink -f "$p"); command -v cygpath >/dev/null && P=$(cygpath -m "$P"); echo "file '$P'" >> "$L"; done
if [ "$AUD" = none ]; then
  ffmpeg -y -v error -f concat -safe 0 -i "$L" -r 30 -c:v libx265 -crf 18 -preset medium -tag:v hvc1 -pix_fmt yuv420p -an -movflags +faststart "$OUT"
else
  ffmpeg -y -v error -f concat -safe 0 -i "$L" -i "$AUD" -map 0:v -map 1:a -r 30 -c:v libx265 -crf 18 -preset medium -tag:v hvc1 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
fi
ffprobe -v error -show_entries stream=codec_name,codec_tag_string,r_frame_rate,pix_fmt -show_entries format=duration "$OUT"
