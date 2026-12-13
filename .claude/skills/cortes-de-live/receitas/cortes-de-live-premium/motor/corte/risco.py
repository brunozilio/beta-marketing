import json, numpy as np, sys
import cortar as C
plano = json.load(open(C.wav.D + "/cortes.json", encoding="utf8"))
for nome, p in plano.items():
    pecas = p["hook"] + p["conteudo"]
    print(f"\n== {nome}")
    for k, (a, b) in enumerate(pecas):
        for tipo, t in (("IN", a), ("OUT", b)):
            lv = C.e(t); thr = C.thr_em(t)
            # pico nos 25 ms do lado que SAI (fora do trecho)
            lado = np.arange(t - 0.025, t, C.H) if tipo == "IN" else np.arange(t, t + 0.025, C.H)
            pico_fora = max(C.e(x) for x in lado)
            flag = "  <<< RISCO" if (lv > thr - 1 or pico_fora > thr + 4) else ""
            if flag or "-v" in sys.argv:
                print(f"#{k:02d} {tipo:3s} {t:9.3f}  nivel {lv:6.1f} dB  limiar {thr:6.1f}  pico_fora {pico_fora:6.1f}{flag}")
