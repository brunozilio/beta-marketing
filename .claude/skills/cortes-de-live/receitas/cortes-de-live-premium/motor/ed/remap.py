"""Remapeia os tempos de um roteiro quando a BASE e recortada depois de roteirizada
(nota de cliente: tirar "right?", tropeco, palavra comida). base antiga -> tempo da live -> base nova.
ANTES de rodar cortar.py de novo, copie cortes.json para cortes_<versao>.json (o que o roteiro usou).
Uso num roteiro novo (ver SKILL.md, "Notas do cliente"):
    import sb_<S> as B, remap
    _m = remap.apply(B, B.NAME, "cortes_v1.json")      # DUR, PHRASES, VIDEO, BG, WHIPS, ZOOMS, SCENES, SFX, FIX, R
"""
import json, copy, os
P = os.path.dirname(os.getcwd())
FPS = 30

def pieces(plano):
    out, t = [], 0.0
    for sec in ("hook", "pausa", "conteudo"):
        for a, b in plano[sec]:
            n = round((b - a) * FPS) / FPS
            out.append((sec, t, a, a + n)); t += n
    return out, t

def make(name, antigo):
    old, _ = pieces(json.load(open(f"{P}/{antigo}"))[name])
    new, dur = pieces(json.load(open(f"{P}/cortes.json"))[name])

    def R(t):
        for sec, bs, a, b in old:
            if bs - 1e-6 <= t < bs + (b - a) + 1e-6:
                src = a + (t - bs)
                cands = [p for p in new if p[0] == sec]
                for s2, bs2, a2, b2 in cands:
                    if a2 - 1e-6 <= src <= b2 + 1e-6:
                        return round(bs2 + (src - a2), 3)
                # caiu num trecho removido: vai para o início do pedaço seguinte
                nxt = [p for p in cands if p[2] >= src]
                if nxt:
                    return round(nxt[0][1], 3)
                return round(cands[-1][1] + (cands[-1][3] - cands[-1][2]), 3)
        return round(t + (dur - old[-1][1] - (old[-1][3] - old[-1][2])), 3)
    return R, dur

TK = {"t", "t0", "t1", "ts", "sweep", "ta", "tb", "hl", "subT", "rule", "exitT", "min_t"}

def walk(o, R):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in TK and isinstance(v, (int, float)):
                o[k] = R(v)
            elif k == "draw":
                o[k] = [R(x) for x in v]
            elif k == "keys" and isinstance(v, list):
                o[k] = [[R(x[0])] + list(x[1:]) for x in v]
            elif k == "st" and isinstance(v, dict):
                o[k] = {R(kk): vv for kk, vv in v.items()}
            elif k == "drop":
                o[k] = [R(x) for x in v]
            else:
                walk(v, R)
    elif isinstance(o, list):
        for x in o:
            walk(x, R)
    return o

def apply(sb, name, antigo="cortes_anterior.json"):
    R, dur = make(name, antigo)
    out = {}
    out["PHRASES"] = {R(k): walk(copy.deepcopy(v), R) for k, v in sb.PHRASES.items()}
    out["VIDEO"] = walk([dict(k) for k in sb.VIDEO], R)
    out["BG"] = [[R(t), v] for t, v in sb.BG]
    out["WHIPS"] = walk(copy.deepcopy(sb.WHIPS), R)
    out["ZOOMS"] = [[R(t), v] for t, v in sb.ZOOMS]
    out["SCENES"] = walk(copy.deepcopy(sb.SCENES), R)
    out["SFX"] = [[R(s[0])] + list(s[1:]) for s in sb.SFX]
    out["FIX"] = {R(k): v for k, v in sb.FIX.items()}
    out["DUR"] = round(dur, 3)
    out["R"] = R
    return out
