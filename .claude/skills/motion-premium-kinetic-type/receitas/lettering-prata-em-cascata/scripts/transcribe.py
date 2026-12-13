"""Transcricao com tempo por palavra (faster-whisper, GPU NVIDIA se tiver, senao CPU).
Uso: python transcribe.py VIDEO SAIDA.json [--start S --end E] [--lang pt]
Os tempos saem na timeline de SAIDA (descontando --start), prontos pra colar nos BLOCKS."""
import json, os, sys, glob, site

def _cuda_dlls():
    if os.name != "nt": return          # so o Windows precisa apontar as DLLs do CUDA
    for sp in site.getsitepackages():
        for sub in ("cublas", "cudnn"):
            for d in glob.glob(os.path.join(sp, "nvidia", sub, "bin")):
                if hasattr(os, "add_dll_directory"): os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]

def main():
    src, out = sys.argv[1], sys.argv[2]
    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    start, end, lang = float(arg("--start", 0)), arg("--end"), arg("--lang", "pt")
    _cuda_dlls()
    from faster_whisper import WhisperModel
    # GPU NVIDIA: large-v3 float16; sem ela (Mac incluso, o faster-whisper nao usa MPS): medium na CPU int8
    try:
        import ctranslate2
        if not ctranslate2.get_cuda_device_count(): raise RuntimeError("sem CUDA")
        m = WhisperModel("large-v3", device="cuda", compute_type="float16")
    except Exception:
        m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(src, language=lang, word_timestamps=True, vad_filter=True)
    res = []
    for s in segs:
        if s.start < start or (end and s.start > float(end)): continue
        ws = [{"p": w.word.strip(), "ini": round(w.start - start, 2), "fim": round(w.end - start, 2)} for w in s.words]
        res.append({"ini": round(s.start - start, 2), "fim": round(s.end - start, 2), "texto": s.text.strip(), "palavras": ws})
    json.dump(res, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    sys.stdout.reconfigure(encoding="utf-8")
    for s in res:
        print("%.2f-%.2f" % (s["ini"], s["fim"]), " ".join("%s[%.2f]" % (w["p"], w["ini"]) for w in s["palavras"]))

if __name__ == "__main__":
    main()
