"""QA of the exports (cwd = _EDIT):  python qa/qa.py [NN ...]
 - specs (ffprobe), loudness (ebur128 integrated / LRA / true peak)
 - per shot: the export's mid frame vs the grade RECIPE on the source frame (grade/opts.py look + exposure, the same
   desqueeze / Entrevistada punch-in framing, the finish replica). Grain is random, so the main number is the mean abs diff of
   8x8 block averages (/255); the full-pixel mean is printed too.
 - a 3x3 grid of the frame at 1.5 s of each export (qa/grid_1s5.jpg)"""
import json, os, re, subprocess, sys
import numpy as np, cv2
EDIT = os.getcwd(); sys.path.insert(0, os.path.join(EDIT, "grade"))
import looks as K, opts as O, stills as ST
FPS = 24000 / 1001
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8")); ROOT = P["root"]
cuts = json.load(open(os.path.join(EDIT, "cuts.json"), encoding="utf-8"))
expo = json.load(open(os.path.join(EDIT, "grade", "opts_expo.json")))["1_sep_v2"]
EXP = os.path.join(ROOT, "EXPORTS 16x9"); OUT = os.path.join(EDIT, "qa"); os.makedirs(OUT, exist_ok=True)
PUNCH = P.get("punch", {})

def grab(path, t, rng):
    tmp = os.path.join(OUT, "_g.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.4f}", "-i", path, "-frames:v", "1", "-vf",
                    f"scale=in_color_matrix=bt709:in_range={rng}:out_range=pc,format=rgb48le", tmp], check=True)
    return cv2.imread(tmp, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64) / 65535

def recipe_frame(g):
    """the source frame of segment g through the recipe, framed like the timeline (1920x1080 RGB 0..1)"""
    v = P["takes"][g["take"]]; who = g["who"]
    f = v["A"] if g["cam"] == "A" else v["B"][0]
    single = f == v["A"] and g["cam"] == "B"
    mid = (g["cf0"] + g["cf1"]) // 2
    im = grab(os.path.join(ROOT, f), (mid - 0.1) / FPS, "tv")
    if f.lower().endswith(".mp4") and "For Translation" in f:          # Entrevistada's Premiere export: P_full -> recipe P
        im = np.clip((1023.0 * im - 64.0) / 876.0, 0, 1)
    gcam = "A" if single else g["cam"]
    O.WHO_NOW[0] = who
    D = np.clip(O.look_v2(im, gcam, expo[who][gcam]), 0, 1)
    frm, big, x0 = ST.frame_1080(D)
    if single and who in PUNCH:
        z = PUNCH[who]["zoom"]; W = big.shape[1]
        # Resolve: ZoomX/ZoomY about the timeline centre, +Pan right, +Tilt up (timeline pixels)
        w, h = 1920 / z, 1080 / z
        cx = W / 2 - PUNCH[who]["pan"] / z; cy = 540 + PUNCH[who]["tilt"] / z
        xa, ya = int(round(cx - w / 2)), int(round(cy - h / 2))
        frm = cv2.resize(big[ya:ya + int(h), xa:xa + int(w)].astype(np.float32), (1920, 1080), interpolation=cv2.INTER_CUBIC)
    return frm, mid

def finish_replica(D):
    raw = os.path.join(OUT, "_r.png"); fin = os.path.join(OUT, "_rf.png")
    cv2.imwrite(raw, cv2.cvtColor((np.clip(D, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", ST.finish_graph(), "-frames:v", "1", fin], check=True)
    return cv2.cvtColor(cv2.imread(fin), cv2.COLOR_BGR2RGB).astype(np.float64) / 255

def blocks(D, n=8):
    h, w = D.shape[0] // n * n, D.shape[1] // n * n
    return D[:h, :w].reshape(h // n, n, w // n, n, 3).mean((1, 3))

def loud(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], re.findall(r"LRA:\s+([\d.]+) LU", r)[-1], re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]

only = sys.argv[1:]
grid = []
for idx, (name, s) in enumerate(cuts.items(), 1):
    nn = f"{idx:02d}"
    if only and nn not in only: continue
    path = os.path.join(EXP, f"{nn}_{name}.mp4")
    if not os.path.exists(path): print("missing", path); continue
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,color_primaries,color_transfer,color_space",
                                    "-of", "json", path], capture_output=True, text=True).stdout)["streams"]
    vs = next(x for x in pr if x["codec_type"] == "video"); au = next(x for x in pr if x["codec_type"] == "audio")
    I, LRA, TP = loud(path)
    print(f"## {nn} {name}: {vs['codec_name']} {vs['width']}x{vs['height']} {vs['r_frame_rate']} frames {vs['nb_frames']} (cuts {s['total_frames']}) "
          f"{vs.get('color_primaries')}/{vs.get('color_transfer')}/{vs.get('color_space')} | {au['codec_name']} {au['sample_rate']} | {I} LUFS LRA {LRA} TP {TP}", flush=True)
    diffs = []
    for k, g in enumerate(s["segs"]):
        rec_mid = g["rec"] + (g["zf1"] - g["zf0"]) // 2
        ref, mid = recipe_frame(g)
        ref = finish_replica(ref)
        got = grab(path, (rec_mid - 0.1) / FPS, "tv")
        db = np.abs(blocks(got) - blocks(ref)).mean() * 255; dp = np.abs(got - ref).mean() * 255
        diffs.append(db)
        if db > 3.0:
            print(f"   seg{k:02d} {g['take']} {g['cam']} {g['who']}: block diff {db:.2f}/255 (pixel {dp:.2f})  <-- check", flush=True)
    print(f"   recipe x export: block diff mean {np.mean(diffs):.2f}/255, worst {np.max(diffs):.2f} over {len(diffs)} shots", flush=True)
    fr = grab(path, 1.5, "tv"); im = cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"{nn} {name[:28]}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    grid.append(im)
if grid and not only:
    while len(grid) % 3: grid.append(np.zeros_like(grid[0]))
    cv2.imwrite(os.path.join(OUT, "grid_1s5.jpg"), np.vstack([np.hstack(grid[i:i + 3]) for i in range(0, len(grid), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
