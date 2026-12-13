# Runs INSIDE DaVinci Resolve via `run_script_unsafe`:
#   EDIT = r"<project>\_EDIT"; exec(open(r"<skill>\scripts\davinci_render.py", encoding="utf-8").read())
# Moves existing exports to _versao_anterior/<name>_<PREV>.mp4 when PREV is set (e.g. PREV = "v1"), then queues and starts
# the 9 renders: MP4 H.264 (NVIDIA) 1920x1080 23.976, AAC 48 kHz, into <root>/EXPORTS 16x9. Poll with GetRenderJobStatus.
# Optional: OUT = r"<dir>" and QUALITY = 60000 (kbps) to render high-bitrate masters for an outside finish (finish.py:
# glow/grain) instead of the final exports; ONLY = [1, 2] to render some timelines.
import json, os, shutil
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8"))
out = globals().get("OUT") or os.path.join(P["root"], "EXPORTS 16x9"); os.makedirs(out, exist_ok=True)
QUALITY = globals().get("QUALITY") or 20000
FMT = globals().get("FMT") or ("mp4", "H264_NVIDIA")   # masters for finish.py: FMT = ("mov", "ProRes422HQ")
ONLY = globals().get("ONLY")
if globals().get("PREV"):
    old = os.path.join(out, "_versao_anterior"); os.makedirs(old, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".mp4"): shutil.move(os.path.join(out, f), os.path.join(old, f[:-4] + "_" + PREV + ".mp4"))
pm = resolve.GetProjectManager(); p = pm.GetCurrentProject()
p.DeleteAllRenderJobs()
p.SetRenderSettings({"ExportVideo": True, "ExportAudio": True})   # an earlier audio-only render can stick: job 1 came out without video
tls = sorted([t for t in (p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1)) if t.GetName()[:2].isdigit()
              and (not ONLY or int(t.GetName()[:2]) in ONLY)], key=lambda t: t.GetName())
jobs = []
for tl in tls:
    p.SetCurrentTimeline(tl)
    p.SetCurrentRenderFormatAndCodec(*FMT)
    rs = {"SelectAllFrames": True, "TargetDir": out, "CustomName": tl.GetName(), "ExportVideo": True, "ExportAudio": True,
          "FormatWidth": 1920, "FormatHeight": 1080, "FrameRate": 23.976, "AudioSampleRate": 48000}
    rs.update({"VideoQuality": QUALITY, "AudioCodec": "aac"} if FMT[0] == "mp4" else {"AudioCodec": "lpcm"})
    p.SetRenderSettings(rs)
    jobs.append(p.AddRenderJob())
pm.SaveProject()
result = {"jobs": len(jobs), "started": p.StartRendering(jobs, isInteractiveMode=False)}
