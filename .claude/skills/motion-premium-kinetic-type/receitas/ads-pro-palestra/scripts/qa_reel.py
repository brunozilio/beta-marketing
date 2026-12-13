"""QA of a finished reel before it goes to review: format, loudness, black frames and a re-transcription compared with
the words the reel should say. Usage: qa_reel.py <reel.mp4> <work>/<tag> [--whisper-python PY]. Prints every check and
"QA OK" or "QA FAIL". The re-transcription uses faster-whisper on the CPU (int8)."""
import json
import re
import subprocess
import sys
from pathlib import Path

FF = "ffmpeg"
REEL, D = Path(sys.argv[1]), Path(sys.argv[2])
fails = []

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

p = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
                    "-of", "json", str(REEL)]).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video")
a = [s for s in p["streams"] if s["codec_type"] == "audio"]
print(f"video {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} | audio {len(a)} | {float(p['format']['duration']):.2f} s")
if (v["width"], v["height"]) != (1080, 1920):
    fails.append("not 1080x1920")
if not a:
    fails.append("no audio")

e = run([FF, "-hide_banner", "-nostats", "-i", str(REEL), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
print(f"loudness {lufs} LUFS, true peak {peak} dBFS")
if abs(lufs + 14) > 1.0:
    fails.append(f"loudness {lufs}")
if peak > -1.0:
    fails.append(f"peak {peak}")

b = run([FF, "-hide_banner", "-i", str(REEL), "-vf", "blackdetect=d=0.12:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
blacks = re.findall(r"black_start:([\d.]+)", b)
print("black frames:", blacks or "none")
if blacks:
    fails.append("black frames at " + ",".join(blacks))

try:
    import numpy as np
    from faster_whisper import WhisperModel
    aud = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(REEL), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                       capture_output=True).stdout, dtype=np.float32)
    segs, _ = WhisperModel("large-v3", device="cpu", compute_type="int8").transcribe(aud, vad_filter=False)
    said = " ".join(s.text for s in segs)
    norm = lambda s: re.findall(r"[a-z0-9']+", s.lower())
    heard = norm(said)
    print("re-transcription:", said.strip())
    words = json.loads((D / "words.json").read_text()) if (D / "words.json").exists() else []
    if words:
        want = norm(" ".join(w["w"] for w in words))
        missing = [w for w in want if w not in heard]
        print(f"expected words {len(want)}, missing {len(missing)}: {missing[:20]}")
        # Whisper also mishears ("gosh" -> "God"): a few misses are checked by ear and on the waveform, many are a cut error.
        if len(missing) > max(2, 0.1 * len(want)):
            fails.append("words missing (cut error until the waveform proves otherwise): " + " ".join(missing[:10]))
        elif missing:
            print("CHECK on the waveform and by ear before review:", " ".join(missing))
except Exception as ex:  # noqa: BLE001
    fails.append(f"re-transcription not run: {ex}")

print("QA OK" if not fails else "QA FAIL: " + " | ".join(fails))
sys.exit(1 if fails else 0)
