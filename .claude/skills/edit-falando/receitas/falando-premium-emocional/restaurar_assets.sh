#!/usr/bin/env bash
# Copia de volta para esta skill os arquivos grandes que ficaram no acervo (limite de 40 MB de binários por skill).
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACERVO="${ACERVO_EDITOR:-$HOME/acervo-editor-video}"
ORIGEM="$ACERVO/assets-das-skills/edit-falando"
if [ ! -d "$ORIGEM" ]; then
  echo "Não achei $ORIGEM. Descompacte o 3-acervo do pacote em $ACERVO ou defina ACERVO_EDITOR." >&2
  exit 1
fi
n=0
while IFS= read -r f; do
  if [ ! -e "$AQUI/$f" ]; then
    mkdir -p "$AQUI/$(dirname "$f")"
    cp -p "$ORIGEM/$f" "$AQUI/$f"
    n=$((n + 1))
  fi
done < <(cd "$ORIGEM" && find . -type f | sed 's#^\./##')
echo "Assets de edit-falando: $n arquivos restaurados em $AQUI (os que já existiam ficaram como estavam)"
