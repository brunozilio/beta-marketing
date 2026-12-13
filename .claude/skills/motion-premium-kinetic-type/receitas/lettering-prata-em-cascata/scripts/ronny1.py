"""Ronny1 - edicao vertical no estilo CAU: lettering prata/vermelho em cascata, zooms com easy ease,
motion de icones com fundo desfocado, trilha com ducking, SFX de teclado, stems e saidas em alpha.

Uso:  python motion-premium-kinetic-type.py <comando> <config.py> [args]
  faces    CFG               detecta o rosto (ancora dos zooms)          -> _work/faces.json
  check    CFG               mostra a caixa de cada bloco e avisa se sai da zona segura do Instagram
  preview  CFG t1,t2,...     renderiza quadros soltos e monta _work/preview.jpg
  audio    CFG               stems + mix (precisa do keys.json, gerado sozinho)
  render   CFG               video completo + LETTERINGS_ALPHA.mov + MOTION_ICONES_ALPHA.mov + mux com o mix
  range    CFG a b           so um trecho (a..b s) ja com audio -> TRECHO_<a>s.mp4
  motion-black CFG a b       so os icones em fundo preto (com os SFX do motion)
  all      CFG               audio -> render -> versao dos letterings em fundo preto
  drop     MUSICA.wav        lista os tempos onde o grave entra (pra alinhar o drop num corte)
"""
import json, math, os, random, re, subprocess, sys, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from motion import Motions

W, H = 1080, 1920
FONTS = os.path.join(SKILL, "assets", "fonts") + "/"
def fonte(nome):
    return FONTS + nome   # sem a Helvetica Neue em assets/fonts, main() para antes com aviso (precisa)

def precisa(*padroes):
    """Para cedo, com aviso claro, se faltar ativo da receita (assets/ não vem com a skill)."""
    falta = [p for p in padroes if not glob.glob(p)]
    if falta:
        sys.exit("Faltam ativos da receita lettering-prata-em-cascata:\n  " + "\n  ".join(falta)
                 + "\nColoque-os em " + os.path.join(SKILL, "assets") + " (fonts/HelveticaNeue-*.otf, models/yunet.onnx, sfx/).")
SR = 48000
# zona segura Instagram Reels (1080x1920)
SAFE_TOP, SAFE_BOTTOM, SAFE_RIGHT_X, SAFE_RIGHT_Y0 = 245, 1495, 950, 1000
TOP, MID, LOW = 0.205, 0.47, 0.725

# ---------------------------------------------------------------- config
def load_cfg(path):
    ns = dict(TOP=TOP, MID=MID, LOW=LOW)
    exec(open(path, encoding="utf8").read(), ns)
    c = {k: v for k, v in ns.items() if k.isupper()}
    c.setdefault("START", 0.0)
    c.setdefault("NAME", "EDIT")
    c.setdefault("CAM", []); c.setdefault("BROLL", []); c.setdefault("MOTIONS", []); c.setdefault("BLOCKS", [])
    c.setdefault("KEYS_DB", -15.0)
    c["OUTDIR"] = c.get("OUTDIR") or os.path.join(os.path.dirname(os.path.abspath(path)))
    c["WORK"] = os.path.join(c["OUTDIR"], "_work")
    os.makedirs(c["WORK"], exist_ok=True)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=r_frame_rate:format=duration", "-of", "json", c["SRC"]],
                                   capture_output=True, text=True).stdout)
    n, d = pr["streams"][0]["r_frame_rate"].split("/")
    c["FPS"] = c.get("FPS") or round(float(n) / float(d), 3)
    end = c.get("END") or float(pr["format"]["duration"])
    c["NFR"] = int(math.floor((end - c["START"]) * c["FPS"] + 1e-6))
    c["DUR"] = c["NFR"] / c["FPS"]
    return c

def decoder(c, ss=0.0):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    return subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", str(c["START"] + ss), "-i", c["SRC"], "-t", str(c["DUR"] - ss),
                             "-vf", vf, "-r", str(c["FPS"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)

# ---------------------------------------------------------------- easing
def bez(p1x, p1y, p2x, p2y):
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(40):
            t = (lo + hi) / 2
            bx = 3*(1-t)**2*t*p1x + 3*(1-t)*t**2*p2x + t**3
            lo, hi = (t, hi) if bx < x else (lo, t)
        t = (lo + hi) / 2
        return 3*(1-t)**2*t*p1y + 3*(1-t)*t**2*p2y + t**3
    return f
EASY = bez(0.70, 0.0, 0.30, 1.0)      # AE easy ease ~70%
OUTQ = bez(0.15, 0.85, 0.30, 1.0)
INQ = bez(0.55, 0.0, 0.85, 0.35)

# ---------------------------------------------------------------- rosto
def cmd_faces(c):
    precisa(os.path.join(SKILL, "assets/models/yunet.onnx"))
    det = cv2.FaceDetectorYN.create(os.path.join(SKILL, "assets/models/yunet.onnx"), "", (540, 960), 0.6)
    dec = decoder(c)
    res, i = [], 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if i % 3 == 0:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            _, faces = det.detect(cv2.resize(fr, (540, 960)))
            t = i / c["FPS"]
            if faces is not None and len(faces):
                f = max(faces, key=lambda r: r[2] * r[3])
                x, y, w, h = [float(v) * 2 for v in f[:4]]
                res.append({"t": t, "cx": (x + w / 2) / W, "cy": (y + h / 2) / H, "h": h / H})
            else:
                res.append({"t": t, "cx": None})
        i += 1
    json.dump(res, open(os.path.join(c["WORK"], "faces.json"), "w"))
    ok = [r for r in res if r["cx"] is not None]
    print(f"faces: {len(ok)}/{len(res)} amostras com rosto; cy medio {np.mean([r['cy'] for r in ok]):.3f}, altura media {np.mean([r['h'] for r in ok]):.3f}")

class Camera:
    def __init__(self, c, motions):
        self.c, self.m = c, motions
        fp = os.path.join(c["WORK"], "faces.json")
        if not os.path.exists(fp): cmd_faces(c)
        f = [r for r in json.load(open(fp)) if r["cx"] is not None]
        self.ft = np.array([r["t"] for r in f]) if f else np.array([0.0])
        def sm(a, k=9):
            return np.convolve(np.pad(a, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
        self.fx = sm(np.array([r["cx"] for r in f])) if f else np.array([0.5])
        self.fy = sm(np.array([r["cy"] for r in f])) if f else np.array([0.5])

    def zoom(self, t):
        z = 1.0
        for (t0, d, a, b) in self.c["CAM"]:
            if t >= t0: z = b if t >= t0 + d else a + (b - a) * EASY((t - t0) / d)
        return z

    def anchor(self, t):
        if any(a <= t < b for a, b in self.c["BROLL"]): return 0.5, 0.45
        i = int(min(max(np.searchsorted(self.ft, t), 0), len(self.ft) - 1))
        return float(self.fx[i]), float(self.fy[i]) - 0.04

    def apply(self, fr, t):
        z = self.zoom(t)
        ax, ay = self.anchor(t)
        px, py = ax * W, ay * H
        shx, shy = self.m.shake(t)
        if shx or shy: z = max(z, 1.04)
        tx, ty = px - z * px, py - z * py
        tx = min(0, max(W - z * W, tx + shx)); ty = min(0, max(H - z * H, ty + shy))
        if abs(z - 1) < 1e-4: return fr
        M = np.float32([[z, 0, tx], [0, z, ty]])
        return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def bg_blur(fr, b):
    if b <= 0.001: return fr
    sm = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(0.3, 26 * b / 4))
    bl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC)
    k = min(1.0, b * 1.6)
    out = cv2.addWeighted(fr, 1 - k, bl, k, 0) if k < 1 else bl
    return cv2.convertScaleAbs(out, alpha=1 - 0.20 * b)

# ---------------------------------------------------------------- lettering
F = {
    "small": (fonte("HelveticaNeue-Medium.otf"), 70),
    "smallbi": (fonte("HelveticaNeue-BoldItalic.otf"), 70),
    "big": (fonte("HelveticaNeue-Heavy.otf"), 230),
    "bigi": (fonte("HelveticaNeue-HeavyItalic.otf"), 230),
}
GRAD = {
    "white": [(1.00, (255, 255, 255))],
    "silver": [(0.0, (255, 255, 255)), (0.45, (236, 236, 236)), (1.0, (138, 138, 140))],
    "red": [(0.0, (255, 78, 78)), (0.5, (232, 24, 36)), (1.0, (150, 0, 14))],
}

def grad_col(stops, v):
    if len(stops) == 1: return stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            k = (v - a) / (b - a) if b > a else 0
            return tuple(ca[i] + (cb[i] - ca[i]) * k for i in range(3))
    return stops[-1][1]

class Glyph: pass

def make_line(text, style, color, size_override=None, maxw=0.88 * W):
    path, size = F[style]
    if size_override: size = size_override
    big = style.startswith("big")
    track = -0.035 if big else -0.01
    while True:
        font = ImageFont.truetype(path, size)
        widths = [font.getlength(ch) for ch in text]
        if sum(widths) + track * size * (len(text) - 1) <= maxw or size < 40: break
        size = int(size * 0.95)
    asc, desc = font.getmetrics()
    cap = font.getbbox("H")
    cap_top, cap_bot = cap[1], cap[3]
    pad = int(size * 0.75)
    glyphs, x = [], 0.0
    stops = GRAD[color]
    for ch, w in zip(text, widths):
        if ch != " ":
            gw, gh = int(w + 2 * pad + size * 0.3), asc + desc + 2 * pad
            m = Image.new("L", (gw, gh), 0)
            ImageDraw.Draw(m).text((pad, pad), ch, font=font, fill=255)
            mask = np.asarray(m).astype(np.float32) / 255
            ys = (np.arange(gh) - pad - cap_top) / max(1, (cap_bot - cap_top))
            col = np.array([grad_col(stops, min(1, max(0, v))) for v in ys], np.float32)
            rgb = np.repeat(col[:, None, :], gw, axis=1)
            sh = cv2.GaussianBlur(mask, (0, 0), size * (0.05 if big else 0.06))
            sh = np.roll(sh, int(size * (0.035 if big else 0.04)), axis=0) * (0.70 if big else 0.85)
            halo = cv2.GaussianBlur(mask, (0, 0), size * (0.22 if big else 0.28)) * (0.45 if big else 0.80)
            sh = 1 - (1 - np.clip(sh, 0, 1)) * (1 - np.clip(halo, 0, 1))
            g = Glyph()
            g.rgbp, g.a = rgb * mask[..., None], mask + sh * (1 - mask)
            g.x, g.w, g.h = x - pad, gw, gh
            g.cx = x + w / 2
            g.base = pad + cap_bot
            glyphs.append(g)
        x += w + track * size
    return dict(glyphs=glyphs, width=x - track * size, size=size, cap_top=cap_top, cap_bot=cap_bot, big=big)

def build_block(blk):
    """blk = dict(y=TOP|MID|LOW|fracao, end=t_saida, lines=[(estilo, cor, [(palavra, t), ...]), ...],
                  opcionais: dx (fracao), size={estilo: px})"""
    lines = []
    low = blk["y"] > 0.6
    for (style, color, words) in blk["lines"]:
        text = " ".join(w for w, _ in words)
        maxw = blk.get("maxw", 0.74 if low else (0.80 if blk["y"] > 0.4 else 0.86)) * W
        L = make_line(text, style, color, blk.get("size", {}).get(style), maxw=maxw)
        times = [t - 0.06 + k * 0.032 for w, t in words for k, ch in enumerate(w) if ch != " "]
        for g, t in zip(L["glyphs"], times): g.t0 = t
        L["words"] = words
        lines.append(L)
    heights = [L["cap_bot"] - L["cap_top"] for L in lines]
    gaps = [max(a["size"], b["size"]) * 0.20 for a, b in zip(lines, lines[1:])]
    total = sum(heights) + sum(gaps)
    top = blk["y"] * H - total / 2
    top = min(max(top, SAFE_TOP), SAFE_BOTTOM - total)
    y = top
    for i, L in enumerate(lines):
        L["ox"] = (W - L["width"]) / 2 + blk.get("dx", -0.04 if low else 0) * W
        L["oy"] = y - L["cap_top"]
        y += heights[i] + (gaps[i] if i < len(gaps) else 0)
    blk["_lines"] = lines
    return blk

def blit(dst, g, cx, base_y, scale, alpha, blur, dstA=None):
    rgbp, a = g.rgbp, g.a
    if abs(scale - 1) > 1e-3:
        nw, nh = max(1, int(g.w * scale)), max(1, int(g.h * scale))
        rgbp = cv2.resize(rgbp, (nw, nh), interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_LINEAR)
    if blur > 0.4:
        rgbp = cv2.GaussianBlur(rgbp, (0, 0), blur); a = cv2.GaussianBlur(a, (0, 0), blur)
    h, w = a.shape
    x0 = int(round(cx - (g.cx - g.x) * scale)); y0 = int(round(base_y - g.base * scale))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if x1c <= x0c or y1c <= y0c: return
    sa = a[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)] * alpha
    sc = rgbp[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)] * alpha
    reg = dst[y0c:y1c, x0c:x1c]; reg *= (1 - sa[..., None]); reg += sc
    if dstA is not None:
        ra = dstA[y0c:y1c, x0c:x1c]; ra *= (1 - sa); ra += sa

ENTER, EXIT = 0.30, 0.24

def draw_blocks(dst, t, blocks, dstA=None):
    for blk in blocks:
        start = min(g.t0 for L in blk["_lines"] for g in L["glyphs"])
        if t < start - 0.01 or t > blk["end"] + EXIT: continue
        ex = INQ((t - blk["end"]) / EXIT) if t > blk["end"] else 0.0
        for L in blk["_lines"]:
            size, base_y = L["size"], L["oy"] + L["cap_bot"]
            for g in L["glyphs"]:
                if t < g.t0: continue
                k = (t - g.t0) / ENTER
                p = OUTQ(min(1, k))
                alpha = min(1, k / 0.5)
                scale = 1.55 - 0.55 * p
                dy, dx, blur = (1 - p) * size * 0.30, (1 - p) * size * 0.12, (1 - p) * size * 0.085
                if ex > 0:
                    blur += ex * size * 0.16; alpha *= (1 - ex); scale *= 1 + 0.06 * ex
                if alpha > 0.003:
                    blit(dst, g, L["ox"] + g.cx + dx, base_y + dy, scale, alpha, blur, dstA)

def key_events(blocks, seed=7):
    rnd = random.Random(seed)
    ev = []
    for b in blocks:
        for L in b["_lines"]:
            for w, t in L["words"]:
                for k in range(min(len(w), 4 if L["big"] else 2)):
                    ev.append((t - 0.06 + k * 0.055 + rnd.uniform(-0.008, 0.008), 1.0 if L["big"] else 0.75))
    return sorted(ev)

def blocks_of(c):
    import copy
    return [build_block(b) for b in copy.deepcopy(c["BLOCKS"])]

def write_events(c, blocks, motions):
    json.dump({"keys": key_events(blocks), "motion": motions.sfx_events()}, open(os.path.join(c["WORK"], "events.json"), "w"))

# ---------------------------------------------------------------- check
def cmd_check(c):
    bad = 0
    for b in blocks_of(c):
        L = b["_lines"]
        top = min(l["oy"] + l["cap_top"] for l in L); bot = max(l["oy"] + l["cap_bot"] for l in L)
        x0 = min(l["ox"] for l in L); x1 = max(l["ox"] + l["width"] for l in L)
        flag = ("TOPO! " if top < SAFE_TOP - 15 else "") + ("BASE! " if bot > SAFE_BOTTOM + 15 else "") + \
               ("BOTOES! " if (x1 > SAFE_RIGHT_X and bot > SAFE_RIGHT_Y0 + 40) else "")
        bad += bool(flag)
        txt = " / ".join(" ".join(w for w, _ in l["words"]) for l in L)
        t0 = min(t for l in L for _, t in l["words"])
        print(f"{t0:6.2f}-{b['end']:6.2f}s  y {int(top):4d}-{int(bot):4d}  x {int(x0):4d}-{int(x1):4d}  {flag:8s} {txt}")
    print("OK: todos os blocos na zona segura" if not bad else f"{bad} bloco(s) fora da zona segura")

# ---------------------------------------------------------------- render
def straight_rgba(C, A):
    a = np.clip(A, 0, 1)
    rgb = np.where(a[..., None] > 1e-4, C / np.maximum(a[..., None], 1e-4), 0)
    return np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)

def enc_h264(c, path, pix="bgr24"):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}", "-r", str(c["FPS"]),
                             "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", path], stdin=subprocess.PIPE)

def enc_png_mov(c, path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(c["FPS"]),
                             "-i", "-", "-c:v", "png", "-pred", "mixed", "-pix_fmt", "rgba", path], stdin=subprocess.PIPE)

def render(c, frames=None, video_out=None, alpha=False, preview_dir=None):
    motions = Motions(c["MOTIONS"])
    blocks = blocks_of(c)
    write_events(c, blocks, motions)
    cam = Camera(c, motions)
    frames = list(range(c["NFR"])) if frames is None else sorted(frames)
    want, first, last = set(frames), frames[0], frames[-1]
    dec = decoder(c, ss=first / c["FPS"])
    enc = enc_h264(c, video_out) if video_out else None
    alpha_dir = os.path.join(c["OUTDIR"], "ALPHA")
    if alpha:
        os.makedirs(alpha_dir, exist_ok=True)
        encL = enc_png_mov(c, os.path.join(alpha_dir, "LETTERINGS_ALPHA.mov"))
        encM = enc_png_mov(c, os.path.join(alpha_dir, "MOTION_ICONES_ALPHA.mov")) if c["MOTIONS"] else None
    shots = []
    for i in range(first, last + 1):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if i not in want: continue
        t = i / c["FPS"]
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        fr = bg_blur(cam.apply(fr, t), motions.bg_amount(t))
        ff = fr[..., ::-1].astype(np.float32)
        mC = np.zeros((H, W, 3), np.float32); mA = np.zeros((H, W), np.float32)
        motions.draw(mC, mA, t)
        tC = np.zeros((H, W, 3), np.float32); tA = np.zeros((H, W), np.float32)
        draw_blocks(tC, t, blocks, tA)
        ff = ff * (1 - np.clip(mA, 0, 1)[..., None]) + mC
        ff = ff * (1 - np.clip(tA, 0, 1)[..., None]) + tC
        o = np.clip(ff, 0, 255).astype(np.uint8)[..., ::-1]
        if preview_dir:
            p = os.path.join(preview_dir, "f_%07.3f.jpg" % t)
            cv2.imwrite(p, o, [cv2.IMWRITE_JPEG_QUALITY, 88]); shots.append(p)
        if enc: enc.stdin.write(o.tobytes())
        if alpha:
            encL.stdin.write(straight_rgba(tC, tA).tobytes())
            if encM: encM.stdin.write(straight_rgba(mC, mA).tobytes())
        if enc and (i - first) % 96 == 0: print(f"quadro {i}/{last}", flush=True)
    dec.stdout.close(); dec.terminate()
    for e in [enc] + ([encL, encM] if alpha else []):
        if e: e.stdin.close(); e.wait()
    return shots

def cmd_preview(c, times):
    d = os.path.join(c["WORK"], "preview"); os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, "f_*.jpg")): os.remove(f)
    shots = render(c, frames=[int(round(float(x) * c["FPS"])) for x in times.split(",")], preview_dir=d)
    ims = [cv2.resize(cv2.imread(p), (300, 533)) for p in shots]
    for p, im in zip(shots, ims):
        cv2.putText(im, os.path.basename(p)[2:-4] + "s", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cols = min(6, len(ims))
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    sheet = np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])
    out = os.path.join(c["WORK"], "preview.jpg"); cv2.imwrite(out, sheet)
    print(out)

def mux(c, video, out, ss=None, dur=None):
    mix = os.path.join(c["OUTDIR"], "STEMS", "00_MIX_COMPLETO.wav")
    a = ["-ss", str(ss), "-t", str(dur)] if ss is not None else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video] + a + ["-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", out], check=True)

def cmd_render(c):
    tmp = os.path.join(c["WORK"], "_video_noaudio.mp4")
    render(c, video_out=tmp, alpha=True)
    if not os.path.exists(os.path.join(c["OUTDIR"], "STEMS", "00_MIX_COMPLETO.wav")): cmd_audio(c)
    out = os.path.join(c["OUTDIR"], f"{c['NAME']}.mp4")
    mux(c, tmp, out); os.remove(tmp)
    print(out)

def cmd_range(c, a, b):
    a, b = float(a), float(b)
    fa, fb = int(round(a * c["FPS"])), int(round(b * c["FPS"]))
    tmp = os.path.join(c["WORK"], "_trecho_noaudio.mp4")
    render(c, frames=list(range(fa, fb)), video_out=tmp)
    if not os.path.exists(os.path.join(c["OUTDIR"], "STEMS", "00_MIX_COMPLETO.wav")): cmd_audio(c)
    out = os.path.join(c["OUTDIR"], f"TRECHO_{a:g}s-{b:g}s.mp4")
    mux(c, tmp, out, ss=fa / c["FPS"], dur=(fb - fa) / c["FPS"]); os.remove(tmp)
    print(out)

def cmd_motion_black(c, a, b):
    motions = Motions(c["MOTIONS"])
    fa, fb = int(round(float(a) * c["FPS"])), int(round(float(b) * c["FPS"]))
    tmp = os.path.join(c["WORK"], "_motion_noaudio.mp4")
    enc = enc_h264(c, tmp, pix="rgb24")
    for i in range(fa, fb):
        C = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
        motions.draw(C, A, i / c["FPS"])
        enc.stdin.write(np.clip(C, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    stem = os.path.join(c["OUTDIR"], "STEMS", "04_SFX_MOTION.wav")
    if not os.path.exists(stem): cmd_audio(c)
    out = os.path.join(c["OUTDIR"], "MOTION_ICONES_FUNDO_PRETO.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ss", str(fa / c["FPS"]), "-t", str((fb - fa) / c["FPS"]), "-i", stem,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    print(out)

# ---------------------------------------------------------------- audio
def db(x): return 10 ** (x / 20)

def load_audio(path, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path] + (["-t", str(t)] if t else []) + (["-af", af] if af else [])
    cmd += ["-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def save_wav(path, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_s24le", path],
                   input=a.astype(np.float32).tobytes(), check=True)

def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])

def envelope(x, att=0.02, rel=0.35, win=0.03):
    m = np.abs(x).max(axis=1)
    k = int(win * SR)
    m = np.sqrt(np.convolve(m ** 2, np.ones(k) / k, mode="same"))
    out = np.zeros_like(m); e = 0.0; step = 48
    a_att, a_rel = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR))
    for i in range(0, len(m), step):
        cc = a_att ** step if m[i] > e else a_rel ** step
        e = cc * e + (1 - cc) * m[i]; out[i:i + step] = e
    return out

def cmd_audio(c):
    precisa(os.path.join(SKILL, "assets/sfx/keys/*.wav"), *[os.path.join(SKILL, f"assets/sfx/{n}.wav") for n in ("whoosh", "crash", "shimmer")])
    ev_path = os.path.join(c["WORK"], "events.json")
    write_events(c, blocks_of(c), Motions(c["MOTIONS"]))
    ev = json.load(open(ev_path))
    N = int(round(c["DUR"] * SR))
    fit = lambda a: a[:N] if len(a) >= N else np.vstack([a, np.zeros((N - len(a), 2), np.float32)])
    rnd = random.Random(11)
    voz = fit(load_audio(c["SRC"], c["START"], c["DUR"] + 0.1, af="alimiter=limit=0.70:attack=2:release=80:level=disabled"))
    mus = np.zeros((N, 2), np.float32)
    M = c.get("MUSIC")
    if M:
        mus = fit(load_audio(M["file"], M.get("offset", 0.0), c["DUR"] + 0.1))
        act = np.clip((20 * np.log10(envelope(voz) + 1e-9) + 44) / 10, 0, 1)
        mus *= (db(M.get("gain_db", -5.5)) * db(M.get("duck_db", -6.0) * act))[:, None]
        fo = int(M.get("fade_out", 0.7) * SR)
        if fo: mus[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]
        fi = int(0.05 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
    keys = [k / (np.abs(k).max() + 1e-9) for k in (load_audio(p) for p in sorted(glob.glob(os.path.join(SKILL, "assets/sfx/keys/*.wav"))))]
    tec = np.zeros((N, 2), np.float32)
    last = None
    for t, w in ev["keys"]:
        k = rnd.choice(keys)
        if k is last: k = rnd.choice(keys)
        last = k
        g = db(c["KEYS_DB"]) * w * rnd.uniform(0.8, 1.0)
        i0 = int(max(0, t) * SR); seg = k[:max(0, min(len(k), N - i0))]
        pan = rnd.uniform(-0.15, 0.15)
        tec[i0:i0 + len(seg), 0] += seg[:, 0] * g * (1 - pan); tec[i0:i0 + len(seg), 1] += seg[:, 1] * g * (1 + pan)
    lib = {n: load_audio(os.path.join(SKILL, f"assets/sfx/{n}.wav")) for n in ("whoosh", "crash", "shimmer")}
    mot = np.zeros((N, 2), np.float32)
    for t, name, gdb in ev["motion"]:
        x = lib[name] / (np.abs(lib[name]).max() + 1e-9)
        env_ = np.abs(x).max(axis=1)
        pk = int(np.argmax(env_)) if name == "whoosh" else int(np.argmax(env_ > 0.05 * env_.max()))
        i0 = int(t * SR) - pk; s0 = max(0, -i0); i0 = max(0, i0)
        seg = x[s0:s0 + max(0, min(len(x) - s0, N - i0))]
        mot[i0:i0 + len(seg)] += seg * db(gdb)
    st = os.path.join(c["OUTDIR"], "STEMS"); os.makedirs(st, exist_ok=True)
    mix = voz + mus + tec + mot
    tmp = os.path.join(c["WORK"], "_mix.wav"); save_wav(tmp, mix)
    I, tp = lufs(tmp); os.remove(tmp)
    g = db(-14.0 - I)
    if tp + 20 * np.log10(g) > -1.0: g = db(-1.0 - tp)
    names = [("00_MIX_COMPLETO", mix), ("01_VOZ", voz), ("02_MUSICA", mus), ("03_SFX_TECLADO", tec), ("04_SFX_MOTION", mot)]
    for n, a in names:
        if n == "02_MUSICA" and not M: continue
        if n == "04_SFX_MOTION" and not ev["motion"]: continue
        save_wav(os.path.join(st, n + ".wav"), a * g)
        print(n, "LUFS/pico:", lufs(os.path.join(st, n + ".wav")))

def cmd_drop(path):
    """tempos onde o grave (<120 Hz) sobe forte: candidatos a 'drop' pra cair num corte"""
    a = load_audio(path, af="lowpass=f=120")
    m = np.abs(a).max(axis=1)
    hop = int(0.05 * SR)
    rms = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(m) - hop, hop)])
    dbv = 20 * np.log10(rms)
    sm = np.convolve(dbv, np.ones(10) / 10, mode="same")
    jumps = [(i * 0.05, sm[i + 10] - sm[max(0, i - 10)]) for i in range(10, len(sm) - 10)]
    jumps = [j for j in jumps if j[1] > 12]
    last = -9
    for t, d in jumps:
        if t - last > 2: print(f"{t:7.2f}s  grave sobe {d:+.0f} dB"); last = t

def main():
    if len(sys.argv) < 3: print(__doc__); return
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "drop": return cmd_drop(arg)
    c = load_cfg(arg)
    if cmd != "faces": precisa(*[p for p, _ in F.values()])
    if cmd == "faces": cmd_faces(c)
    elif cmd == "check": cmd_check(c)
    elif cmd == "preview": cmd_preview(c, sys.argv[3])
    elif cmd == "audio": cmd_audio(c)
    elif cmd == "render": cmd_render(c)
    elif cmd == "range": cmd_range(c, sys.argv[3], sys.argv[4])
    elif cmd == "motion-black": cmd_motion_black(c, sys.argv[3], sys.argv[4])
    elif cmd == "all":
        cmd_audio(c); cmd_render(c)
        al = os.path.join(c["OUTDIR"], "ALPHA")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={c['FPS']}",
                        "-i", os.path.join(al, "LETTERINGS_ALPHA.mov"), "-filter_complex", "[0][1]overlay=shortest=1",
                        "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                        os.path.join(al, "LETTERINGS_FUNDO_PRETO.mp4")], check=True)
    else: print(__doc__)

if __name__ == "__main__":
    main()
