"""Outside finish for what Resolve can't script (no API to add ResolveFX or power windows): glow/Pro-Mist + film grain with
ffmpeg, optional masked corrections, and optionally the audio delivery (high-pass + two-pass loudnorm). Reads project.json "finish":
  glow_knee, glow_sigma, glow_screen, mist_sigma, mist_screen, grain_c0s  (video)
  hal_knee, hal_rgb, hal_sigma, hal_screen  (optional halation, Rickson Amorim: "0/0 0.62/0 0.95/1 1/1", [1, .3, .05], 8, 0.30)
  masks: {"cube": "grade/<x>.cube", "who": "Don", "cam": "B", "dir": "grade/masks"}  (optional; relative to _EDIT, no drive
         letter -- ffmpeg filter syntax). On every <who> <cam> shot (frame-exact from cuts.json) the cube is mixed in with
         <dir>/<take>_<cam>.png as the weight (white = full), before the glow. Shannon Hay: Don's window on CAM B.
  audio: {"highpass_hz": 70, "loudnorm": {"I": -16, "TP": -1.5, "LRA": 11}}  (optional; without it the audio is only encoded)
and turns the masters that davinci_render.py wrote with OUT=<_EDIT>/render_base, FMT=("mov", "ProRes422HQ") into the
exports (<root>/EXPORTS 16x9/NN_<timeline>.mp4). Video: H.264 ~20 Mbps (VideoToolbox on macOS, NVENC with an NVIDIA GPU, else libx264 CRF 16), BT.709 tags. Audio: AAC 320k 48 kHz.
python finish.py [NN ...]  (cwd = _EDIT)"""
import json, subprocess, sys, os, glob, re, shutil
from concurrent.futures import ThreadPoolExecutor
from proj import P, ROOT, EDIT

F = P["finish"]
if sys.platform == "darwin":
    VENC = ["-c:v", "h264_videotoolbox", "-b:v", "20M"]
elif shutil.which("nvidia-smi"):
    VENC = ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "20M", "-maxrate", "30M", "-bufsize", "40M"]
else:
    VENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16"]
HAL = "hal_screen" in F   # optional halation: luma highlights tinted red-orange, small blur, screen (Rickson Amorim)
_hr, _hg, _hb = F.get("hal_rgb", (1.0, 0.3, 0.05))
GLOW = (f"[base]split={4 if HAL else 3}[a][b][c]" + ("[h];" if HAL else ";") +
        f"[b]curves=all='{F['glow_knee']}',gblur=sigma={F['glow_sigma']}[g];"
        f"[c]gblur=sigma={F['mist_sigma']}[d];"
        + (f"[h]colorchannelmixer=rr=0.2126:rg=0.7152:rb=0.0722:gr=0.2126:gg=0.7152:gb=0.0722:br=0.2126:bg=0.7152:bb=0.0722,"
           f"curves=all='{F['hal_knee']}',colorchannelmixer=rr={_hr}:gg={_hg}:bb={_hb},gblur=sigma={F['hal_sigma']}[hl];" if HAL else "")
        + f"[a][d]blend=all_mode=screen:all_opacity={F['mist_screen']}[ad];"
        f"[ad][g]blend=all_mode=screen:all_opacity={F['glow_screen']}" + ("[adg];[adg][hl]blend=all_mode=screen:all_opacity=" + str(F["hal_screen"]) if HAL else "") + ","
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,"
        f"noise=c0s={F['grain_c0s']}:c0f=t,format=yuv420p[v]")
MK = F.get("masks")
CUTS = list(json.load(open(EDIT / "cuts.json", encoding="utf-8")).values()) if MK else None
AU = F.get("audio")
out_dir = ROOT / "EXPORTS 16x9"; out_dir.mkdir(exist_ok=True)
only = sys.argv[1:]

def mask_plan(nn):
    """{take: [(first, last), ...]} inclusive timeline frame ranges of MK's person/camera shots in short nn"""
    if not MK:
        return {}
    plan = {}
    for g in CUTS[int(nn) - 1]["segs"]:
        if g["who"] == MK["who"] and g["cam"] == MK["cam"]:
            plan.setdefault(g["take"], []).append((g["rec"], g["rec"] + g["zf1"] - g["zf0"] - 1))
    return plan

def video_graph(nn):
    """extra inputs + filter graph: [0:v] -> (masked cube on the planned frames) -> glow/mist/grain -> [v]"""
    head = "[0:v]scale=in_color_matrix=bt709:in_range=tv,format=gbrp"
    plan = mask_plan(nn)
    if not plan:
        return [], head + "[base];" + GLOW
    k = len(plan); inputs = []
    g = (head + f",split=2[s0][pp];[pp]lut3d=file='{MK['cube']}':interp=tetrahedral" + (f",split={k}" if k > 1 else "")
         + "".join(f"[pl{i}]" for i in range(k)) + ";")
    for i, (take, ranges) in enumerate(sorted(plan.items())):
        dur = CUTS[int(nn) - 1]["total_frames"] * 1001 / 24000 + 1   # finite still; the output is cut at total_frames
        inputs += ["-loop", "1", "-framerate", "24000/1001", "-t", f"{dur:.3f}", "-i", f"{MK['dir']}/{take}_{MK['cam']}.png"]
        en = "+".join(f"between(n,{a},{b})" for a, b in ranges)
        g += f"[{i + 1}:v]format=gbrp[m{i}];[s{i}][pl{i}][m{i}]maskedmerge=enable='{en}'[s{i + 1}];"
    return inputs, g + f"[s{k}]null[base];" + GLOW

def audio_filter(src):
    """high-pass + loudnorm measured on this master first, then applied linearly (falls back to dynamic if the peaks need it)"""
    if not AU:
        return None
    hp = f"highpass=f={AU['highpass_hz']}," if AU.get("highpass_hz") else ""
    if AU.get("fade_in_ms"):   # a hook cut in a vowel dip starts mid-voice: no click at 0
        hp = f"afade=t=in:st=0:d={AU['fade_in_ms'] / 1000:.3f}," + hp
    L = AU["loudnorm"]; base = f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", hp + base + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r, re.S).group(0))
    return (hp + base + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")

def run(src):
    name = os.path.basename(src)
    if only and name[:2] not in only:
        return None
    dst = out_dir / (os.path.splitext(name)[0] + ".mp4")
    af = audio_filter(src)
    audio = (["-af", af] if af else []) + ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"]
    extra, graph = video_graph(name[:2])
    cap = ["-frames:v", str(CUTS[int(name[:2]) - 1]["total_frames"])] if extra else []   # looped mask stills outlive the master
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, *extra, "-filter_complex", graph, "-map", "[v]", "-map", "0:a", *cap,
           *VENC, "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-color_range", "tv", *audio, "-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return name

if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        for n in ex.map(run, sorted(glob.glob(str(EDIT / "render_base" / "*.mov")) or glob.glob(str(EDIT / "render_base" / "*.mp4")))):
            if n: print("ok", n, flush=True)
