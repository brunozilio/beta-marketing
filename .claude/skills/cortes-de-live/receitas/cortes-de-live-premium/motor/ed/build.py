"""Gera spec_<S>.js (o que o engine.js desenha) + audio_<S>.json (o que o mix.py toca)
a partir do roteiro sb_<S>.py + palavras da base (<NAME>.words.json).
uso (na pasta ed/): python build.py <S>         -> imprime cada frase com o estilo de cada palavra; CONFIRA.
"""
import json, sys, importlib, re, os
import numpy as np, librosa

ED = os.getcwd().replace(chr(92), "/")
STOP = set("""a an the of to in on at for and or but so if is it it's its we you you're you've your our us he she they them
that that's this these those with by be been was are do did have has had not don't just like let's let me my i i'm
as up off from about when what who why how then now over there their""".split())

def tokens(ws, fix):
    out = []
    for a, b, t in ws:
        t = t.strip()
        if out and (t.startswith(",") or t.startswith("%") or (t.startswith("-") and len(t) > 1)):
            out[-1] = (out[-1][0], b, out[-1][2] + t)
            continue
        out.append((a, b, t))
    res = [list(x) for x in out]
    for kk, vv in fix.items():  # cada correção vai só na palavra MAIS próxima
        if not res: break
        j = min(range(len(res)), key=lambda i: abs(res[i][0] - kk))
        if abs(res[j][0] - kk) < 0.25:
            res[j][2] = vv
    res = [tuple(x) for x in res]
    return res

def clean(t):
    t = re.sub(r"[,.]+$", "", t)
    return t

def beats_for(track, offset, dur):
    y, sr = librosa.load(f"{ED}/music/{track}.wav", sr=22050, mono=True)
    _, bt = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(bt, sr=sr)
    return [round(float(b + offset), 3) for b in bt if 0 <= b + offset <= dur]

def imagens(sb):
    """toda imagem de ed/assets vira IMG[<nome sem extensao>] no motor; sb.IMAGES sobrescreve/acrescenta."""
    im = {}
    for f in sorted(os.listdir(f"{ED}/assets")):
        k, ext = os.path.splitext(f)
        if ext.lower() in (".png", ".jpg", ".jpeg") and not k.startswith("_"):
            im[k] = f"assets/{f}"
    im.update(getattr(sb, "IMAGES", {}))
    return im

def main(S):
    sb = importlib.import_module(f"sb_{S}")
    name = sb.NAME   # nome da base: cortes/<NAME>_BASE.mp4
    ws = json.load(open(f"{ED}/{name}.words.json"))
    tk = tokens(ws, getattr(sb, "FIX", {}))
    def snap(t0):
        best = min(tk, key=lambda x: abs(x[0] - t0))
        return best[0] if abs(best[0] - t0) < 0.12 else t0
    PH = {}
    for k0, v in sb.PHRASES.items():
        PH[snap(k0)] = v
    starts = sorted(PH.keys())
    phrases = []
    for i, st in enumerate(starts):
        en = starts[i + 1] if i + 1 < len(starts) else 1e9
        opt = dict(PH[st])
        sel = [x for x in tk if st - 0.005 <= x[0] < en - 0.005]
        if opt.pop("skip", False) or not sel:
            continue
        styles = opt.pop("st", {})
        drop = set(opt.pop("drop", []))
        wl = []
        for a, b, t in sel:
            k = round(a, 2)
            if any(abs(d - a) < 0.07 for d in drop):
                continue
            txt = clean(t)
            sv = None
            for kk, vv in styles.items():
                if abs(kk - a) < 0.12 and min(sel, key=lambda x: abs(x[0] - kk))[0] == a:
                    sv = vv
            w = {"t": round(a, 3), "x": txt}
            if isinstance(sv, dict):
                w.update(sv)
                sv = sv.get("st")
            st_ = sv or ("l" if txt.lower().strip("?!") in STOP else "n")
            w["st"] = st_
            wl.append(w)
        mt = opt.pop("min_t", None)
        if mt is not None:
            for w in wl:
                w["t"] = max(w["t"], mt)
        t1 = opt.pop("t1", None) or (min(en, sel[-1][1] + 0.9))
        ph = {"t0": round(st, 3), "t1": round(t1, 3), "w": wl}
        ph.update(opt)
        if "exitT" not in ph:
            ph["exitT"] = round(min(t1, en - 0.08), 3)
        phrases.append(ph)
    dur = sb.DUR
    beats = beats_for(sb.TRACK, sb.MUSIC_OFFSET, dur)
    fast = list(getattr(sb, "FAST", []))
    for k in sb.VIDEO:
        if k.get("tr", .42) > 0:
            fast.append([k["t"] - .02, k["t"] + k.get("tr", .42) + .05])
    for s in sb.SCENES:
        if s["type"] in ("paper", "obj"):
            fast.append([s["t0"] - .02, s["t0"] + 1.0]); fast.append([s["t1"] - .45, s["t1"] + .1])
            for r in s.get("rows", []):
                if r.get("hl"): fast.append([r["hl"], r["hl"] + .4])
            if s.get("to"): fast.append([s["to"]["t"], s["to"]["t"] + .8])
        if s["type"] in ("kin", "cover", "lower"):
            fast.append([s["t0"] - .02, s["t0"] + .7]); fast.append([s["t1"] - .3, s["t1"] + .05])
        if s["type"] in ("asset", "bill", "chips", "cards2", "stamp"):
            fast.append([s["t0"] - .02, s["t0"] + .9])
        if s["type"] == "bill" and "ts" in s:
            fast.append([s["ts"], s["ts"] + 1.3])
        if s["type"] == "asset" and s.get("to"):
            fast.append([s["to"]["t"], s["to"]["t"] + .8])
        if s["type"] == "chart" and s.get("zoom"):
            fast.append([s["zoom"]["t"], s["zoom"]["t"] + 1])
        if s["type"] in ("asset", "chips", "cards2", "odo", "ring", "chart", "timeline", "bill", "title"):
            fast.append([s["t1"] - .45, s["t1"] + .1])
    pans = list(getattr(sb, "PANS", []))
    if getattr(sb, "AUTO_PANS", False):
        def mode_at(t):
            m = None
            for k in sb.VIDEO:
                if k["t"] <= t: m = k["mode"]
            return m
        side = 1; n = 0
        for ph in phrases:
            if mode_at(ph["t0"]) == "full":
                n += 1
                if n % 2 == 0:
                    side = -side; pans.append([round(ph["t0"] - .3, 3), .5 + .055 * side])
            else:
                n = 0
    for p in pans:
        fast.append([p[0], p[0] + 1.1])
    for w in getattr(sb, "WHIPS", []):
        fast.append([w["t"] - .2, w["t"] + .5])
    spec = {"name": S, "dur": dur, "nframes": sb.NFRAMES, "frames": f"fr/{name}", "framesW": f"fr_w/{name}", "framesP": f"fr_p/{name}", "pans": pans, "focus": sb.FOCUS,
            "bg": getattr(sb, "BG", [[0, "navy"]]), "whips": getattr(sb, "WHIPS", []), "camzoom": getattr(sb, "CAMZOOM", []),
            "beats": beats, "phrases": phrases, "video": sb.VIDEO, "zooms": sb.ZOOMS, "scenes": sb.SCENES,
            "fast": fast, "images": imagens(sb)}
    open(f"{ED}/spec_{S}.js", "w", encoding="utf8").write("window.SPEC=" + json.dumps(spec, ensure_ascii=False) + ";")
    json.dump({"name": sb.NAME, "sfx": sb.SFX, "track": sb.TRACK, "offset": sb.MUSIC_OFFSET, "dur": dur, "flips": [
        [b for b in beats if s["t0"] <= b < s["t1"]] for s in sb.SCENES if s["type"] == "flip"]},
              open(f"{ED}/audio_{S}.json", "w"), indent=1)
    print(S, "frases", len(phrases), "batidas", len(beats), "fast", len(fast))
    for ph in phrases:
        print(f"  {ph['t0']:6.2f}-{ph['exitT']:6.2f} y={ph.get('y', '-')}: " + " ".join(f"{w['x']}[{w['st']}]" for w in ph["w"]))

if __name__ == "__main__":
    sys.path.insert(0, ED)
    main(sys.argv[1])
