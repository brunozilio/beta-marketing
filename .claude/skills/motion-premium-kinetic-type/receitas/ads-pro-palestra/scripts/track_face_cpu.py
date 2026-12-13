"""Head path of the speaker on the graded plate, on the CPU (no GPU on the server): OpenCV's YuNet face detector on every
other frame, the face nearest the hand points of anno.json (or the previous face) kept, gaps filled, -> track_sam.json
in the same format design3.py reads from SAM 2.1 ({"t": [...], "x": [...], "y": [...]} in 4K plate pixels, the face
centre). Usage: track_face_cpu.py <work>/<tag>   (reads plate_g.mp4 and anno.json there).
Wide shots with tiny heads: the detector may miss them; design3 then falls back to the hand points (as with SAM)."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

D = Path(sys.argv[1])
MODEL = Path(__file__).resolve().parent.parent / "models" / "face_detection_yunet_2023mar.onnx"
STEP = 2            # every other frame
SCALE = 0.5         # detect on a half-size frame (1920x1080): faster, still finds 60 px faces

anno = json.loads((D / "anno.json").read_text()) if (D / "anno.json").exists() else []
cap = cv2.VideoCapture(str(D / "plate_g.mp4"))
fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
det = cv2.FaceDetectorYN.create(str(MODEL), "", (int(W * SCALE), int(H * SCALE)), 0.6, 0.3, 50)

def hint(t):
    if not anno:
        return None
    a = min(anno, key=lambda q: abs(q[0] - t))
    return a[1], a[2]

ts, xs, ys, hs, prev = [], [], [], [], None
i = 0
while True:
    ok = cap.grab()
    if not ok:
        break
    if i % STEP == 0:
        ok, frame = cap.retrieve()
        if not ok:
            break
        t = i / fps
        small = cv2.resize(frame, (int(W * SCALE), int(H * SCALE)), interpolation=cv2.INTER_AREA)
        _, faces = det.detect(small)
        ref = prev if prev else hint(t)
        best = None
        if faces is not None:
            for f in faces:
                cx = (f[0] + f[2] / 2) / SCALE
                cy = (f[1] + f[3] / 2) / SCALE
                # no hand point yet: the biggest face is the speaker
                d = (cx - ref[0]) ** 2 + (cy - ref[1]) ** 2 if ref else -float(f[3])
                if best is None or d < best[0]:
                    best = (d, cx, cy, f[3] / SCALE)
        # a face far from where the speaker was (another person, a poster) is not taken
        if best and (not ref or best[0] ** 0.5 < max(400.0, 2.5 * best[3])):
            prev = (best[1], best[2])
            ts.append(round(t, 4)); xs.append(round(float(best[1]), 1)); ys.append(round(float(best[2]), 1))
            hs.append(round(float(best[3]), 1))
    i += 1

out = {"t": ts, "x": xs, "y": ys, "source": "yunet-cpu", "frames": i, "found": len(ts)}
(D / "track_sam.json").write_text(json.dumps(out))
if not anno and ts:
    # no hand points: one every second from the track (t, x, y, face height), for design3's framing and the checks
    pts = []
    for k in range(0, int(ts[-1]) + 2):
        j = min(range(len(ts)), key=lambda q: abs(ts[q] - k))
        pts.append([round(ts[j], 3), xs[j], ys[j], hs[j]])
    (D / "anno.json").write_text(json.dumps(pts))
    print(f"anno.json written from the track ({len(pts)} points): check one gridded frame per shot")
print(f"frames {i} faces {len(ts)} ({100 * len(ts) / max(1, i // STEP):.0f}% of the looked frames)")
