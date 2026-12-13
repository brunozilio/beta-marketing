"""Bake the approved look (OPT) for every (camera, trim) used in shot_trims.json into 65^3 cubes, copy them into Resolve's
LUT dir under a versioned name (Resolve caches cubes by name). python grade/bake_luts.py  (cwd = _EDIT)"""
import json, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K

VER = "v1"
OPT = "2_pelicula"                       # approved by the user on prints (2026-09-29)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, f"luts_{VER}"); os.makedirs(OUT, exist_ok=True)
# subpasta de LUTs do projeto dentro da pasta de LUTs do Resolve; LUT_SUBDIR sobrepõe
RESOLVE = os.path.join(os.environ.get("RESOLVE_LUT_DIR") or {
    "win32": r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT",
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"}.get(sys.platform, "/opt/resolve/LUT"),
                       os.environ.get("LUT_SUBDIR", "SEP"))
prm = json.load(open(os.path.join(HERE, "primaries.json")))
trims = json.load(open(os.path.join(HERE, "shot_trims.json")))

def name(cam, t):
    return f"RicksonAmorim_{VER}_{cam}_{'p' if t >= 0 else 'm'}{abs(round(t * 10)):02d}.cube"

if __name__ == "__main__":
    os.makedirs(RESOLVE, exist_ok=True)
    need = sorted({(r["cam"], r["trim"]) for tl in trims.values() for tr in tl.values() for r in tr.values()})
    for cam, t in need:
        dst = os.path.join(OUT, name(cam, t))
        if not os.path.exists(dst):
            K.write_cube(dst, lambda rgb: K.look(rgb, prm[cam], K.OPTIONS[OPT], t, cam), n=65)
        shutil.copy2(dst, os.path.join(RESOLVE, name(cam, t)))
        print("ok", name(cam, t))
