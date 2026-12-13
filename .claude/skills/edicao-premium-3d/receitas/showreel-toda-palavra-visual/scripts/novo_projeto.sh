#!/bin/bash
# Novo projeto a partir de um vídeo JÁ POLIDO (cortado, com cor e voz prontas), vertical 1080x1920 24p.
# uso: bash novo_projeto.sh ID VIDEO.mp4 [modelo]     modelo = C017A (padrão) | C005 | C007A | C001
# Faz: quadros, áudio, palavras (Scribe + alinhamento forçado), cortes, rosto, cabelo (recorte rápido de referência), envelope, config;
# copia as utilidades do modelo (lib3.js etc.) para projects/ID. O scenes.js você escreve (copie a estrutura do modelo).
set -e
D=$(cd "$(dirname "$0")" && pwd); eval "$(python "$D/sr.py" sh)"
ID=$1; V=$2; MOD=${3:-C017A}
python "$D/prep.py" $ID "$V" quadros,audio,palavras,cortes,rosto,roto,matte,cabelo,env,config
P="$SHOWREEL_HOME/projects/$ID"; mkdir -p "$P"
for f in lib3.js corpo_base.js c17lib.js; do [ -f "$SHOWREEL_HOME/projetos_exemplo/$MOD/$f" ] && [ ! -f "$P/$f" ] && cp "$SHOWREEL_HOME/projetos_exemplo/$MOD/$f" "$P/"; done
echo "ok: $P  (palavras em $SHOWREEL_MEDIA/$ID/audio/palavras.txt)"
