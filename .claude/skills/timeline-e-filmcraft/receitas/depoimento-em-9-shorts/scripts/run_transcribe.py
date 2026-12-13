import sys
from proj import VIDEO_USE, EDIT, P
sys.path.insert(0, VIDEO_USE + "/helpers")
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from transcribe import load_api_key, transcribe_one
edit = EDIT
key = load_api_key()
wavs = sorted((edit/"audio16k").glob("T*.wav"))
def go(w):
    try:
        p = transcribe_one(w, edit, key, language=P.get("language", "en"), verbose=False)   # "por": Portuguese-only interview
        print("ok", p.name, flush=True)
    except Exception as e:
        print("FAIL", w.name, e, flush=True)
with ThreadPoolExecutor(5) as ex:
    list(ex.map(go, wavs))
