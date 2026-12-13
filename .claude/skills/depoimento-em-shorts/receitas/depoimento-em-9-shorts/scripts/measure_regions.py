"""Skin / neutral / wardrobe measurements on synced A|B frames (full-res PNG, full-range RGB from the Rec.709 source).
Boxes are (x0, x1, y0, y1) in 3840x2160 pixels, read off grid/*.jpg. Skin = YCrCb mask inside the face box."""
import numpy as np, cv2, json, sys

BOX = {
 "T02_70": {
  "A": dict(R=(1692, 2040, 400, 792), Bi=(2760, 3024, 440, 792), couch=[(3216, 3792, 800, 960), (400, 1150, 1700, 2030)],
            shirt=(2040, 2280, 1080, 1320), blouse=(2640, 2880, 1152, 1440)),
  "B": dict(R=(1536, 2016, 440, 888), Bi=(2784, 3024, 480, 936), couch=[(2064, 2400, 870, 1000), (240, 960, 1850, 2110)],
            shirt=(1920, 2280, 1320, 1680), blouse=(2640, 3120, 1560, 2040))},
 "T05_280": {
  "A": dict(R=(1776, 2112, 420, 792), Bi=(2856, 3192, 470, 816), couch=[(3504, 3792, 820, 1000), (432, 1150, 1700, 2030)],
            shirt=(1500, 1800, 1100, 1350), blouse=(2700, 3000, 1150, 1450)),
  "B": dict(R=(1512, 2016, 440, 960), Bi=(2664, 3048, 470, 912), couch=[(2064, 2640, 915, 1050), (0, 960, 1900, 2150)],
            shirt=(1500, 1900, 1300, 1650), blouse=(2700, 3200, 1500, 2000))},
 "T09_40": {
  "A": dict(R=(1848, 2208, 400, 768), Bi=(2712, 2952, 490, 864), couch=[(3312, 3792, 915, 1100), (432, 1200, 1700, 2030)],
            shirt=(2000, 2300, 1000, 1300), blouse=(2500, 2750, 1250, 1600)),
  "B": dict(R=(1752, 2256, 380, 888), Bi=(2664, 2832, 610, 1000), couch=[(0, 700, 1700, 1980)],
            shirt=(1700, 2100, 1250, 1600), blouse=(2500, 3000, 1600, 2000))},
}

def lin(x):   # inverse Rec.709 OETF (camera-referred)
    return np.where(x < 0.081, x / 4.5, ((x + 0.099) / 1.099) ** (1 / 0.45))

def load(p):
    return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0

def skin_mask(crop):
    ycc = cv2.cvtColor((crop * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    Y, Cr, Cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    return (Cr > 135) & (Cr < 180) & (Cb > 80) & (Cb < 130) & (Y > 70) & (Y < 235)

def stats(px):
    m = px.mean(0); L = lin(px).mean(0)
    luma = 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]
    hsv = cv2.cvtColor(m.reshape(1, 1, 3).astype(np.float32), cv2.COLOR_RGB2HSV)[0, 0]
    return dict(rgb=[round(float(v), 4) for v in m], lin=[round(float(v), 5) for v in L], luma=round(float(luma), 4),
                rg=round(float(m[0] / m[1]), 3), bg=round(float(m[2] / m[1]), 3), hue=round(float(hsv[0]), 1), sat=round(float(hsv[1]), 3), n=int(len(px)))

def measure(frame_a, frame_b, key):
    out = {}
    for cam, f in (("A", frame_a), ("B", frame_b)):
        im = load(f); out[cam] = {}
        for k, b in BOX[key][cam].items():
            boxes = b if isinstance(b, list) else [b]
            px = []
            for (x0, x1, y0, y1) in boxes:
                c = im[y0:y1, x0:x1]
                if k in ("R", "Bi"):
                    c = c[skin_mask(c)]
                else:
                    c = c.reshape(-1, 3)
                px.append(c)
            out[cam][k] = stats(np.concatenate(px))
    return out

if __name__ == "__main__":
    res = {}
    for key in BOX:
        res[key] = measure(f"src/{key}_A.png", f"src/{key}_B.png", key)
    json.dump(res, open("measure_src.json", "w"), indent=1)
    for key, d in res.items():
        print(f"== {key}")
        for k in ["R", "Bi", "couch", "shirt", "blouse"]:
            a, b = d["A"][k], d["B"][k]
            print(f"  {k:6s} A luma {a['luma']:.3f} R/G {a['rg']:.3f} B/G {a['bg']:.3f} hue {a['hue']:5.1f} sat {a['sat']:.2f} n={a['n']:7d} | "
                  f"B luma {b['luma']:.3f} R/G {b['rg']:.3f} B/G {b['bg']:.3f} hue {b['hue']:5.1f} sat {b['sat']:.2f} n={b['n']:7d} | B/A luma {b['luma']/a['luma']:.3f}")
