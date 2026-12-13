# Generates work/_prep.jsx from spec.json: SKILL path, PART/FPS, SB (alpha bboxes of the Blender sequences used), AVAIL, WORDS.
# usage: python3 <skill>/engine/prep.py spec.json > work/_prep.jsx
import glob, json, os, sys
from PIL import Image
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
spec = json.load(open(sys.argv[1]))
roots = [os.path.join(SKILL, "assets", "3d")] + spec.get("asset_dirs", [])
SB, AVAIL, SEQDIR = {}, {}, {}
for name, frames in spec.get("sequences", {"glass": [10, 20, 30, 44]}).items():
    for r in roots:
        fs = sorted(glob.glob(os.path.join(r, name, name + "_[0-9][0-9][0-9][0-9].png")))
        if fs: break
    AVAIL[name] = len(fs); SEQDIR[name] = r.replace("\\", "/")
    for f in frames:
        im = Image.open(os.path.join(r, name, "%s_%04d.png" % (name, f)))
        x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
        SB["%s/%d" % (name, f)] = [x0, y0, x1, y1, im.width, im.height]
words = json.load(open(spec["words"])) if spec.get("words") else []
print("var SKILL = %s;" % json.dumps(SKILL))
print("var SPEC_FPS = %d;" % spec.get("fps", 30))
print("var PART = %s;" % spec["duration"])
print("var SB = " + json.dumps(SB) + ";")
print("var AVAIL = " + json.dumps(AVAIL) + ";")
print("var SEQDIR = " + json.dumps(SEQDIR) + ";")
print("var WORDS = " + json.dumps(words, ensure_ascii=False) + ";")
