"""ADS PRO edit - preflight outside After Effects (tools, Python libs, GPU, SAM checkpoint, fonts on disk).
Usage:  python check_requirements.py [path/to/python-with-torch]      Prints a report; changes nothing.
Exit text ends with  SAFE_MODE_RECOMMENDED=yes|no  so the agent can offer the no-paid-plugin build."""
import importlib, os, shutil, subprocess, sys
from pathlib import Path

ok = lambda b: "OK     " if b else "MISSING"
rep, missing = [], []

def line(name, present, note=""):
    rep.append(f"  [{ok(present)}] {name} {note}")
    if not present: missing.append(name)

print("== Tools")
for t in ("ffmpeg", "ffprobe"):
    line(t, shutil.which(t) is not None)

print("== Python libraries (run this script with the Python that has them)")
for m, why in (("numpy", ""), ("cv2", "opencv"), ("faster_whisper", "transcription"), ("torch", "GPU tracking"), ("sam2", "Meta SAM 2.1 head tracking"), ("PIL", "text width in design3.py")):
    try:
        importlib.import_module(m); line(m, True, why)
    except Exception:
        line(m, False, why)
try:
    import torch
    if sys.platform == "darwin":
        line("Apple GPU (MPS)", torch.backends.mps.is_available(), "(SAM runs on MPS; Whisper runs on CPU int8 on the Mac)")
    else:
        line("CUDA GPU", torch.cuda.is_available(), "(Whisper large-v3 + SAM are very slow on CPU)")
except Exception:
    pass

print("== SAM 2.1 checkpoint")
# project root = folder that contains .claude; SAM2_DIR overrides the models folder
_root = next((p for p in Path(__file__).resolve().parents if (p / ".claude").is_dir()), Path.cwd())
sam_dirs = [Path(os.environ["SAM2_DIR"])] if os.environ.get("SAM2_DIR") else [_root / ".claude/skills/edit-falando/modelos", _root / "acervo/modelos"]
cands = [d / "sam2.1_hiera_large.pt" for d in sam_dirs]
found = next((c for c in cands if c.exists()), None)
line("sam2.1_hiera_large.pt", found is not None, f"({found or 'expected in ' + str(sam_dirs[0])}; set SAM2_DIR to change)")

print("== Fonts found on disk (After Effects also checks them itself)")
fontdirs = [Path(os.environ["ACERVO"]) / "fontes" if os.environ.get("ACERVO") else _root / "acervo/fontes",
            Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"), Path("/System/Library/Fonts/Supplemental"),
            Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]
if os.environ.get("LOCALAPPDATA"): fontdirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts")
names = {"Articulat CF ExtraBold": "ArticulatCF-ExtraBold", "Awesome Serif": "AwesomeSerif-BoldExtraTall", "PP Editorial New": "PPEditorialNew", "Plus Jakarta Sans": "PlusJakartaSans", "Helvetica Neue Medium": "HelveticaNeue-Medium"}
files = [f.name for d in fontdirs if d.exists() for f in d.iterdir()]
# no Mac a Helvetica Neue vem num .ttc só (Medium incluída)
if any(f.lower() == "helveticaneue.ttc" for f in files): files.append("HelveticaNeue-Medium")
for label, key in names.items():
    line(label, any(key.lower() in f.lower() for f in files))

paid_or_licensed = [m for m in missing if m in ("Articulat CF ExtraBold", "Awesome Serif", "PP Editorial New", "Helvetica Neue Medium")]
print("\n".join(rep))
print("\nNext: run scripts/check_requirements.jsx inside After Effects (plugins: Deep Glow 2, PixDither, Object Matte).")
print("SAFE_MODE_RECOMMENDED=" + ("yes" if paid_or_licensed else "check-ae-plugins"))
