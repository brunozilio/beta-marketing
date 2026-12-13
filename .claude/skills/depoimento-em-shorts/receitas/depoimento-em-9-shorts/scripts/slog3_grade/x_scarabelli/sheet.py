"""qa/sheet.py NN -> qa/sheet_NN.jpg: mid frame of every shot of export NN (frontal/lateral/punch, faces at the edges)"""
import json, os, subprocess, sys
import numpy as np, cv2
FPS = 24000 / 1001
cuts = json.load(open("cuts.json", encoding="utf-8")); P = json.load(open("project.json", encoding="utf-8"))
for nn in sys.argv[1:]:
    name, s = list(cuts.items())[int(nn) - 1]
    path = os.path.join(P["root"], "EXPORTS 16x9", f"{nn}_{name}.mp4")
    tiles = []
    for k, g in enumerate(s["segs"]):
        t = (g["rec"] + (g["zf1"] - g["zf0"]) // 2 - 0.1) / FPS
        tmp = f"qa/_s.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", "scale=480:270", tmp], check=True)
        im = cv2.imread(tmp)
        single = P["takes"][g["take"]]["B"][0] == P["takes"][g["take"]]["A"]
        lab = f"{k:02d} {g['who']} {'PUNCH' if (single and g['cam'] == 'B') else 'CAM ' + g['cam']} {(g['zf1']-g['zf0'])/FPS:.1f}s"
        for col, th in (((0, 0, 0), 4), ((0, 255, 255), 1)):
            cv2.putText(im, lab, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, th, cv2.LINE_AA)
        tiles.append(im)
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(f"qa/sheet_{nn}.jpg", np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("ok", nn, len(s["segs"]))
