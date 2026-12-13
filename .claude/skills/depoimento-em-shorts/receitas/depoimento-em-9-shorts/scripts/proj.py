"""Project config shared by every script. All scripts run with cwd = <project>/_EDIT, which holds project.json."""
import json, os, re
from pathlib import Path

EDIT = Path.cwd()
P = json.load(open(EDIT / "project.json", encoding="utf-8"))
ROOT = Path(P["root"])
FOOTAGE = ROOT / P.get("footage", "Footage")
FPS = 24000 / 1001
# pasta padrão do kit de transcrição/verify (precisa de helpers/); "video_use" no project.json ou VIDEO_USE sobrepõe
VIDEO_USE = P.get("video_use", os.environ.get("VIDEO_USE", str(Path.home() / "video-use")))
TAKES = P["takes"]                                  # T01.. -> {who, A, B:[..], master, front}

def cid(path):
    """clip id = file name without extension (used in cam8k names, sync.json and DaVinci lookups).
    "clip_ids": "folder" prefixes the parent folder (letters/digits only) when two people's cameras reuse the same
    names (Shannon Hay: "Don_Cam A/C0001.MP4" and "Shannon Hay_Cam A/C0001.MP4" -> DonRiceCamA_C0001 / ShannonHayCamA_C0001)"""
    p = str(path).replace("\\", "/"); stem = os.path.splitext(os.path.basename(p))[0]
    if P.get("clip_ids") == "folder":
        return re.sub(r"[^A-Za-z0-9]", "", os.path.basename(os.path.dirname(p))) + "_" + stem
    return stem

def as_list(x):
    """"A" and "B" may be one path or a list (a camera that split a take into several files)"""
    return x if isinstance(x, list) else [x]

CAM = {t: ([cid(a) for a in as_list(v["A"])], [cid(b) for b in as_list(v["B"])]) for t, v in TAKES.items()}
FRONT = {t: v["front"] for t, v in TAKES.items()}   # the camera facing the subject: opens every short and carries it
MASTER = {t: v["master"] for t, v in TAKES.items()}  # master audio (a separate recorder WAV or the cleanest camera)
WHO = {t: v["who"] for t, v in TAKES.items()}

_ov = json.load(open(EDIT / "overrides.json", encoding="utf-8")) if (EDIT / "overrides.json").exists() else {}
START_AT = {(t, round(s0, 2)): v for t, s0, v, *_ in _ov.get("start", [])}   # hand-measured cut points (see SKILL.md)
END_AT = {(t, round(e0, 2)): v for t, e0, v, *_ in _ov.get("end", [])}
# audio-only patch: [take, dst_s, src_s, dur_s, gain_db, why] puts dur_s of the master audio at src_s (a pickup the
# director asked for, same take) over dst_s; the picture stays. build_cuts attaches it to the segment containing dst.
AUDIO_PATCH = _ov.get("audio_patch", [])
