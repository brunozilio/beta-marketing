"""Render the polished shorts: frame-exact segments (approved look baked per setup) -> concat (stream copy) -> + dialogue.
Output: <root>/POLIDOS/<theme>/<NN>_<name>.mp4  (2160x3840 HEVC Main10 por VideoToolbox/NVENC/libx265, BT.709, AAC 320k)."""
import json, os, subprocess, sys, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from spec import SHORTS, THEMES, SETUP

ROOT = Path(__file__).resolve().parent.parent   # <projeto> (scripts em <projeto>/_EDIT)
SRC = ROOT / os.environ.get("AZUL_BRUTOS", "Brutos")   # AZUL_BRUTOS sobrepõe
OUT = ROOT / "POLIDOS"
TMP = ROOT / "_EDIT" / "render_tmp"
CUBES = ROOT / "_EDIT" / "grade" / "cubes"
FR = 1001 / 24000
edl = {r["n"]: r for r in json.load(open("edl.json", encoding="utf-8"))}
spec = {s["n"]: s for s in SHORTS}
if sys.platform == "darwin":                                  # VideoToolbox no Mac, NVENC com NVIDIA, libx265 no resto
    _V = ["-c:v", "hevc_videotoolbox", "-b:v", "80M", "-profile:v", "main10"]
elif shutil.which("nvidia-smi"):
    _V = ["-c:v", "hevc_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "16", "-b:v", "0",
          "-maxrate", "150M", "-bufsize", "300M", "-profile:v", "main10"]
else:
    _V = ["-c:v", "libx265", "-crf", "16", "-preset", "slow", "-profile:v", "main10"]
ENC = [*_V, "-g", "48",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]

def seg(job):
    src, f0, f1, cube, out = job
    if out.exists() and out.stat().st_size > 0: return out
    vf = (f"scale=in_color_matrix=bt709:in_range=pc:out_range=pc,format=gbrp16le,"
          f"lut3d=file='{Path(os.path.relpath(cube)).as_posix()}':interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=p010le")
    tmp = out.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{(f0 - 0.5) * FR:.6f}", "-i", str(src),
                    "-frames:v", str(f1 - f0), "-an", "-vf", vf, *ENC, str(tmp)], check=True)
    tmp.replace(out)
    return out

def frames_of(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True).stdout.strip()
    return int(o)

def render(n):
    r, s = edl[n], spec[n]
    tag = f"{n:02d}_{r['name']}"
    src = SRC / f"{r['clip']}.MP4"
    cube = CUBES / f"MelissaVazquez_v1_C_ct30_{SETUP[r['clip']]}.cube"
    d = TMP / tag; d.mkdir(parents=True, exist_ok=True)
    jobs = [(src, iv["f0"], iv["f1"], cube, d / f"seg_{k:02d}_{iv['f0']}_{iv['f1']}.mp4") for k, iv in enumerate(r["intervals"])]
    with ThreadPoolExecutor(3) as ex:
        segs = list(ex.map(seg, jobs))
    for (src_, f0, f1, _, _), p in zip(jobs, segs):
        assert frames_of(p) == f1 - f0, (p, frames_of(p), f1 - f0)
    lst = d / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
    video = d / "video.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)], check=True)
    dest = OUT / THEMES[s["theme"]] / f"{tag}.mp4"
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-i", f"audio/{tag}.wav",
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-bsf:v", "hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
                    "-metadata", f"title={r['name'].replace('_', ' ')}", "-movflags", "+faststart", str(dest)], check=True)
    nf = frames_of(dest)
    assert nf == r["frames"], (dest, nf, r["frames"])
    print(f"{tag}: {nf} frames ({nf * FR:.2f}s) -> {dest.relative_to(ROOT)}", flush=True)
    return dest

if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:]] or sorted(edl)
    for n in only:
        render(n)
