"""ADS PRO v3 (user notes on Reel 1, 2026-10-22) -> <tag>/job.json for build_ae.jsx. Usage: design3.py r2|r4
- no roto; the speaker is ALWAYS in frame (face path from SAM + hand points, face kept inside x 260-820)
- letterings away from the side edges (110 px) and around the middle of the frame in height
- every word enters exactly when it is spoken (per-word start times from the forced alignment)
- calm camera: a framing is held across takes; it only changes on a hard cut (instant punch in / out), never the
  "back out and zoom in again" on every take; side pans are eased in and out and follow the speaker
- texts that end before their take get the user's exit preset "TXT IN.OUT Position Opacity" (flag exit=True)
World = AE comp space; 4K plate at z=0 scaled 0.8889; camera at framing f sits at z=-1050/f."""
import importlib, importlib.util, json, os, re, sys
from pathlib import Path

import numpy as np
from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TAG = sys.argv[1] if len(sys.argv) > 1 else "r2"
# motion port: everything of a reel lives in <LEE_WORK>/<tag>/ (scenes.py, anno.json, track_sam.json, words.json,
# plate_g.mp4, voice.wav); the old layout (scripts/<tag>/ + scripts/scenes_<tag>.py) still works.
WORK = Path(os.environ.get("LEE_WORK", str(HERE)))
OUT = WORK / TAG
_sc = OUT / "scenes.py"
if _sc.exists():
    _spec = importlib.util.spec_from_file_location(f"scenes_{TAG}", _sc)
    SC = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SC)
else:
    SC = importlib.import_module(f"scenes_{TAG}")
SCENES, END, NAME = SC.SCENES, SC.END, SC.NAME
# Licensed fonts when installed (LEE_FONTS points at them), else the free look-alikes shipped in ../fonts.
FONTS = Path(os.environ.get("LEE_FONTS", str(HERE.parent / "fonts")))
LICENSED = os.environ.get("LEE_LICENSED_FONTS") == "1"
FPS = float(os.environ.get("LEE_FPS", "25"))   # the plate and the comp run at 25 fps (style_spec)
PS = 0.888889
ZOOM = 1050.0
GOLD, WHITE = "#E79828", "#FFFFFF"
EXIT_DUR = 0.792                          # the preset's offset keys span 0.792 s

ROLES = {   # font file, PostScript name, tracking, screen px, look
    "sm_helv":  ("HelveticaNeue-Medium.otf", "HelveticaNeue-Medium", -15, 66, "small"),
    "sm_pjs":   ("PlusJakartaSans-SemiBold.ttf", "PlusJakartaSans-SemiBold", -40, 64, "small"),
    "sm_corm":  ("CormorantGaramond-BoldItalic.ttf", "CormorantGaramond-BoldItalic", -15, 80, "small"),
    "ed":       ("PPEditorialNew-Regular.otf", "PPEditorialNew-Regular", -50, 90, "line"),
    "big_art":  ("ArticulatCF-ExtraBold.otf", "ArticulatCF-ExtraBold", -60, 190, "big"),
    "big_ed":   ("PPEditorialNew-Italic.otf", "PPEditorialNew-Italic", -40, 220, "big"),
    "big_aws":  ("AwesomeSerif-BoldExtraTall.otf", "AwesomeSerif-BoldExtraTall", -60, 230, "big"),
}
FREE_FILES = {   # role font -> free file in ../fonts, and its PostScript name (build_ec.jsx maps the same way)
    "HelveticaNeue-Medium.otf": "Inter[opsz,wght].ttf",
    "PlusJakartaSans-SemiBold.ttf": "PlusJakartaSans-SemiBold.ttf",
    "CormorantGaramond-BoldItalic.ttf": "PlayfairDisplay-Italic[wght].ttf",
    "PPEditorialNew-Regular.otf": "PlayfairDisplay[wght].ttf",
    "ArticulatCF-ExtraBold.otf": "Montserrat-ExtraBold.ttf",
    "PPEditorialNew-Italic.otf": "PlayfairDisplay-Italic[wght].ttf",
    "AwesomeSerif-BoldExtraTall.otf": "DMSerifDisplay-Regular.ttf",
}
if not LICENSED:
    ROLES = {k: (FREE_FILES[v[0]],) + v[1:] for k, v in ROLES.items()}
MARGIN = 110                              # letterings keep off the side edges
FACE_Y = 700
FACE_X = {"C": 540, "L": 690, "R": 390}   # side framings keep the face well inside the frame
EASE = (70, 85)

BROLL = {}
ANNO = json.loads((OUT / "anno.json").read_text())
TRACK = json.loads((OUT / "track_sam.json").read_text()) if (OUT / "track_sam.json").exists() else None
WORDS = json.loads(((OUT / "words.json") if (OUT / "words.json").exists() else (HERE / f"{TAG}_words.json")).read_text())

def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())

def word_times(t, text):
    """Start time of every word of a lettering: the aligned words from the one nearest t, matched in order."""
    toks = [w for w in text.split() if norm(w)]
    i0 = min(range(len(WORDS)), key=lambda i: abs(WORDS[i]["t"] - t))
    out, j = [], i0
    for k, tok in enumerate(toks):
        # look a couple of words ahead for the same word (the alignment splits "21-year-old", "$100 ,000"...)
        hit = next((jj for jj in range(j, min(j + 3, len(WORDS))) if norm(WORDS[jj]["w"]) and
                    (norm(WORDS[jj]["w"]) in norm(tok) or norm(tok) in norm(WORDS[jj]["w"]))), None)
        if hit is None:
            hit = min(j, len(WORDS) - 1)
        out.append(WORDS[hit]["t"])
        j = hit + 1
    for k in range(1, len(out)):                     # never go back in time
        out[k] = max(out[k], out[k - 1])
    return out

def to_world(sx, sy):
    return 540 + (sx - 1920) * PS, 960 + (sy - 1080) * PS

def text_w(role, text, px):
    f, _, trk, _, _ = ROLES[role]
    return ImageFont.truetype(str(FONTS / f), int(px)).getlength(text) + trk / 1000 * px * max(0, len(text) - 1)

def cam_key(t, f, x, y, eout=None, ein=None):
    return dict(t=round(t, 4), f=round(f, 4), x=round(x, 2), y=round(y, 2), eout=eout, ein=ein)

def layout(side, items, kind, caption_y=None):
    """Tight block (lines nearly touching), kept MARGIN px off the sides, centred around the middle of the frame."""
    maxw = (1080 - 2 * MARGIN) * (0.55 if side in "LR" else 1.0)
    sized = []
    for t, text, role, col in items:
        px = ROLES[role][3]
        w = text_w(role, text, px)
        if w > maxw:
            px *= maxw / w
        sized.append([(t, text, role, col), px, ROLES[role][4]])
    lines, y, prev = [], 0.0, None
    for it, px, look in sized:
        cap = 0.72 * px
        if prev is None:
            y = cap
        else:
            ppx, plook = prev
            y += 0.16 * ppx + cap - 0.05 * max(px, ppx) + (6 if plook == "big" or look == "big" else 0)
        lines.append([it, px, y])
        prev = (px, look)
    h = lines[-1][2] + 0.16 * lines[-1][1]
    if caption_y is not None:
        top = caption_y
    elif side == "C":
        top = (1010 if kind == "talk" else 900) - h / 2      # under her chin / mid frame on b-roll
    else:
        top = 960 - h / 2                                     # beside her, centred in the frame
    x, just = {"L": (MARGIN, "L"), "R": (1080 - MARGIN, "R"), "C": (540, "C")}[side]
    return [(it, x, top + yy, px, just) for it, px, yy in lines]

CUTS = [s[0] for s in SCENES] + [END]

def follow(t0, t1):
    """Face path (world) for a talk scene, piecewise per source cut (a take can hold several cuts of the talk): inside
    each cut the SAM body track is pulled onto that cut's hand points and smoothed +-0.3 s; at a cut it jumps."""
    ts = np.arange(t0, t1 + 1e-6, 1 / FPS)
    xs = np.zeros(len(ts)); ys = np.zeros(len(ts))
    edges = [t0] + [c for c in CUTS if t0 + 0.02 < c < t1 - 0.02] + [t1 + 1e-6]
    for a, b in zip(edges, edges[1:]):
        m = (ts >= a - 1e-6) & (ts < b)
        if not m.any():
            continue
        tt = ts[m]
        an = sorted(x for x in ANNO if a - 0.02 <= x[0] < b) or [min(ANNO, key=lambda x: abs(x[0] - (a + b) / 2))]
        at = np.array([x[0] for x in an]); ay = np.array([x[2] for x in an], float)
        x = np.interp(tt, at, np.array([q[1] for q in an], float))
        if TRACK:
            T, X = np.array(TRACK["t"]), np.array(TRACK["x"])
            k = (T >= a - 0.01) & (T < b + 0.01)
            if k.sum() > 5:
                sx = np.interp(tt, T[k], X[k])
                dx = np.array([q[1] - np.interp(q[0], T[k], X[k]) for q in an])
                x = sx + np.interp(tt, at, dx)
        w = max(1, int(0.3 * FPS))
        xs[m] = [x[max(0, i - w): i + w + 1].mean() for i in range(len(x))]
        ys[m] = np.interp(tt, at, ay)
        if TRACK:
            T, Y = np.array(TRACK['t']), np.array(TRACK['y'])
            k = (T >= a - 0.01) & (T < b + 0.01)
            if k.sum() > 5:
                yy = np.interp(tt, T[k], Y[k]); ys[m] = [yy[max(0, i - w): i + w + 1].mean() for i in range(len(yy))]
    out = []
    keys = sorted(set([round(float(k), 4) for k in np.arange(t0, t1, 0.2)] + [round(t1, 4)] +
                      [round(c - 1 / FPS, 4) for c in edges[1:-1]] + [round(c, 4) for c in edges[1:-1]]))
    for tk in keys:
        i = min(len(ts) - 1, max(0, int(round((tk - t0) * FPS))))
        wx, wy = to_world(xs[i], ys[i])
        out.append(dict(t=tk, x=round(float(wx), 2), y=round(float(wy), 2)))
    return out

def clamp(cx, cy, f):
    """Keep the view inside the 4K plate (world x -1166..2246, y 0..1920)."""
    hw, hh = 540 / f, 960 / f
    return min(max(cx, -1166 + hw), 2246 - hw), min(max(cy, hh), 1920 - hh)

def off(side, f):
    fy = 560 if f < 1.6 else FACE_Y
    fx = FACE_X[side] if f < 1.6 else {'C':540,'L':720,'R':360}[side]
    return -(fx - 540) / f, -(fy - 960) / f

def ae_ease(u, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        s_ = (lo + hi) / 2
        x = 3 * (1 - s_) ** 2 * s_ * a + 3 * (1 - s_) * s_ ** 2 * (1 - b) + s_ ** 3
        lo, hi = (s_, hi) if x < u else (lo, s_)
    s_ = (lo + hi) / 2
    return 3 * (1 - s_) * s_ ** 2 + s_ ** 3

def cam_at(cams, t):
    if t <= cams[0]["t"]:
        c = cams[0]; return c["f"], c["x"], c["y"]
    for a, b in zip(cams, cams[1:]):
        if a["t"] <= t <= b["t"]:
            u = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
            k = ae_ease(u, (b["eout"] or 16.67) / 100, (b["ein"] or 16.67) / 100)
            za, zb = -ZOOM / a["f"], -ZOOM / b["f"]
            z = za + (zb - za) * k
            return -ZOOM / z, a["x"] + (b["x"] - a["x"]) * k, a["y"] + (b["y"] - a["y"]) * k
    c = cams[-1]
    return c["f"], c["x"], c["y"]

def fol_at(fl, t):
    ts = [k["t"] for k in fl]
    return float(np.interp(t, ts, [k["x"] for k in fl])), float(np.interp(t, ts, [k["y"] for k in fl]))

def is_caption(items):
    return all(it[2] == "ed" for it in items)

def scene_job(i, sc, f_hold):
    """f_hold: the framing carried over from the previous talk take (None = use the scene's own)."""
    t0, t1, kind, f_want, blocks = sc
    talk = kind == "talk"
    cams, texts, fl, fr = [], [], None, {}

    def add(t, ff, side, eo=None, ei=None):
        if cams and t < cams[-1]["t"] + 0.034:
            return False
        cams.append(cam_key(t, ff, *off(side, ff), eo, ei))
        return True

    f = f_want if f_want else (f_hold or 1.8)          # a scene only changes the framing when it asks to (hard cut)
    if not talk:
        cams += [cam_key(t0, 1.0, 540, 960), cam_key(t1, 1.06, 540, 960, 33, 33)]
        for bi in range(len(blocks)):
            fr[bi] = (1.0, 540, 960, "C")
    else:
        fl = follow(t0, t1)
        first = blocks[0] if blocks else None
        cur = first[0] if (first and first[0] in "LR" and not is_caption(first[1]) and first[1][0][0] - t0 < 0.9) else "C"
        add(t0, f, cur)                                  # the cut lands already framed: no zoom on every take
        for bi, (side, items) in enumerate(blocks):
            tb = items[0][0]
            if is_caption(items) or side == cur or side == "C" and cur == "C":
                fr[bi] = (f, *off(cur, f), "C" if is_caption(items) else side)
                continue
            tm = max(cams[-1]["t"] + 0.05, tb - 0.45)
            dur = min(1.1, max(0.6, (t1 - tm) * 0.6))
            add(tm, f, cur)
            add(min(tm + dur, t1 - 0.05), f, side, *EASE)
            fr[bi] = (f, *off(side, f), side)
            cur = side
            nxt = blocks[bi + 1][1][0][0] if bi + 1 < len(blocks) else t1
            if side in "LR" and bi + 1 < len(blocks) and nxt - items[-1][0] > 1.6:
                tb2 = max(items[-1][0] + 1.0, nxt - 1.4)
                if add(tb2, f, side):
                    add(min(tb2 + 1.0, t1 - 0.05), f, "C", *EASE)
                    cur = "C"
        if cams[-1]["t"] < t1 - 0.05:
            add(t1, f, cur)
    for bi, (side, items) in enumerate(blocks):
        f_, cx, cy, side_ = fr[bi]
        caption = is_caption(items)
        lay = layout(side_, items, kind, (1130 if talk else 920) if caption else None)
        swap = caption and len(items) > 1
        if swap:
            lay = [(it, x, lay[0][2], px, j) for it, x, _, px, j in lay]
        t_end = t1
        if bi + 1 < len(blocks):
            nb = blocks[bi + 1]
            moves = talk and nb[0] != side_ and not is_caption(nb[1]) and not caption
            # the camera leaves for the next side 0.45 s before that block: this block exits before the move
            t_end = min(t1, nb[1][0][0] - (0.45 if moves else 0.0))
        for k, (it, sx, sy, px, just) in enumerate(lay):
            t, text, role, col = it
            look = ROLES[role][4]
            end = lay[k + 1][0][0] if swap and k + 1 < len(lay) else t_end
            z = -40 if talk else 0
            kk = (z + ZOOM / f_) / ZOOM
            wt = word_times(t, text)
            t_in = max(t0, min(wt[0], t) - 0.04)
            exit_ = end < t1 - 0.05 and end - t_in > EXIT_DUR + 0.3
            if exit_ and not (bi + 1 < len(blocks) and talk and blocks[bi + 1][0] != side_):
                end = min(end + 0.15, t1)                   # same side / caption next: finish just after it lands
            texts.append(dict(t=round(t_in, 4), end=round(end, 4), text=text, role=role, font=ROLES[role][1],
                              tracking=ROLES[role][2], size=round(px, 1), color=col, just=just,
                              x=round(cx + (sx - 540) * kk, 2), y=round(cy + (sy - 960) * kk, 2), z=z,
                              scale=round(kk * 100, 3), look=look, diff=False, sweep=False, ramp=False,
                              glow=(col == GOLD), behind=None, words=[round(w - t_in, 3) for w in wt],
                              exit=exit_, exit_dur=EXIT_DUR))
    return dict(i=i, t0=t0, t1=t1, kind=kind, broll=None if talk else BROLL[kind], cams=cams, texts=texts,
                follow=fl), (f if talk else f_hold)

def bake(sc):
    if not sc["follow"]:
        return sc
    fl, cams = sc["follow"], sc["cams"]
    dense = []
    cuts = [c for c in CUTS if sc["t0"] + 0.02 < c < sc["t1"] - 0.02]
    times = sorted(set([round(float(x), 4) for x in np.arange(sc["t0"], sc["t1"], 2 / FPS)] + [round(sc["t1"], 4)] +
                       [round(c - 1 / FPS, 4) for c in cuts] + [round(c, 4) for c in cuts]))
    for tt in times:                                  # exact keys either side of a source cut: the camera jumps with her
        f, ox, oy = cam_at(cams, tt)
        fx, fy = fol_at(fl, tt)
        cx, cy = clamp(fx + ox, fy + oy, f)
        dense.append(dict(t=round(tt, 4), f=round(f, 4), x=round(cx, 2), y=round(cy, 2), eout=None, ein=None,
                          dx=cx - (fx + ox), dy=cy - (fy + oy)))
    sc["cams"], sc["linear"] = dense, True
    for T in sc["texts"]:
        path, t = [], T["t"]
        dts = [c["t"] for c in dense]
        tl = sorted(set([round(float(x), 4) for x in np.arange(T["t"], T["end"] + 2 / FPS, 2 / FPS)] +
                        [round(c - 1 / FPS, 4) for c in cuts if T["t"] < c < T["end"]] +
                        [round(c, 4) for c in cuts if T["t"] < c < T["end"]]))
        for t in tl:
            tt = min(t, sc["t1"])
            fx, fy = fol_at(fl, tt)
            # where the camera is held back by the plate edge the text moves with it, so it stays in frame
            ddx = float(np.interp(tt, dts, [c["dx"] for c in dense]))
            ddy = float(np.interp(tt, dts, [c["dy"] for c in dense]))
            path.append([round(t, 4), round(fx + ddx + T["x"], 2), round(fy + ddy + T["y"], 2), T["z"]])
        T["path"] = path
    return sc

def check(scenes):
    """Face must stay in frame (x 260-820) and texts must not run off the sides."""
    bad = 0
    for S in scenes:
        if S["kind"] != "talk":
            continue
        ts = [c["t"] for c in S["cams"]]
        for t in np.arange(S["t0"], S["t1"], 0.1):
            f, cx = [float(np.interp(t, ts, [c[k] for c in S["cams"]])) for k in ("f", "x")]
            fx = 540 + (fol_at(S["follow"], t)[0] - cx) * f
            if fx < 90 or fx > 990:
                bad += 1
                print(f"  face near edge: scene {S['i']} t={t:.2f} x={fx:.0f}")
        for T in S["texts"]:
            for t in np.arange(T["t"] + 0.5, T["end"], 0.25):
                f, cx = [float(np.interp(t, ts, [c[k] for c in S["cams"]])) for k in ("f", "x")]
                px = np.interp(t, [q[0] for q in T["path"]], [q[1] for q in T["path"]])
                sx = 540 + (px - cx) * ZOOM / (T["z"] + ZOOM / f)
                w = text_w(T["role"], T["text"], T["size"])
                lo = sx - (w if T["just"] == "R" else w / 2 if T["just"] == "C" else 0)
                if lo < 40 or lo + w > 1040:
                    bad += 1
                    print(f"  text off: scene {S['i']} t={t:.2f} '{T['text']}' x {lo:.0f}..{lo + w:.0f}")
                    break
    print("problems:", bad)

def main():
    scenes, f_hold = [], None
    for i, s in enumerate(SCENES):
        sj, f_hold = scene_job(i, s, f_hold)
        sj['card'] = i in getattr(SC, 'CARDS', [])
        scenes.append(bake(sj))
    job = dict(fps=FPS, comp_fps=FPS, dur=END, w=1080, h=1920, ps=PS, zoom=ZOOM, tag=TAG, name=NAME, licensed_fonts=LICENSED,
               plate=str(OUT / "plate_g.mp4").replace("\\", "/"), mattes=[], scenes=scenes)
    (OUT / "job.json").write_text(json.dumps(job, indent=1))
    print("scenes", len(scenes), "texts", sum(len(s["texts"]) for s in scenes),
          "exits", sum(T["exit"] for s in scenes for T in s["texts"]))
    check(scenes)

if __name__ == "__main__":
    main()
