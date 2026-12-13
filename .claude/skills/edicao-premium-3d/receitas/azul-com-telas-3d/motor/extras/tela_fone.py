"""#16 'change your phone number': mesmo plano com um número de telefone padrão escrito na tela.
Troca de tela no PRÓPRIO clipe (mesmo plano, mesmo movimento):
  - rastreia a tela branca quadro a quadro (componente claro dentro da moldura preta) -> 4 cantos, suavizados no tempo;
  - desenha um discador genérico com o número fictício (555) 123-4567 (DDD 555 não existe = número de ficção)
    sendo digitado no tempo da fala (o último dígito antes de 'number'), a tecla acende a cada toque;
  - aplica MULTIPLICANDO pelo branco original da tela: reflexo, granulação e luz do vídeo continuam; o notch e a
    barrinha de baixo (escuros) ficam fora da máscara e continuam os originais.
Saída:../16_Update_Address_Beneficiaries/PEXELS_6787449_phone-number-screen.mp4 (1440x2560, 30 fps, 4 s)."""
import os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, "..", "16_Update_Address_Beneficiaries", "PEXELS_6787449_phone-blank-screen.mp4")
DST = os.path.join(AQUI, "..", "16_Update_Address_Beneficiaries", "PEXELS_6787449_phone-number-screen.mp4")
W, H, FPS, DUR = 1440, 2560, 30, 4.0
UW, UH = 418, 905                                   # tela no clipe ~417 x 905 px
def _pastas_fontes():
    """ACERVO/fontes (ou acervo/fontes na raiz do projeto, a pasta com .claude), pastas do Mac e por fim a do Windows"""
    import os
    from pathlib import Path
    ps = []
    if os.environ.get("ACERVO"): ps.append(Path(os.environ["ACERVO"]) / "fontes")
    for p in Path(__file__).resolve().parents:
        if (p / ".claude").is_dir(): ps.append(p / "acervo" / "fontes"); break
    ps += [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"),
           Path("/System/Library/Fonts/Supplemental"), Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"]
    return [p for p in ps if p.is_dir()]

# Segoe UI só existe no Windows; fora dele usa a Inter (variável) do acervo no peso equivalente
_SEGOE = {"segoeui.ttf": "Regular", "segoeuib.ttf": "Bold", "seguisb.ttf": "SemiBold", "segoeuil.ttf": "Light"}

def _fonte(nome, px):
    for d in _pastas_fontes():
        if (d / nome).exists(): return ImageFont.truetype(str(d / nome), px)
    if nome in _SEGOE:
        for d in _pastas_fontes():
            if (d / "Inter.ttf").exists():
                f = ImageFont.truetype(str(d / "Inter.ttf"), px); f.set_variation_by_name(_SEGOE[nome]); return f
    if nome == "segmdl2.ttf":                      # ícones Segoe MDL2: sem equivalente livre, o ícone sai sem desenho
        print("AVISO: segmdl2.ttf (Segoe MDL2 Assets) não encontrada; ícones omitidos"); return None
    raise SystemExit(f"Fonte {nome} não encontrada: coloque-a em acervo/fontes ou defina ACERVO")

_cache = {}
def fonte(nome, px):
    if (nome, px) not in _cache: _cache[nome, px] = _fonte(nome, px)
    return _cache[nome, px]

# digitação (tempo do CLIPE; o short usa o clipe de 0,5 a 1,75 s): 'change' 0,55 · 'phone' 1,07 · 'number' 1,33
BASE, DIGITOS = "555123", [("4", 0.62), ("5", 0.82), ("6", 1.02), ("7", 1.22)]
TECLAS = [("1", ""), ("2", "ABC"), ("3", "DEF"), ("4", "GHI"), ("5", "JKL"), ("6", "MNO"),
          ("7", "PQRS"), ("8", "TUV"), ("9", "WXYZ"), ("*", ""), ("0", "+"), ("#", "")]

def formata(d):
    if len(d) <= 3: return d
    if len(d) <= 6: return f"({d[:3]}) {d[3:]}"
    return f"({d[:3]}) {d[3:6]}-{d[6:]}"

def ui(t, S=3):
    """discador no tempo t (s do clipe), desenhado em S x e reduzido para UW x UH; 1 = branco da tela"""
    w, h = UW * S, UH * S
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    tipo = [x for x in DIGITOS if x[1] <= t]
    num = formata(BASE + "".join(x[0] for x in tipo))
    apertada = next((k for k, tp in DIGITOS if 0 <= t - tp < 0.12), None)
    escuro, cinza, tecla, tecla_on = (28, 28, 30), (142, 142, 147), (229, 229, 234), (200, 200, 206)
    # barra de status
    d.text((34 * S, 26 * S), "10:15", font=fonte("seguisb.ttf", 15 * S), fill=escuro, anchor="lm")
    # bateria (contorno + carga + polo), wi-fi (glifo) e sinal (4 barras) desenhados: o glifo de sinal sa\u00EDa torto
    # cabem na 'orelha' \u00E0 direita do notch (x 336-404 da tela)
    bx1, by = 399 * S, 27 * S
    d.rounded_rectangle((bx1 - 18 * S, by - 4.6 * S, bx1, by + 4.6 * S), radius=2.4 * S, outline=escuro, width=int(1.2 * S))
    d.rounded_rectangle((bx1 - 16 * S, by - 2.6 * S, bx1 - 4.5 * S, by + 2.6 * S), radius=1.2 * S, fill=escuro)
    d.rounded_rectangle((bx1 + 1.2 * S, by - 1.9 * S, bx1 + 2.6 * S, by + 1.9 * S), radius=0.7 * S, fill=escuro)
    if fonte("segmdl2.ttf", 1): d.text((bx1 - 21 * S, by + 0.8 * S), "\uE701", font=fonte("segmdl2.ttf", 11 * S), fill=escuro, anchor="rm")
    for j in range(4):
        x0 = (343 + j * 3.9) * S
        d.rounded_rectangle((x0, by + (4.6 - 2.3 * (j + 1)) * S, x0 + 2.6 * S, by + 4.6 * S), radius=0.7 * S, fill=escuro)
    # número + 'Add Number'
    d.text((w / 2, 176 * S), num, font=fonte("segoeui.ttf", 38 * S), fill=escuro, anchor="mm")
    d.text((w / 2, 216 * S), "Add Number", font=fonte("segoeui.ttf", 15 * S), fill=(10, 132, 255), anchor="mm")
    # teclado 3x4
    R = 39 * S
    for i, (dg, letras) in enumerate(TECLAS):
        cx = w / 2 + (i % 3 - 1) * 104 * S
        cy = (322 + (i // 3) * 92) * S
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=tecla_on if dg == apertada else tecla)
        dy = -6 * S if letras else 0
        tam = 34 if dg not in "*#" else 38
        d.text((cx, cy + dy), dg, font=fonte("segoeuil.ttf", tam * S), fill=escuro, anchor="mm")
        if letras:
            d.text((cx, cy + 20 * S), " ".join(letras) if len(letras) < 4 else letras,
                   font=fonte("seguisb.ttf", 9 * S), fill=escuro, anchor="mm")
    # botão de ligar
    cy = 322 * S + 4 * 92 * S + 2 * S
    d.ellipse((w / 2 - R, cy - R, w / 2 + R, cy + R), fill=(52, 199, 89))
    if fonte("segmdl2.ttf", 1): d.text((w / 2, cy), "\uE717", font=fonte("segmdl2.ttf", 30 * S), fill=(255, 255, 255), anchor="mm")
    # apagar (aparece com número)
    if fonte("segmdl2.ttf", 1): d.text((w / 2 + 104 * S, cy), "\uE750", font=fonte("segmdl2.ttf", 24 * S), fill=cinza, anchor="mm")
    arr = np.asarray(im.resize((UW, UH), Image.LANCZOS)).astype(np.float32) / 255
    return arr[..., ::-1].copy()                                                     # BGR

def tela(im):
    """máscara da tela (componente claro que contém o centro) e os 4 cantos TL, TR, BR, BL"""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 40)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    _, lab = cv2.connectedComponents(m)
    comp = (lab == lab[int(0.52 * H), int(0.52 * W)]).astype(np.uint8)
    cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pts = cv2.boxPoints(cv2.minAreaRect(max(cs, key=cv2.contourArea)))
    pts = pts[np.argsort(pts[:, 1])]
    tl, tr = sorted(pts[:2], key=lambda p: p[0]); bl, br = sorted(pts[2:], key=lambda p: p[0])
    return comp, np.array([tl, tr, br, bl], np.float32)

def main():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-t", f"{DUR}", "-i", SRC, "-vf", "scale=in_color_matrix=bt709:out_color_matrix=bt709",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    quadros, mascaras, cantos = [], [], []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        m, c = tela(im)
        quadros.append(im); mascaras.append(m); cantos.append(c)
    cantos = np.array(cantos)
    k = cv2.getGaussianKernel(7, 1.2).ravel()                                      # suaviza os cantos no tempo
    pad = np.pad(cantos, ((3, 3), (0, 0), (0, 0)), mode="edge")
    cantos_s = np.stack([np.tensordot(k, pad[i:i + 7], axes=(0, 0)) for i in range(len(cantos))])
    print("quadros", len(quadros), "| deslocamento máx do suavizado:", float(np.abs(cantos_s - cantos).max()).__round__(2), "px")
    origem = np.array([[0, 0], [UW, 0], [UW, UH], [0, UH]], np.float32)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "12", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-movflags", "+faststart", DST], stdin=subprocess.PIPE)
    for i, (im, m, c) in enumerate(zip(quadros, mascaras, cantos_s)):
        t = i / FPS
        M = cv2.getPerspectiveTransform(origem, np.ascontiguousarray(c, np.float32))
        u = cv2.warpPerspective(ui(t), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(1, 1, 1))
        a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.9)[..., None]
        f = im.astype(np.float32)
        out = f * (1 - a) + (u * f) * a                                            # branco do UI = pixel original
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
        if i in (18, 30, 45):
            cv2.imwrite(os.path.join(AQUI, f"q{i:03d}.png"), np.clip(out, 0, 255).astype(np.uint8))
    enc.stdin.close(); enc.wait()
    print(DST)

if __name__ == "__main__":
    main()
