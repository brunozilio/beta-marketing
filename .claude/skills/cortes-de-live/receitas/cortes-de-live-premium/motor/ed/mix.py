"""Mix: voz (base) + trilha Epidemic (contínua, com ducking pela voz) + SFX Epidemic nos eventos → -14 LUFS.
uso (na pasta ed/): python mix.py <S>   -> out/<S>_mix.wav (-14 LUFS, TP -1.2)
Niveis aprovados no primeiro projeto (02/10/2026): trilha -15,5 dB com ducking de 55% na fala;
cliques de lettering BEM baixos (key -36 dB, 1a palavra -52 dB) por pedido do usuario.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, librosa

ED = os.getcwd().replace(chr(92), "/")
BASE = os.path.dirname(ED) + "/cortes"
SR = 48000
MUSIC_DB = -15.5      # trilha embaixo da voz
# cliques de lettering (kit do edit-premium: snap/mouse/enter alternando, estalo no quadro da entrada)
# volumes BEM baixos: ~7 dB abaixo do padrão aprovado do edit-premium
CLIQUE_KEY_DB = -36.0     # palavra-chave do lockup (edit-premium usa -29,2)
CLIQUE_LEAD_DB = -52.0    # 1a palavra da frase (edit-premium 'leve' usa -46,1)
VARIACOES = ["t_snap1", "t_mouse", "t_enter"]
DUCK = 0.55           # quanto a trilha abaixa quando ele fala (55%)

def load(p, sr=SR):
    y, _ = librosa.load(p, sr=sr, mono=False)
    if y.ndim == 1:
        y = np.stack([y, y])
    return y

def db(x):
    return 10 ** (x / 20)

def main(S):
    a = json.load(open(f"{ED}/audio_{S}.json"))
    dur = a["dur"]; n = int(round(dur * SR))
    os.makedirs(f"{ED}/out", exist_ok=True)
    # voz tratada
    vp = f"{ED}/out/{S}_voz.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/{a['name']}_BASE.mp4", "-vn", "-af",
                    "highpass=f=70,lowpass=f=15000,acompressor=threshold=-21dB:ratio=2.6:attack=8:release=160:makeup=2,"
                    "equalizer=f=3200:t=q:w=1.2:g=2", "-ar", str(SR), "-ac", "2", vp], check=True)
    voz = load(vp)[:, :n]
    voz = np.pad(voz, ((0, 0), (0, n - voz.shape[1])))
    # envelope da voz (fala ativa) para o ducking
    env = np.abs(voz).mean(0)
    k = int(.03 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")
    act = (env > db(-38)).astype(float)
    k2 = int(.25 * SR); act = np.convolve(act, np.ones(k2) / k2, mode="same")
    duck = 1 - DUCK * np.clip(act * 1.6, 0, 1)
    # trilha contínua a partir do offset
    mus = load(f"{ED}/music/{a['track']}.wav")
    off = a["offset"]; out_m = np.zeros((2, n))
    s0 = int(round(off * SR))
    if s0 >= 0:
        seg = mus[:, :n - s0]; out_m[:, s0:s0 + seg.shape[1]] = seg
    else:
        seg = mus[:, -s0:-s0 + n]; out_m[:, :seg.shape[1]] = seg
    fo = int(1.4 * SR); out_m[:, -fo:] *= np.linspace(1, 0, fo) ** 2
    fi = int(.04 * SR)
    if s0 > 0:
        out_m[:, s0:s0 + fi] *= np.linspace(0, 1, fi)
    out_m *= db(MUSIC_DB) * duck
    # SFX
    cache = {}; out_s = np.zeros((2, n))
    ev = list(a["sfx"]) + [[b, "click", -17] for fl in a.get("flips", []) for b in fl]
    # cliques de lettering a partir do spec
    spec = json.loads(open(f"{ED}/spec_{S}.js", encoding="utf8").read()[len("window.SPEC="):-1])
    KEYS = set("kKbBsS"); vi = 0; letras = []
    for ph in spec["phrases"]:
        ws = ph["w"]
        if ws:
            letras.append((ws[0]["t"], CLIQUE_LEAD_DB))
        ks = [w for w in ws if w["st"] in KEYS]
        if ks:
            letras.append((ks[0]["t"], CLIQUE_KEY_DB))
    for t, g in letras:
        ev.append([t, VARIACOES[vi % 3], ("peak", g)]); vi += 1
    for t, name, g in ev:
        if name not in cache:
            cache[name] = load(f"{ED}/sfx/{name}.wav")
        x = cache[name]
        if isinstance(g, tuple):  # normaliza pelo pico RMS de 1 ms e alinha o ESTALO no instante
            m = np.abs(x).mean(0); k1 = int(.001 * SR)
            rms = np.sqrt(np.convolve(m ** 2, np.ones(k1) / k1, mode="same"))
            on = int(np.argmax(rms > rms.max() * .3)); g = g[1] - 20 * np.log10(rms.max() + 1e-9)
            t = t - on / SR
        if name == "riser":
            x = x[:, :int(2.9 * SR)]
        if name == "shimmer":
            x = x[:, :int(2.2 * SR)].copy(); f2 = int(.6 * SR); x[:, -f2:] *= np.linspace(1, 0, f2)
        if name in ("boom", "counter", "kaching"):
            x = x[:, :int(2.6 * SR)].copy(); f2 = int(.5 * SR); x[:, -f2:] *= np.linspace(1, 0, f2)
        i0 = max(0, int(round(t * SR)))
        if i0 >= n:
            continue
        L = min(x.shape[1], n - i0)
        out_s[:, i0:i0 + L] += x[:, :L] * db(g)
    mixd = voz + out_m + out_s
    raw = f"{ED}/out/{S}_mix_raw.wav"
    sf.write(raw, mixd.T.astype(np.float32), SR, subtype="FLOAT")
    # loudnorm 2 passes
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    flt = (f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
           f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    out = f"{ED}/out/{S}_mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", flt, "-ar", str(SR), out], check=True)
    print(S, "mix ok", out, "entrada", js["input_i"], "LUFS")

if __name__ == "__main__":
    main(sys.argv[1])
