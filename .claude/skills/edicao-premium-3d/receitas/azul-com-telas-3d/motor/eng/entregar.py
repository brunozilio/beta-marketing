"""Entrega dos shorts editados: copia a última versão (proj/NN_*/NN_*_vK.mp4) para <projeto>/FINAL/<tema>/NN_<Nome>.mp4
(nomes em inglês), confere streams/duração e escreve FINAL/LEIA-ME.md (mesmo formato da POLIDOS).
uso: python entregar.py [NN ...]   (sem números: todos os que já têm versão)"""
import os, re, sys, glob, json, shutil, subprocess
import base as B
from spec import SHORTS, THEMES

FINAL = os.path.join(os.path.dirname(B.POL), "FINAL")

def ultima(n):
    vs = glob.glob(os.path.join(B.pasta(n), f"{n:02d}_*_v*.mp4"))
    return max(vs, key=lambda p: int(re.search(r"_v(\d+)\.mp4$", p).group(1))) if vs else None

def info(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,width,height", "-of", "csv=p=0", p],
                       capture_output=True, text=True).stdout.split()
    return r

def assuntos():
    """assunto de cada short, da tabela da POLIDOS/LEIA-ME.md"""
    out = {}
    p = os.path.join(B.POL, "LEIA-ME.md")
    for ln in open(p, encoding="utf-8").read().splitlines():
        m = re.match(r"\|\s*(\d\d)\s*\|[^|]*\|\s*([^|]+?)\s*\|\s*(EN|ES)\s*\|", ln)
        if m: out[int(m.group(1))] = (m.group(2), m.group(3))
    return out

def entregar(ns):
    feitos = []
    for n in ns:
        src = ultima(n)
        if not src: print(f"#{n:02d} sem versão renderizada"); continue
        s = B.short(n)
        dst = os.path.join(FINAL, THEMES[s["theme"]], f"{n:02d}_{s['name']}.mp4")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        feitos.append((n, dst, os.path.basename(src)))
        print(f"#{n:02d} {os.path.basename(src)} -> {os.path.relpath(dst, FINAL)}  {info(dst)}")
    return feitos

def leiame():
    ass = assuntos()
    cat = os.path.join(os.path.dirname(B.POL), "_EDIT", "audio_lib", "catalog.json")
    trilhas = {s["numero"]: s["escolhida"] for s in json.load(open(cat, encoding="utf-8"))["shorts"]}
    linhas = []
    for s in sorted(SHORTS, key=lambda s: s["n"]):
        n = s["n"]
        p = os.path.join(FINAL, THEMES[s["theme"]], f"{n:02d}_{s['name']}.mp4")
        if not os.path.exists(p): continue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                 capture_output=True, text=True).stdout)
        a, idioma = ass.get(n, ("", ""))
        tri = trilhas.get(f"{n:02d}", {})
        tri = f"{tri.get('titulo', '')} — {tri.get('artista', '')}" if tri else ""
        linhas.append(f"| {n:02d} | `{THEMES[s['theme']]}/{n:02d}_{s['name']}.mp4` | {a} | {idioma} | {int(d // 60)}:{d % 60:05.2f} | {tri} |")
    txt = (f"# {os.path.basename(os.path.dirname(B.POL))} · FINAL\n\n"
           "Os 18 shorts **editados** (9:16, 1080×1920, 23,976 fps, H.264 + AAC 320k, −14 LUFS), separados por assunto como na POLIDOS.\n"
           "Edição: fundo expandido por IA com jogo de câmera, lettering no padrão edit premium (Montserrat + Inter Black; termo-chave "
           "azul-céu, branco onde o azul não lê; B-roll azul), destaque com a câmera indo até metade do rosto, B-roll de stock, "
           "elementos 3D (Blender), trilha cinematográfica e efeitos Epidemic Sound (uma trilha diferente em cada short).\n\n"
           "| # | arquivo | assunto | idioma | duração | trilha (Epidemic Sound) |\n|---|---|---|---|---|---|\n" + "\n".join(linhas) +
           "\n\nOs nomes de arquivo estão em inglês.\n")
    open(os.path.join(FINAL, "LEIA-ME.md"), "w", encoding="utf-8").write(txt)
    print(os.path.join(FINAL, "LEIA-ME.md"))

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or [s["n"] for s in SHORTS]
    entregar(ns)
    leiame()
