"""bake one 65^3 cube per (look option, person, camera) and check each against the Python look with ffmpeg lut3d"""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K, opts as O
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "luts_v1"); os.makedirs(OUTD, exist_ok=True)
N = 65
# Sony XAVC HS S-Log3 is flagged FULL range (and Entrevistada's Premiere export maps it full->tv: code8 = 16 + 219*code10/1023,
# so Resolve's video-range read of it gives the same P = code10/1023) (color_range=pc): Resolve (Data Level: Auto) feeds the LUT P = code/1023,
# while the recipe/prints use P = (code-64)/876 (ffmpeg in_range=tv). v1 cubes skipped this remap and the renders came out
# flatter than the approved print (shadows up, highlights down, faces ~unchanged at the fixed point code ~444).
RESOLVE_FULL = True
TAG = "v1"
def to_recipe_P(P):
    return np.clip((1023.0 * P - 64.0) / 876.0, 0, 1) if RESOLVE_FULL else P
def bake(name, who, cam, e):
    O.WHO_NOW[0] = who
    g = np.linspace(0, 1, N); b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = np.clip(O.LOOKS[name](to_recipe_P(rgb), cam, e), 0, 1).reshape(-1, 3)
    path = os.path.join(OUTD, f"GabrielScarabelli_{TAG}_{'SEPV2' if name == '1_sep_v2' else name}_{who}_CAM-{cam}.cube")
    with open(path, "w") as fh:
        fh.write(f'TITLE "Gabriel Scarabelli {TAG} {name} {who} CAM {cam} ({e:+.2f} stop, input = Resolve full-range code/1023)"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        fh.write("\n".join(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}" for v in out) + "\n")
    return path
def check(path, key, name, who, cam, e):
    """ffmpeg: source frame (same decode as the stills) through the cube vs the Python look on the same frame"""
    P = K.load16(os.path.join(HERE, "src", f"{key}_{cam}.png"))
    O.WHO_NOW[0] = who; ref = np.clip(O.LOOKS[name](P, cam, e), 0, 1)
    tmp = os.path.join(OUTD, "_chk.png")
    rel = os.path.relpath(path, HERE).replace("\\", "/")
    src_png = os.path.join(HERE, "src", f"{key}_{cam}.png")
    if RESOLVE_FULL:   # rebuild what Resolve sees from the legal-expanded still: P_full = (64 + 876 P) / 1023
        full = np.clip((64.0 + 876.0 * P) / 1023.0, 0, 1)
        src_png = os.path.join(OUTD, "_full.png"); cv2.imwrite(src_png, (full[..., ::-1] * 65535 + 0.5).astype(np.uint16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_png, "-vf",
                    f"format=gbrp16le,lut3d=file='{rel}':interp=tetrahedral,format=rgb48le", tmp], check=True, cwd=HERE)
    got = cv2.imread(tmp, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64) / 65535
    d = np.abs(got - ref) * 255
    return float(d.mean()), float(np.percentile(d, 99))
if __name__ == "__main__":
    expo = json.load(open(os.path.join(HERE, "opts_expo.json")))
    names = sys.argv[1:] or ["1_sep_v2"]
    for name in names:
        for who, key, cams in (("Gabriel", "T05_600", "AB"), ("Entrevistada", "T01_420", "A")):
            for cam in cams:
                e = expo[name][who][cam]; p = bake(name, who, cam, e)
                m, p99 = check(p, key, name, who, cam, e)
                print(f"{os.path.basename(p):45s} {e:+.2f} stop | cube vs recipe: mean {m:.2f}/255, p99 {p99:.2f}", flush=True)
