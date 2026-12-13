# Runs INSIDE DaVinci Resolve via the MCP tool `run_script_unsafe`:
#   EDIT = r"<project>\_EDIT"; exec(open(r"<skill>\scripts\davinci_build.py", encoding="utf-8").read())
# Creates the project if needed (NEW_PROJECT=True), imports media into bins, (re)builds the 9 timelines from cuts.json,
# applies the gallery DRX grade to every V1/V2 clip if project.json has "grade_drx". Sets `result`.
# The MCP call times out at 60 s (the script keeps running, but you lose the report): build in batches with
#   ONLY = [1, 2, 3]   (short numbers) set before exec, then [4, 5, 6], then [7, 8, 9].
import json, os, re
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8"))
FOOT = os.path.join(P["root"], P.get("footage", "Footage"))
FPS = 24000 / 1001
def cid(p):   # same rule as proj.cid: "clip_ids": "folder" -> <ParentFolder>_<stem> (people's cameras reuse C0001..)
    p = p.replace("\\", "/"); stem = os.path.splitext(os.path.basename(p))[0]
    return re.sub(r"[^A-Za-z0-9]", "", os.path.basename(os.path.dirname(p))) + "_" + stem if P.get("clip_ids") == "folder" else stem
L = lambda x: x if isinstance(x, list) else [x]   # "A"/"B" may be one path or a list
pm = resolve.GetProjectManager()
name = P["client"] + " - Shorts 16x9"
p = pm.GetCurrentProject()
if globals().get("NEW_PROJECT") and (p is None or p.GetName() != name):
    pm.SaveProject()
    p = pm.CreateProject(name) or pm.LoadProject(name)
    for k, v in [("timelineFrameRate", "23.976"), ("timelineResolutionWidth", "1920"), ("timelineResolutionHeight", "1080")]:
        p.SetSetting(k, v)
assert p.GetName() == name, f"open project is {p.GetName()!r}, expected {name!r}"
mp = p.GetMediaPool(); root = mp.GetRootFolder()
sub = {f.GetName(): f for f in root.GetSubFolderList()}
for b in ["Cam A", "Cam B", "Audio", "Timelines"]:
    if b not in sub: sub[b] = mp.AddSubFolder(root, b)
T = P["takes"]
want = {"Cam A": {a for v in T.values() for a in L(v["A"])}, "Cam B": {b for v in T.values() for b in L(v["B"])}}
cams = want["Cam A"] | want["Cam B"]
want["Audio"] = {v["master"] for v in T.values() if v["master"] not in cams}
for b, paths in want.items():
    have = {c.GetClipProperty("File Path").replace("/", "\\").lower() for c in sub[b].GetClipList()}
    new = [os.path.join(FOOT, x) for x in sorted(paths) if os.path.join(FOOT, x).replace("/", "\\").lower() not in have]
    if new:
        mp.SetCurrentFolder(sub[b]); mp.ImportMedia(new)
items = {}
for b in ["Cam A", "Cam B", "Audio"]:
    for c in sub[b].GetClipList():
        items[(b, cid(c.GetClipProperty("File Path")))] = c   # by path: the clip name has no folder
def cam_item(cam, f): return items[("Cam " + cam, f)]
bypath = {}
for b in ["Cam A", "Cam B", "Audio"]:
    for c in sub[b].GetClipList():
        bypath[c.GetClipProperty("File Path").replace("/", "\\").lower()] = c
def master_item(t):   # by full path: recorder files often share names across people (ZOOM0001_TrLR.WAV)
    return bypath[os.path.join(FOOT, T[t]["master"]).replace("/", "\\").lower()]
sync = json.load(open(os.path.join(EDIT, "sync.json")))
cuts = json.load(open(os.path.join(EDIT, "cuts.json"), encoding="utf-8"))
def other_angle(g):
    wantc = "B" if g["cam"] == "A" else "A"
    opts = [(wantc, cid(x)) for x in L(T[g["take"]][wantc])]
    for c, f in opts:
        s = sync[g["take"]][c + "_" + f]
        off = int(round(s["zoom_minus_cam_sec"] * FPS)); ln = int(s["cam_len"] * FPS)
        cf0 = g["zf0"] - off; cf1 = g["zf1"] - off
        if cf0 >= 1 and cf1 <= ln - 1: return c, f, cf0, cf1
COLOR = P.get("colors", {})
GAIN = P.get("audio_gain_db", {})   # dB per person (the beat's "who") on every A1 item
DRX = P.get("grade_drx")
LUT = P.get("grade_lut")   # no gallery preset + log footage: a LUT in Resolve's LUT dir on node 1; one path, or {"A": .., "B": ..} per camera
if LUT and not DRX: p.RefreshLUTList()
DSQ = P.get("desqueeze")   # anamorphic lenses (e.g. 1.3333): stretch every video item horizontally, 16:9 fill (sides cropped)
# a person filmed with ONE camera (e.g. one interviewee's CAM B never arrived): list the same file as "A" and "B" and set
# "punch": {"<who>": {"zoom": 1.5, "pan": px, "tilt": px}}. Their "Cam B" items become a punch-in (zoom on top of the
# desqueeze, Pan/Tilt in timeline pixels), so every cut still changes framing. Resolve: +Pan moves the image right, +Tilt up.
PUNCH = P.get("punch", {})
CAM_B_IDS = {c.GetMediaId() for c in sub["Cam B"].GetClipList()}
CAM_A_PATHS = {os.path.join(FOOT, a).replace("/", "\\").lower() for v in T.values() for a in L(v["A"])}
WHO_CAM = {os.path.join(FOOT, f).replace("/", "\\").lower(): (v["who"], c) for v in T.values() for c in "AB" for f in L(v[c])}
def lut_for(it):
    """grade_lut: one path | {"A": .., "B": ..} per camera | {"<who>": {"A": .., "B": ..}} per person and camera"""
    if not isinstance(LUT, dict): return LUT
    path = it.GetMediaPoolItem().GetClipProperty("File Path").replace("/", "\\").lower()
    who, cam = WHO_CAM.get(path, (None, "A" if path in CAM_A_PATHS else "B"))
    return (LUT[who] if who in LUT else LUT)[cam]
olds = [p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1)]
ONLY = globals().get("ONLY") or list(range(1, len(cuts) + 1))
olds = [t for t in olds if t and t.GetName()[:2].isdigit() and int(t.GetName()[:2]) in ONLY]
if olds: mp.DeleteTimelines(olds)
mp.SetCurrentFolder(sub["Timelines"])
report = {}
for idx, (nm, s) in enumerate(cuts.items(), 1):
    if idx not in ONLY: continue
    tlname = f"{idx:02d}_{nm}"
    tl = mp.CreateEmptyTimeline(tlname); p.SetCurrentTimeline(tl); tl.AddTrack("video")
    st = tl.GetStartFrame(); infos = []; meta = []
    for g in s["segs"]:
        infos.append({"mediaPoolItem": cam_item(g["cam"], g["cam_file"]), "startFrame": g["cf0"], "endFrame": g["cf1"], "mediaType": 1, "trackIndex": 1, "recordFrame": st + g["rec"]}); meta.append(("v1", g))
        oa = other_angle(g)
        if oa:
            infos.append({"mediaPoolItem": cam_item(oa[0], oa[1]), "startFrame": oa[2], "endFrame": oa[3], "mediaType": 1, "trackIndex": 2, "recordFrame": st + g["rec"]}); meta.append(("v2", g))
        ap = g.get("a1_patch")   # director pickup laid over a mumbled word: A1 = before | pickup | after, picture untouched
        parts = [(g["zf0"], ap["dst_f0"], "a1"), (ap["src_f0"], ap["src_f1"], "a1patch"), (ap["dst_f1"], g["zf1"], "a1")] if ap else [(g["zf0"], g["zf1"], "a1")]
        off = 0
        for s0, s1, tag in parts:
            infos.append({"mediaPoolItem": master_item(g["take"]), "startFrame": s0, "endFrame": s1, "mediaType": 2, "trackIndex": 1, "recordFrame": st + g["rec"] + off}); meta.append((tag, g)); off += s1 - s0
    its = mp.AppendToTimeline(infos) or []
    for it, (tr, g) in zip(its, meta):
        if tr == "v1": it.SetClipColor(COLOR.get(g["who"], "Teal"))
        # per-person gain on the master audio ("audio_gain_db": {"Don": -3.7} matches two recorders' levels), plus the patch gain
        gdb = (GAIN.get(g["who"], 0.0) if tr in ("a1", "a1patch") else 0.0) + (g["a1_patch"].get("gain_db", 0.0) if tr == "a1patch" else 0.0)
        if gdb:
            it.SetProperty("AudioVolumeEnabled", True); it.SetProperty("AudioVolume", float(gdb))
    tl.SetTrackEnable("video", 2, False)
    tl.SetTrackName("video", 1, "ANGULO ATIVO"); tl.SetTrackName("video", 2, "ANGULO ALTERNATIVO (off)"); tl.SetTrackName("audio", 1, "AUDIO MASTER")
    lastbeat = None
    for g in s["segs"]:
        if g["beat"] != lastbeat:
            lastbeat = g["beat"]
            tl.AddMarker(g["rec"], "Red" if g["hook"] else "Blue", ("HOOK - " if g["hook"] else "") + g["who"], g["text"][:200], 1)
        if g.get("pause_after"):
            tl.AddMarker(g["rec"] + (g["zf1"] - g["zf0"]) - 1, "Yellow", "PAUSA DRAMATICA", "respiro apos o hook", 1)
    vids = tl.GetItemListInTrack("video", 1) + tl.GetItemListInTrack("video", 2)
    graded = sum(1 for it in vids if (DRX and it.GetNodeGraph().ApplyGradeFromDRX(DRX, 0))
                 or (not DRX and LUT and it.GetNodeGraph().SetLUT(1, lut_for(it))))
    dsq = sum(1 for it in vids if DSQ and it.SetProperty("ZoomGang", False) is not None
              and it.SetProperty("ZoomX", float(DSQ)) and it.SetProperty("ZoomY", 1.0))
    punched = 0
    for it in (vids if PUNCH else []):
        mpi = it.GetMediaPoolItem()
        who = WHO_CAM.get(mpi.GetClipProperty("File Path").replace("/", "\\").lower(), (None, None))[0]
        if who in PUNCH and mpi.GetMediaId() in CAM_B_IDS:
            z = float(PUNCH[who]["zoom"]); it.SetProperty("ZoomGang", False)
            ok = (it.SetProperty("ZoomX", float((DSQ or 1.0) * z)) and it.SetProperty("ZoomY", z)
                  and it.SetProperty("Pan", float(PUNCH[who].get("pan", 0.0))) and it.SetProperty("Tilt", float(PUNCH[who].get("tilt", 0.0))))
            punched += 1 if ok else 0
    for (sn, k, px, *_) in P.get("pan", []):   # reframe one V1 shot after the desqueeze crop: [short, seg index, pan px, why]
        if sn == nm: sorted(tl.GetItemListInTrack("video", 1), key=lambda i: i.GetStart())[k].SetProperty("Pan", float(px))
    v1 = tl.GetItemListInTrack("video", 1); a1 = tl.GetItemListInTrack("audio", 1)
    report[tlname] = dict(all_appended=len(its) == len(infos), length_ok=tl.GetEndFrame() - st == s["total_frames"],
                          v1_a1_locked=all(v.GetStart() in {a.GetStart() for a in a1} and v.GetEnd() in {a.GetEnd() for a in a1} for v in v1)
                          and sum(a.GetDuration() for a in a1) == sum(v.GetDuration() for v in v1),
                          graded=f"{graded}/{len(vids)}", desqueezed=f"{dsq}/{len(vids)}" if DSQ else "n/a",
                          punched=punched if PUNCH else "n/a")
pm.SaveProject()
result = report
