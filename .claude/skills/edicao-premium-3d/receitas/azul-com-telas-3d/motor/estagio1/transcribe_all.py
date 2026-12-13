import sys, json, os
# transcribe.py (load_api_key, call_scribe do ElevenLabs Scribe) não vem na skill: fica na pasta deste script ou em SCRIBE_DIR
sys.path.insert(0, os.environ.get("SCRIBE_DIR") or os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
try:
    from transcribe import load_api_key, call_scribe
except ImportError:
    sys.exit("falta transcribe.py (load_api_key, call_scribe do ElevenLabs Scribe): coloque ao lado deste script ou defina SCRIBE_DIR")
key = load_api_key()
out = Path("transcripts"); out.mkdir(exist_ok=True)
wavs = sorted(Path("audio16k").glob("FX3_*.wav"))
def go(w):
    p = out / (w.stem + ".json")
    if p.exists(): return f"cached {p.name}"
    try:
        r = call_scribe(w, key, None, None)
        p.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        return f"ok {w.stem} lang={r.get('language_code')} p={r.get('language_probability')} words={len(r.get('words', []))}"
    except Exception as e:
        return f"FAIL {w.stem} {e}"
with ThreadPoolExecutor(6) as ex:
    for m in ex.map(go, wavs): print(m, flush=True)
