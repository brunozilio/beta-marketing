#!/usr/bin/env bash
# render.sh <work_root> <tag> [out.mp4]: renders <work>/<tag>/reel.ecproj with motion (video), then muxes the audio
# (mix.wav if present, else voice.wav) at the reel's level: -14 LUFS, true peak under -1 dBFS. H.264 1080x1920 25 fps.
set -euo pipefail
W="$1"; T="$2"; D="$W/$T"; OUT="${3:-$D/${T}_final.mp4}"
EC="${motion:-motion-cli}"
FF="${FFMPEG:-ffmpeg}"
COMP=$("$EC" info --project "$D/reel.ecproj" | awk '/Composition/ {print $2; exit}')
"$EC" render --project "$D/reel.ecproj" --comp "$COMP" --out "$D/_video.mp4" --format h264 --quality best --audio off
AUD="$D/mix.wav"; [ -f "$AUD" ] || AUD="$D/voice.wav"
# Loudness by measured gain, never dynamic loudnorm (it pumps on cut speech): gain + gentle compressor + limiter, then
# a second measured gain lands it on -14 LUFS with the true peak under -1 dBFS.
lufs() { "$FF" -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | awk '$1=="I:" {v=$2} END {print v}'; }
G1=$(awk -v i="$(lufs "$AUD")" 'BEGIN {printf "%.2f", -14 - i}')
"$FF" -v error -y -i "$AUD" -af "volume=${G1}dB,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1,alimiter=limit=0.84:level=false" -ar 48000 "$D/_aud1.wav"
G2=$(awk -v i="$(lufs "$D/_aud1.wav")" 'BEGIN {printf "%.2f", -14 - i}')
"$FF" -v error -y -i "$D/_aud1.wav" -af "volume=${G2}dB,alimiter=limit=0.84:level=false" -ar 48000 "$D/_aud2.wav"
"$FF" -v error -y -i "$D/_video.mp4" -i "$D/_aud2.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p   -r 25 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
rm -f "$D/_aud1.wav" "$D/_aud2.wav"
echo "render ok -> $OUT"
