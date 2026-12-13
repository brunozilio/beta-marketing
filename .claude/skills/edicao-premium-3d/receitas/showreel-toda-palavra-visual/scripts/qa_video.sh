#!/bin/bash
# QA de um vídeo pronto: técnico (quadros, duração, LUFS/TP) + folha do RECORTE (6 quadros onde a pessoa é recortada)
# + (opcional) ZOOM nos instantes dados — use nos heróis perto do cabelo/rosto, porque a folha 6x2 esconde "coroa" e legenda sobre herói.
# uso: bash qa_video.sh ID SAIDA.mp4 [t1,t2,t3...]      -> imagens em <MEDIA>/<ID>/qa3/ (abra com a ferramenta de leitura de imagem)
D=$(cd "$(dirname "$0")" && pwd); eval "$(python "$D/sr.py" sh)"
ID=$1; F=$2; Z=$3; Q="$SHOWREEL_MEDIA/$ID/qa3"; mkdir -p "$Q"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -show_entries format=duration -of compact "$F"
grep -E "final:|ERRO|rror" "$SHOWREEL_MEDIA/$ID/fazer3.log" 2>/dev/null | grep -v "404" | tail -3
ffmpeg -hide_banner -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +I:|Peak:" | tail -2
TS=$(python -c "
import json,glob
q=set()
for f in glob.glob('$SHOWREEL_MEDIA/$ID/pessoa_quadros*.json'): q|=set(json.load(open(f)))
q=sorted(q); n=6
print(' '.join(f'{q[int(i*(len(q)-1)/(n-1))]/24:.3f}' for i in range(n)) if q else '')
")
folha() {  # folha <nome> <tempos> <largura>
  i=0; L=""; for t in $2; do ffmpeg -v error -y -ss $t -i "$F" -frames:v 1 -vf "crop=1080:1000:0:100,scale=$3:-1" "$Q/_$1_$i.jpg"; L="$L -i $Q/_$1_$i.jpg"; i=$((i+1)); done
  [ $i -gt 1 ] && ffmpeg -v error -y $L -filter_complex hstack=$i "$Q/$1.jpg" && rm -f "$Q"/_$1_*.jpg && echo "folha: $Q/$1.jpg"
}
[ -n "$TS" ] && echo "recorte em: $TS" && folha recorte "$TS" 540
[ -n "$Z" ] && folha zoom "${Z//,/ }" 400
ls "$Q"/rev_*.jpg 2>/dev/null
