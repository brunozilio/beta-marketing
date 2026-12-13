"""Cria a pasta de um projeto de cortes de live e copia o motor.
Uso: python novo_projeto.py "PASTA_DO_PROJETO" [live.mp4 | URL do YouTube]
Estrutura: src/live.mp4 · plano_cortes.py (a preencher) · ed/ (motor: engine.js, index.html, render.mjs, build/mix/remap,
fontes, sfx, assets de exemplo, playwright) · cortes/ · entrega/ · sheets/ · qa/ · wave/
"""
import os, shutil, subprocess, sys

SK = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]; fonte = sys.argv[2] if len(sys.argv) > 2 else None
for d in ("src", "cortes", "entrega", "sheets", "qa", "wave", "ed/music", "ed/out", "ed/cap"):
    os.makedirs(os.path.join(P, d), exist_ok=True)
shutil.copytree(os.path.join(SK, "ed"), os.path.join(P, "ed"), dirs_exist_ok=True)
# engine.js vem em duas partes (engine.parte-1.js + engine.parte-2.js): monta o arquivo inteiro na pasta do projeto
_partes = [os.path.join(SK, "ed", f"engine.parte-{i}.js") for i in (1, 2)]
if all(os.path.isfile(x) for x in _partes):
    with open(os.path.join(P, "ed", "engine.js"), "w", encoding="utf-8") as _fp:
        _fp.write("\n".join(open(x, encoding="utf-8").read() for x in _partes))
for _falta in ("index.html", "fonts"):
    if not os.path.exists(os.path.join(P, "ed", _falta)):
        print(f"AVISO: falta ed/{_falta} no motor (nao esta nesta copia da skill). Coloque em {os.path.join(SK, 'ed', _falta)} "
              "antes do passo do motor (build/render); o corte e as bases funcionam sem ele.")
_exemplo = os.path.join(os.path.dirname(SK), "exemplo", "plano_cortes.py")
if not os.path.exists(os.path.join(P, "plano_cortes.py")) and not os.path.isfile(_exemplo):
    sys.exit(f"ERRO: falta o modelo {_exemplo} (nao esta nesta copia da skill). Coloque o plano_cortes.py de exemplo nessa pasta "
             "ou escreva plano_cortes.py direto na pasta do projeto e rode de novo.")
if not os.path.exists(os.path.join(P, "plano_cortes.py")):
    shutil.copy(os.path.join(os.path.dirname(SK), "exemplo", "plano_cortes.py"), os.path.join(P, "plano_cortes.py"))
live = os.path.join(P, "src", "live.mp4")
if fonte and not os.path.exists(live):
    if fonte.startswith("http"):
        subprocess.run(["yt-dlp", "--no-warnings", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4", "-o", live, fonte], check=True)
    else:
        shutil.copy(fonte, live)
nm = os.path.join(P, "ed", "node_modules", "playwright")
if not os.path.isdir(nm):
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not npm:
        sys.exit("ERRO: npm nao encontrado no PATH. Instale o Node.js (Mac: brew install node) e rode de novo.")
    subprocess.run([npm, "i", "--no-audit", "--no-fund", "playwright@1.63.0"], cwd=os.path.join(P, "ed"), check=True, shell=os.name == "nt")
if os.path.exists(live):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-show_entries",
                        "format=duration", "-of", "default=nw=1", live], capture_output=True, text=True).stdout
    print(r)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "60", "-i", live, "-frames:v", "1", os.path.join(P, "sheets", "quadro_60s.jpg")])
print("projeto pronto:", P)
