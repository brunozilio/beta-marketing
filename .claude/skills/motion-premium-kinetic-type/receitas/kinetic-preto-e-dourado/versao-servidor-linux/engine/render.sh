#!/usr/bin/env bash
# Render ONE part: splits the comp into time chunks rendered at the same time, then joins them without re-encoding.
# Measured on a 32-thread, 125 GB server: one motion render already uses ~29 cores at ~0.75 frame/s;
# 2 to 4 renders at once reach ~1.25 frame/s in total, more than 4 adds nothing. Each render takes ~8 GB.
# A machine-wide limit of 4 renders (lock slots in /tmp/motion-slots) holds even if several parts run in parallel,
# so calling this for every part at once is safe. The script itself waits for its chunks: never poll with `pgrep -f`.
# <skill>/engine/render.sh <part_dir> <MAIN_COMP> [fps=30] [chunks=4]
# -> <part_dir>/part.mov (ProRes 422 HQ intermediate, video only)
set -euo pipefail
cd "$1"; COMP=$2; FPS=${3:-30}; CHUNKS=${4:-${RENDER_CHUNKS:-4}}
SLOTS=${RENDER_SLOTS:-4}; SLOTDIR=/tmp/motion-slots; mkdir -p "$SLOTDIR"
ARGS=(--project part.ecproj --comp "$COMP" --format prores --prores hq --fps "$FPS" --quality best --audio off)

DUR=$(motion-cli script --eval "var d='';for(var i=1;i<=app.project.numItems;i++){var it=app.project.item(i);if(it instanceof CompItem&&it.name=='$COMP')d=it.duration;}d" part.ecproj 2>/dev/null | tail -1)
FRAMES=$(python3 -c "print(round(float('$DUR')*$FPS))" 2>/dev/null || echo 0)

# Short parts (under ~2 s) do not pay the ~5 s start of each extra render.
if [ "$FRAMES" -lt $((FPS * 2)) ] || [ "$CHUNKS" -le 1 ]; then CHUNKS=1; fi

slot_run() { # slot_run <log> <cmd...>: waits for one of the machine-wide render slots, then runs the command
  local log=$1; shift
  while :; do
    for ((s = 1; s <= SLOTS; s++)); do
      exec {fd}>"$SLOTDIR/$s.lock"
      if flock -n "$fd"; then "$@" >"$log" 2>&1; local rc=$?; flock -u "$fd"; exec {fd}>&-; return $rc; fi
      exec {fd}>&-
    done
    sleep 2
  done
}

rm -rf chunks; mkdir chunks
if [ "$CHUNKS" -eq 1 ]; then
  slot_run render-chunk.log motion-cli render "${ARGS[@]}" --out part.mov || { cat render-chunk.log; exit 1; }
else
  pids=()
  for ((i = 0; i < CHUNKS; i++)); do
    a=$(( i * FRAMES / CHUNKS )); b=$(( (i + 1) * FRAMES / CHUNKS ))
    s=$(python3 -c "print(f'{$a/$FPS:.6f}')"); e=$(python3 -c "print(f'{$b/$FPS:.6f}')")
    slot_run "chunks/$i.log" motion-cli render "${ARGS[@]}" --start "$s" --end "$e" --out "chunks/$i.mov" &
    pids+=($!)
  done
  fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
  [ "$fail" = 0 ] || { tail -n 5 chunks/*.log; exit 1; }
  for ((i = 0; i < CHUNKS; i++)); do echo "file '$PWD/chunks/$i.mov'"; done > chunks/list.txt
  ffmpeg -v error -y -f concat -safe 0 -i chunks/list.txt -c copy part.mov
fi

GOT=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 part.mov)
echo "frames: $GOT of $FRAMES (chunks: $CHUNKS)"
if [ "$FRAMES" -gt 0 ] && [ "$GOT" != "$FRAMES" ]; then
  echo "frame count differs: rendering again in one piece" >&2
  slot_run render-chunk.log motion-cli render "${ARGS[@]}" --out part.mov
fi
rm -rf chunks
ffprobe -v error -show_entries stream=width,height,r_frame_rate -show_entries format=duration part.mov
