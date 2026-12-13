"""Base do motor: dados de cada short (vídeo polido, cortes, palavras no tempo do short) e leitor de quadros 4K exato."""
import os, sys, json, subprocess, functools
from fractions import Fraction
import numpy as np

_AQUI = os.path.dirname(os.path.abspath(__file__))
EDIT = os.environ.get("AZUL_EDIT") or os.path.dirname(os.path.dirname(_AQUI))     # <projeto>/_EDIT
POL = os.environ.get("AZUL_POL") or os.path.join(os.path.dirname(EDIT), "POLIDOS")  # <projeto>/POLIDOS
MOTION = os.path.join(EDIT, "motion")
sys.path.insert(0, EDIT); sys.path.insert(0, MOTION)
from spec import SHORTS, THEMES, SETUP, LANG   # noqa: E402
try:                                           # cenários com roupa onde o azul-céu não lê (blusa rosa) -> chave BRANCA
    from spec import CHAVE_BRANCA              # noqa: E402
except ImportError:
    CHAVE_BRANCA = ()

FPS_FR = Fraction(24000, 1001)
FPS = float(FPS_FR)
SW, SH = 2160, 3840          # fonte 9:16 4K
EXP = 840                    # fundo expandido por IA (Muse) em cada lado, px da fonte -> quadro largo SWX x SH
SWX = SW + 2 * EXP
COSTURA = 240                # emenda suave vídeo real -> placa (px da fonte, dentro da borda do vídeo)
OW, OH = 1080, 1920          # saída

@functools.lru_cache(None)
def edl(n):
    return {r["n"]: r for r in json.load(open(os.path.join(EDIT, "edl.json"), encoding="utf-8"))}[n]

def short(n):
    return {s["n"]: s for s in SHORTS}[n]

def video(n):
    s = short(n)
    return os.path.join(POL, THEMES[s["theme"]], f"{n:02d}_{s['name']}.mp4")

def n_quadros(n):
    return edl(n)["frames"]

def cortes(n):
    """instantes dos jump cuts no tempo do short (segundos = quadro/FPS)"""
    acc, out = 0, []
    for iv in edl(n)["intervals"][:-1]:
        acc += iv["f1"] - iv["f0"]; out.append(acc / FPS)
    return out

def cortes_q(n):
    acc, out = 0, []
    for iv in edl(n)["intervals"][:-1]:
        acc += iv["f1"] - iv["f0"]; out.append(acc)
    return out

@functools.lru_cache(None)
def palavras(n):
    """[(texto, t0, t1)] no tempo do short, só as palavras que ficaram (Scribe da fonte remapeado pelo EDL)"""
    r = edl(n)
    d = json.load(open(os.path.join(EDIT, "transcripts", r["clip"] + ".json"), encoding="utf-8"))
    ws = [w for w in d["words"] if w["type"] != "spacing"]
    out, acc = [], 0
    for iv in r["intervals"]:
        a, b = iv["f0"] / FPS, iv["f1"] / FPS
        for k in range(iv["first"], iv["last"] + 1):
            w = ws[k]
            if w["type"] != "word": continue
            t0 = max(w["start"], a) - a + acc / FPS
            t1 = min(w["end"], b) - a + acc / FPS
            out.append((w["text"], round(t0, 3), round(t1, 3)))
        acc += iv["f1"] - iv["f0"]
    return out

def achar(n, frase, depois=0.0):
    """tempo (t0 da 1a palavra, t1 da última) de uma frase no short; compara sem pontuação/caixa"""
    import re
    norm = lambda s: re.sub(r"[^\w'$.%]+", "", s.lower()).strip(".")
    alvo = [norm(x) for x in frase.split()]
    ws = palavras(n)
    for i in range(len(ws)):
        if ws[i][1] < depois - 1e-6: continue
        if all(i + j < len(ws) and norm(ws[i + j][0]) == alvo[j] for j in range(len(alvo))):
            return ws[i][1], ws[i + len(alvo) - 1][2]
    raise KeyError(f"frase não achada em #{n}: {frase!r}")

def ler(n, n0, cnt):
    """quadros n0..n0+cnt-1 do vídeo polido (RGB uint8 SHxSWx3), índice exato"""
    pre = max(0, n0 - 48)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, pre - 0.5) / FPS:.6f}", "-i", video(n), "-copyts",
           "-vf", f"select='gte(n+{pre}\\,{n0})'", "-fps_mode", "passthrough", "-frames:v", str(cnt),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    tam = SW * SH * 3
    for _ in range(cnt):
        b = p.stdout.read(tam)
        if len(b) < tam: break
        yield np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
    p.stdout.close(); p.wait()

def pasta(n):
    d = os.path.join(MOTION, "proj", f"{n:02d}_{short(n)['name']}")
    os.makedirs(d, exist_ok=True)
    return d

_PLACAS = {}

def placa(setup):
    """placa larga (SH x SWX, RGB uint8) do cenário: o fundo estendido pela IA nas laterais (fundo_expandido/)"""
    if setup not in _PLACAS:
        import cv2
        p = os.path.join(MOTION, "fundo_expandido", f"{setup}_placa.png")
        _PLACAS[setup] = cv2.imread(p)[..., ::-1].copy() if os.path.exists(p) else None
    return _PLACAS[setup]

_RAMPA = np.linspace(0, 1, COSTURA, dtype=np.float32)[None, :, None]

def largo(n, f):
    """quadro 4K da fonte -> quadro largo com o vídeo real no centro e o fundo expandido nos lados (costura suave).
    A câmera virtual trabalha neste quadro: espaço para o rosto ir à borda e para o jogo de câmera do edit-falando."""
    pl = placa(SETUP[short(n)["clip"]])
    if pl is None:
        out = np.zeros((SH, SWX, 3), np.uint8); out[:, EXP:EXP + SW] = f
        out[:, :EXP] = f[:, :1]; out[:, EXP + SW:] = f[:, -1:]
        return out
    out = pl.copy()
    out[:, EXP:EXP + SW] = f
    L, R_ = slice(EXP, EXP + COSTURA), slice(EXP + SW - COSTURA, EXP + SW)
    out[:, L] = (f[:, :COSTURA] * _RAMPA + pl[:, L] * (1 - _RAMPA)).astype(np.uint8)
    out[:, R_] = (f[:, SW - COSTURA:] * _RAMPA[:, ::-1] + pl[:, R_] * (1 - _RAMPA[:, ::-1])).astype(np.uint8)
    return out
