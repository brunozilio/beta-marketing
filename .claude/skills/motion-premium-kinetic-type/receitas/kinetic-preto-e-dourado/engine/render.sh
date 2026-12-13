#!/usr/bin/env bash
# Render ONE part (never several in parallel: box has ~15 GB RAM).  Long (>~3 min of render) -> run in background (nohup ... > render.log 2>&1 &)
# <skill>/engine/render.sh <part_dir> <MAIN_COMP> [fps=30]
# -> <part_dir>/part.mov (ProRes 422 HQ intermediate, video only)
set -e
cd "$1"; COMP=$2; FPS=${3:-30}
motion-cli render --project part.ecproj --comp "$COMP" --out part.mov --format prores --prores hq --fps "$FPS" --quality best --audio off
ffprobe -v error -show_entries stream=width,height,r_frame_rate -show_entries format=duration part.mov
