# Runs INSIDE DaVinci Resolve via `run_script_unsafe` (colour-only revision, no rebuild):
#   EDIT = r"<project>\_EDIT"; ONLY = [1, 2, 3]; exec(open(r"<skill>\scripts\davinci_apply_lut.py", encoding="utf-8").read())
# Puts project.json "grade_lut" on node 1 of every V1/V2 item of the numbered timelines (looked up by name).
# grade_lut: one path | {"A": .., "B": ..} per camera | {"<who>": {"A": .., "B": ..}} per person and camera.
# Copy each new version of a cube under a NEW file name first (Resolve caches LUTs by name). Sets `result`.
import json, os
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8"))
FOOT = os.path.join(P["root"], P.get("footage", "Footage"))
L = lambda x: x if isinstance(x, list) else [x]
T = P["takes"]; LUT = P["grade_lut"]
CAM_A_PATHS = {os.path.join(FOOT, a).replace("/", "\\").lower() for v in T.values() for a in L(v["A"])}
WHO_CAM = {os.path.join(FOOT, f).replace("/", "\\").lower(): (v["who"], c) for v in T.values() for c in "AB" for f in L(v[c])}
def lut_for(it):
    if not isinstance(LUT, dict): return LUT
    path = it.GetMediaPoolItem().GetClipProperty("File Path").replace("/", "\\").lower()
    who, cam = WHO_CAM.get(path, (None, "A" if path in CAM_A_PATHS else "B"))
    return (LUT[who] if who in LUT else LUT)[cam]
p = resolve.GetProjectManager().GetCurrentProject()
p.RefreshLUTList()
ONLY = globals().get("ONLY") or list(range(1, 100))
tls = {t.GetName(): t for t in (p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1)) if t}
report = {}
for name in sorted(tls):
    if not (name[:2].isdigit() and int(name[:2]) in ONLY): continue
    tl = tls[name]; p.SetCurrentTimeline(tl)
    items = tl.GetItemListInTrack("video", 1) + tl.GetItemListInTrack("video", 2)
    ok = 0; wrong = []
    for it in items:
        want = lut_for(it)
        g = it.GetNodeGraph()
        if g.SetLUT(1, want) and os.path.basename(g.GetLUT(1) or "").lower() == os.path.basename(want).lower():
            ok += 1
        else:
            wrong.append((it.GetName(), g.GetLUT(1)))
    report[name] = dict(lut_ok=f"{ok}/{len(items)}", wrong=wrong[:3])
resolve.GetProjectManager().SaveProject()
result = report
