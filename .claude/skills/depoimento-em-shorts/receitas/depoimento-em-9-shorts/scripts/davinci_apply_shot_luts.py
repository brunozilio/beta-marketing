# Runs INSIDE Resolve (run_script_unsafe):  EDIT = r"...\_EDIT"; ONLY = [1, 2, 3]; exec(open(<this>).read())
# Per-shot LUTs from grade/shot_trims.json: V1 items (sorted by start) are the cuts.json segs 1:1; V2 items are the segs
# that have an other angle, in order. Sets `result` with per-timeline counts and a GetLUT read-back check.
import json, os, sys
T = json.load(open(os.path.join(EDIT, "grade", "shot_trims.json")))
VER = globals().get("VER", "v1")
# subpasta de LUTs do projeto dentro da pasta de LUTs do Resolve; LUT_SUBDIR sobrepõe
LUTDIR = os.path.join(os.environ.get("RESOLVE_LUT_DIR") or {
    "win32": r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT",
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"}.get(sys.platform, "/opt/resolve/LUT"),
                      os.environ.get("LUT_SUBDIR", "SEP"))
def lut_name(cam, t):
    return f"RicksonAmorim_{VER}_{cam}_{'p' if t >= 0 else 'm'}{abs(round(t * 10)):02d}.cube"
p = resolve.GetProjectManager().GetCurrentProject()
p.RefreshLUTList()
tls = {p.GetTimelineByIndex(i).GetName(): p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1)}
ONLY = globals().get("ONLY") or list(range(1, 13))
report = {}
for name, d in T.items():
    if int(name[:2]) not in ONLY:
        continue
    tl = tls[name]
    ok = 0; bad = []
    for track, key in ((1, "v1"), (2, "v2")):
        items = sorted(tl.GetItemListInTrack("video", track), key=lambda i: i.GetStart())
        ks = sorted(d[key], key=int)
        if len(items) != len(ks):
            bad.append(f"{key}: {len(items)} items vs {len(ks)} trims"); continue
        for it, k in zip(items, ks):
            r = d[key][k]
            path = os.path.join(LUTDIR, lut_name(r["cam"], r["trim"]))
            g = it.GetNodeGraph()
            if g.SetLUT(1, path) and os.path.basename(g.GetLUT(1) or "").lower() == lut_name(r["cam"], r["trim"]).lower():
                ok += 1
            else:
                bad.append(f"{key}#{k} {g.GetLUT(1)}")
    report[name] = dict(ok=ok, bad=bad[:5])
resolve.GetProjectManager().SaveProject()
result = report
