"""Rastreio do rosto (MediaPipe) em todos os quadros do short polido -> proj/<NN>/faces.json (coords da fonte 4K)"""
import sys, json, os, subprocess, numpy as np, cv2
import base as B

def rastrear(n):
    out_p = os.path.join(B.pasta(n), "faces.json")
    if os.path.exists(out_p): return json.load(open(out_p))
    import mediapipe as mp
    fd = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    w, h = 540, 960
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", B.video(n), "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    faces = []
    i = 0
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        r = fd.process(im)
        if r.detections:
            bb = max(r.detections, key=lambda d: d.score[0]).location_data.relative_bounding_box
            faces.append([i, (bb.xmin + bb.width / 2) * B.SW, (bb.ymin + bb.height / 2) * B.SH, bb.width * B.SW])
        else:
            faces.append([i, None, None, None])
        i += 1
    p.wait()
    d = {"n": i, "faces": faces}
    json.dump(d, open(out_p, "w"))
    miss = sum(1 for f in faces if f[1] is None)
    print(f"#{n:02d}: {i} quadros, rosto em {i - miss}")
    return d

if __name__ == "__main__":
    for a in sys.argv[1:]:
        rastrear(int(a))
