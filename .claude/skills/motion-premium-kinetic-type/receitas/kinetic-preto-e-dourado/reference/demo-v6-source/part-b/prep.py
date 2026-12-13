# Caixa do alfa dos quadros das sequências Blender usadas na part-b + palavras -> work/_prep.jsx
# var SB = {"logo_claude/60": [x0,y0,x1,y1,w,h], ...}; var AVAIL = {...}; var WORDS = [...]
import glob
import json
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
A = os.path.join(ROOT, "assets", "3d")
WANT = {"logo_claude": [60], "logo_grok": [60], "iphone": [1, 15, 30, 45, 60], "glass": [10, 20, 30, 44]}
SB, AVAIL = {}, {}
for name in ["logo_claude", "logo_grok", "iphone", "glass", "orb", "device"]:
    fs = sorted(glob.glob(os.path.join(A, name, name + "_[0-9][0-9][0-9][0-9].png")))
    AVAIL[name] = len(fs)
    for f in WANT.get(name, []):
        im = Image.open(os.path.join(A, name, "%s_%04d.png" % (name, f)))
        x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
        SB["%s/%d" % (name, f)] = [x0, y0, x1, y1, im.width, im.height]
words = json.load(open(os.path.join(ROOT, "words_timeline_v3.json")))
print("var SB = " + json.dumps(SB) + ";")
print("var AVAIL = " + json.dumps(AVAIL) + ";")
print("var WORDS = " + json.dumps(words, ensure_ascii=False) + ";")
