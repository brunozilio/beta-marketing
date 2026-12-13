"""Final pass on POLIDOS: write BT.709 colour tags into the HEVC VUI (stream copy) and check every file:
frames = EDL, audio length = video length, tags, loudness."""
import json, re, subprocess
from pathlib import Path
from spec import SHORTS, THEMES

ROOT = Path(__file__).resolve().parent.parent   # <projeto> (scripts em <projeto>/_EDIT)
edl = {r["n"]: r for r in json.load(open("edl.json", encoding="utf-8"))}
BSF = "hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0"

def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,nb_frames,duration,color_primaries,color_transfer,color_space,color_range,bit_rate",
                        "-of", "json", str(p)], capture_output=True, text=True).stdout
    return json.loads(o)["streams"]

tot = 0
for s in SHORTS:
    n = s["n"]; r = edl[n]
    f = ROOT / "POLIDOS" / THEMES[s["theme"]] / f"{n:02d}_{r['name']}.mp4"
    v = probe(f)[0]
    if v.get("color_primaries") != "bt709" or v.get("color_transfer") != "bt709":
        tmp = f.with_name(f.stem + ".tmp.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-map", "0", "-c", "copy", "-bsf:v", BSF,
                        "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(f)
    st = probe(f)
    v = [x for x in st if x["codec_type"] == "video"][0]; a = [x for x in st if x["codec_type"] == "audio"][0]
    lu = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    summ = lu[lu.rfind("Summary:"):]
    I = re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1); TP = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1)
    ok = int(v["nb_frames"]) == r["frames"] and abs(float(v["duration"]) - float(a["duration"])) < 0.025
    tot += float(v["duration"])
    print(f"{n:02d} {r['name']:34s} {int(v['nb_frames']):5d} q {float(v['duration']):6.2f}s  audio {float(a['duration']):6.2f}s  "
          f"{int(v['bit_rate'])/1e6:5.1f} Mbps  {v['color_primaries']}/{v['color_transfer']}/{v['color_space']}/{v['color_range']}  "
          f"{I} LUFS {TP} dBTP  {f.stat().st_size/1e6:6.0f} MB  {'OK' if ok else 'CHECK'}")
print(f"total {tot/60:.1f} min")
