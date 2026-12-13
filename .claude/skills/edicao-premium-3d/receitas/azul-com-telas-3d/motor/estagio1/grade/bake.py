"""Bake the approved look (C = Fuji 3513 20% + La Crème 20%, then contrast 30%) into one 65^3 cube per setup.
Cube input = P = code/1023 (FX3 XAVC HS flagged full range; ffmpeg: in_range=pc -> gbrp16le, Resolve: Data Level Auto).
Checked against the Python look on the sample frames with ffmpeg lut3d (tetrahedral)."""
import json, os, shutil, subprocess, numpy as np, cv2
from common import *
import look

APPROVED = look.OPTIONS["C"] + [("contrast", 1.30)]
cal = json.load(open("cal.json"))
N = 65
os.makedirs("cubes", exist_ok=True)
g = np.linspace(0, 1, N)
B, G, R = np.meshgrid(g, g, g, indexing="ij")          # .cube order: R fastest, then G, then B
P = np.stack([R, G, B], -1).reshape(-1, 1, 3)
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
for setup in ("couch_beige", "couch_pink", "counter_pink"):
    out = look.apply(P, setup, APPROVED, cal[setup]).reshape(-1, 3)
    path = f"cubes/MelissaVazquez_v1_C_ct30_{setup}.cube"
    with open(path, "w") as f:
        f.write(f'TITLE "look C + contrast 30% ({setup})"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        f.write("\n".join(f"{r:.6f} {gg:.6f} {b:.6f}" for r, gg, b in out) + "\n")
    print("baked", path)

# check: python look vs ffmpeg lut3d on a sample frame of each setup
for name, setup in (("FX3_9048_0.35", "couch_beige"), ("FX3_9054_0.35", "couch_pink"), ("FX3_9062_0.35", "counter_pink")):
    src = f"src/{name}.png"
    ref = look.apply(load(src), setup, APPROVED, cal[setup])
    tmp = f"cubes/_chk_{name}.png"
    cube = f"cubes/MelissaVazquez_v1_C_ct30_{setup}.cube".replace("\\", "/")
    subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", f"format=gbrp16le,lut3d=file='{cube}':interp=tetrahedral,format=rgb48le", tmp], check=True)
    got = load(tmp)
    d = np.abs(got - ref) * 255
    print(f"{name}: mean |diff| {d.mean():.2f}/255, p99 {np.percentile(d, 99):.2f}/255, max {d.max():.1f}/255")
    os.remove(tmp)
