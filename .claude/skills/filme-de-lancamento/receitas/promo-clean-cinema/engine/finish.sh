#!/usr/bin/env bash
# filme-de-lancamento: loudnorm em 2 passagens (−14 LUFS / −1 dBTP) + mux do master e da versão web.
# Uso (na pasta do projeto):  finish.sh NOME [WEB_KBPS=7000]
#   entrada: render/video_full.mp4 + render/mix_pre.wav   saída: NOME.mp4 (master) e NOME_web.mp4
# O master fica grande (~20 Mb/s) por causa do grão; a versão web (7 Mb/s em 1:1, use 9000 em 9:16) é a de postar.
set -euo pipefail
NAME=${1:?nome}; WEB=${2:-7000}
cd render
J=$(ffmpeg -hide_banner -nostats -i mix_pre.wav -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null - 2>&1 \
  | python3 -c "import sys,json;t=sys.stdin.read();d=json.loads(t[t.rindex('{'):]);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i mix_pre.wav -af "loudnorm=I=-14:TP=-1.0:LRA=11:$J:linear=true,aresample=48000" -c:a pcm_s24le mix_final.wav
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 video_full.mp4)
ffmpeg -v error -y -i video_full.mp4 -i mix_final.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -profile:v high \
  -pix_fmt yuv420p -r "$FPS" -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "../$NAME.mp4"
ffmpeg -v error -y -i "../$NAME.mp4" -c:v libx264 -preset slow -b:v ${WEB}k -maxrate $((WEB*14/10))k -bufsize $((WEB*2))k \
  -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "../${NAME}_web.mp4"
cd ..
for f in "$NAME.mp4" "${NAME}_web.mp4"; do
  echo "== $f"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of compact "$f"
  ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tr -s ' '
done
