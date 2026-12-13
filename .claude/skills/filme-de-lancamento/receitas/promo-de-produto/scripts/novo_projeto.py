#!/usr/bin/env python
"""Cria a pasta de um filme novo a partir do modelo aprovado.

Uso: python novo_projeto.py <pasta do filme>
Depois: cd <pasta do filme> && npm i playwright && npx playwright install chromium-headless-shell
       node filme/run.mjs stills 1.0,5.0 qa/stills 6
"""
import shutil
import sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent

def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    alvo = Path(sys.argv[1]).resolve()
    if (alvo / "filme" / "cenas.js").exists():
        sys.exit(f"Já existe um filme em {alvo}. Escolha outra pasta para não sobrescrever o storyboard.")
    for p in ("assets/final", "assets/gif/q", "assets/markup", "assets/marca", "assets/svg", "audio/trilha", "captura/ui", "qa/stills", "render", "testes"):
        (alvo / p).mkdir(parents=True, exist_ok=True)
    shutil.copytree(SK / "motor", alvo / "filme", dirs_exist_ok=True)
    shutil.copytree(SK / "audio" / "sfx", alvo / "audio" / "sfx", dirs_exist_ok=True)
    shutil.copy(SK / "audio" / "mix.py", alvo / "audio" / "mix.py")
    for s in ("marcacao.mjs", "capturar_ui.mjs", "svg2png.mjs"):
        shutil.copy(SK / "scripts" / s, alvo / "testes" / s)
    shutil.copy(SK / "references" / "qa.md", alvo / "qa" / "QA.md")
    print(f"Pronto: {alvo}")
    print("Teste do motor, ainda com placas provisórias:")
    print(f'  cd "{alvo}" && npm i playwright && npx playwright install chromium-headless-shell')
    print("  node filme/run.mjs stills 1.0,14.6,30.3,44.5 qa/stills 6")

if __name__ == "__main__":
    main()
