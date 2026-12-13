#!/bin/bash
# Fechamento de UM vídeo: trilha alinhada -> envelope -> cues -> mix -> render (motor) -> mux H.264 -> folhas de QA
# uso: bash fazer.sh ID TRILHA SAIDA.mp4        (TRILHA = nome em <MEDIA>/_trilhas/<TRILHA>.wav; env PITCH opcional, MEDIA_ID opcional)
# NUNCA rode dois fazer.sh do MESMO ID ao mesmo tempo (os dois escrevem render3.mov e o arquivo sai corrompido).
set -e
D=$(cd "$(dirname "$0")" && pwd)
python() { command "${PYTHON:-$(command -v python || command -v python3)}" "$@"; }   # PYTHON sobrepõe
eval "$(python "$D/sr.py" sh)"
ID=$1; TR=$2; OUT=$3; M=$SHOWREEL_MEDIA/${MEDIA_ID:-$ID}
mkdir -p "$(dirname "$OUT")" "$M/qa3"
if [ ! -f "$M/audio/trilha_alinhada.wav" ] || [ -n "$REALINHAR" ]; then python "$D/trilha.py" $ID $TR; fi
python "$D/prep.py" $ID x env
cd "$SHOWREEL_HOME/motor"
node run.mjs $ID cues
PITCH="$PITCH" python "$D/mix.py" ${MEDIA_ID:-$ID} cues3.json mix3.wav
node run.mjs $ID video "$M/render3.mov"
# encoder: VideoToolbox no Mac, NVENC com NVIDIA; se falhar, libx264
if [ "$(uname)" = "Darwin" ]; then VENC="-c:v h264_videotoolbox -b:v 40M"
else VENC="-c:v h264_nvenc -preset p7 -tune hq -rc vbr -cq 16 -b:v 0 -maxrate 40M -bufsize 80M"; fi
ffmpeg -v error -y -i "$M/render3.mov" -i "$M/audio/mix3.wav" -map 0:v -map 1:a $VENC \
  -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$OUT" \
  || ffmpeg -v error -y -i "$M/render3.mov" -i "$M/audio/mix3.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$OUT"
ffmpeg -v error -i "$OUT" -f null - && echo "decodifica ok"
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames -show_entries format=duration -of compact "$OUT"
N=$(python -c "import json;print(json.load(open('$SHOWREEL_HOME/projects/$ID/config.json'))['nframes'])")
python "$D/folha_video.py" "$OUT" "$M/qa3/rev" 6 $N 24
echo "FEITO $ID"
