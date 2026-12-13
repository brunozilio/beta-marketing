#!/usr/bin/env python3
"""filme-de-lancamento: mixagem (VO + trilha + SFX posicionados no quadro), no balanço aprovado do lançamento MAGI-2.

Balanço da referência, conferido no filme aprovado: voz no topo, trilha ~7 dB abaixo, SFX ~6 dB abaixo.
Ganhos de barramento: voz −1 dB, trilha +6 dB, SFX −5,5 dB; pico normalizado a −3 dBFS. O loudnorm em
duas passagens (−14 LUFS / −1 dBTP) é feito depois, no finish.sh.

Uso no mix.py do projeto:
    import sys, os  # + o bloco que acha o motor (ENGINE), igual ao de templates/mix_template.py
    from mixlib import Mix
    import edit as E                      # o edit.py do projeto (linha do tempo e texto)
    m = Mix(root=E.ROOT, dur=E.DUR)
    m.vo(VSTART)                          # audio/vo_proc/pNN.wav
    m.music_bed(...); m.hold_breath(15.70, 18.00); m.duck()
    m.sfx("boom_a", 1.00, -5) ...         # eventos de montagem
    m.lettering(E)                        # SFX em TODO lettering (regra)
    m.write()
"""
import os, numpy as np, librosa, soundfile as sf, scipy.signal as sg

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT_SFX = [f"{SKILL}/kit/sfx_assinatura", f"{SKILL}/kit/sfx_gerados"]
KIT_MUSIC = f"{SKILL}/kit/musica"

def db(x): return 10 ** (x / 20)

class Mix:
    def __init__(self, root, dur, sr=48000, out=None):
        self.root, self.dur, self.SR = root, dur, sr
        self.out = out or f"{root}/render"
        self.N = int(dur * sr)
        self.vo_bus = np.zeros((2, self.N), np.float32)
        self.mus_bus = np.zeros((2, self.N), np.float32)
        self.sfx_bus = np.zeros((2, self.N), np.float32)
        self._cache = {}; self.placed = []; self.log = []
        self.mus_env = np.ones(self.N, np.float32)

    # ---------------------------------------------------------------- básico
    def find(self, name):
        """Procura o som no projeto (audio/sfx) e depois no kit (assinatura, gerados). Aceita caminho absoluto."""
        if os.path.isabs(name) and os.path.exists(name): return name
        for d in [f"{self.root}/audio/sfx"] + KIT_SFX + [f"{self.root}/audio/music", KIT_MUSIC]:
            for ext in ("", ".mp3", ".wav"):
                p = f"{d}/{name}{ext}"
                if os.path.isfile(p): return p
        raise FileNotFoundError(f"som {name!r} não achado em audio/sfx do projeto nem no kit ({SKILL}/kit/): ponha o kit na receita ou gere o som com gen_audio.py")

    def load(self, name):
        path = self.find(name)
        if path not in self._cache:
            y, _ = librosa.load(path, sr=self.SR, mono=False)
            if y.ndim == 1: y = np.stack([y, y])
            self._cache[path] = y.astype(np.float32)
        return self._cache[path]

    def put(self, bus, y, t, gain_db=0.0, pan=0.0, fade_in=0.0, fade_out=0.0, length=None, rate=1.0, rev=False,
            offset=0.0, stretch_to=None):
        if isinstance(y, str): y = self.load(y)
        if offset: y = y[:, int(offset * self.SR):]
        if rev: y = y[:, ::-1]
        if stretch_to:   # estica/encolhe sem mudar o tom (ex.: riser para durar exatamente 3,0 s)
            r = y.shape[1] / self.SR / stretch_to
            y = np.stack([librosa.effects.time_stretch(c, rate=r) for c in y])
        if rate != 1.0:
            y = np.stack([librosa.resample(c, orig_sr=self.SR, target_sr=int(self.SR / rate)) for c in y])
        if length: y = y[:, :int(length * self.SR)]
        y = y.copy()
        if fade_in > 0:
            k = min(y.shape[1], int(fade_in * self.SR)); y[:, :k] *= np.linspace(0, 1, k)
        if fade_out > 0:
            k = min(y.shape[1], int(fade_out * self.SR)); y[:, -k:] *= np.linspace(1, 0, k)
        g = db(gain_db); l = g * min(1, 1 - pan); r = g * min(1, 1 + pan)
        i0 = int(t * self.SR); i1 = min(self.N, i0 + y.shape[1])
        if i1 <= i0 or i0 < 0: return
        bus[0, i0:i1] += y[0, :i1 - i0] * l; bus[1, i0:i1] += y[1, :i1 - i0] * r

    def sfx(self, name, t, g=0.0, **kw):
        self.log.append((round(t, 3), name, g)); self.put(self.sfx_bus, self.load(name), t, g, **kw)

    # ---------------------------------------------------------------- voz
    def vo(self, vstart, folder="audio/vo_proc", gain=0.0):
        for i, t in enumerate(vstart):
            self.put(self.vo_bus, self.load(f"{self.root}/{folder}/p{i:02d}.wav"), t, gain)
        # presença: passa-alta 90 Hz + compressão suave
        b, a = sg.butter(2, 90 / (self.SR / 2), "high"); x = sg.lfilter(b, a, self.vo_bus, axis=1)
        env = np.abs(x).max(axis=0); env = sg.lfilter([0.002], [1, -0.998], env)
        gain_c = np.where(env > 0.25, (0.25 / np.maximum(env, 1e-6)) ** 0.35, 1.0)
        self.vo_bus = (x * gain_c).astype(np.float32)

    # ---------------------------------------------------------------- trilha
    def music(self, name, t, gain_db, **kw):
        self.put(self.mus_bus, self.load(name), t, gain_db, **kw)

    def music_to_end(self, name, t, gain_db, fade_in=0.08, tail_fade=0.4):
        """Acorde final até o ÚLTIMO quadro (lição 29/11). Se o arquivo for curto, faz loop com crossfade."""
        y = self.load(name); need = int((self.dur - t) * self.SR)
        while y.shape[1] < need:
            xf = int(0.5 * self.SR); a = y.copy(); b = self.load(name).copy()
            a[:, -xf:] *= np.linspace(1, 0, xf); b[:, :xf] *= np.linspace(0, 1, xf)
            y = np.concatenate([a[:, :-xf], a[:, -xf:] + b[:, :xf], b[:, xf:]], axis=1)
        self.put(self.mus_bus, y, t, gain_db, fade_in=fade_in, length=self.dur - t)
        self.ramp(self.dur - tail_fade, self.dur, 1.0, 0.0)

    def ramp(self, t0, t1, v0, v1):
        i0, i1 = int(t0 * self.SR), min(self.N, int(t1 * self.SR))
        if i1 > i0: self.mus_env[i0:i1] = np.linspace(v0, v1, i1 - i0)

    def hold_breath(self, t0, t1, level=0.12, fall=0.40, rise=0.05):
        """'Respiração presa': trilha cai quase a zero antes da revelação e volta no impacto."""
        self.ramp(t0, t0 + fall, 1.0, level)
        self.mus_env[int((t0 + fall) * self.SR):int(t1 * self.SR)] = level
        self.ramp(t1, t1 + rise, level, 1.0)

    def duck(self, depth_db=-4.5, attack=0.03, release=0.35):
        """Ducking da trilha pela voz (−4,5 dB, ataque 30 ms, soltura 350 ms). Chame depois de vo()."""
        self.mus_bus *= self.mus_env; self.mus_env[:] = 1.0
        vo_env = np.abs(self.vo_bus).max(axis=0)
        att = np.exp(-1 / (attack * self.SR)); rel = np.exp(-1 / (release * self.SR))
        d = np.zeros(self.N, np.float32); g = 0.0
        key = (vo_env > 0.02).astype(np.float32)
        for i in range(0, self.N, 64):
            k = key[i:i + 64].max(); c = att if k > g else rel
            g = c * g + (1 - c) * k; d[i:i + 64] = g
        self.mus_bus *= (1 - d * (1 - db(depth_db)))

    # ---------------------------------------------------------------- lettering
    def _free(self, t, tol=0.06):
        if any(abs(t - p) < tol for p in self.placed): return False
        self.placed.append(t); return True

    def lettering(self, E=None, snap_db=-7.0, bold_db=-5.0, cut_db=-14.0, type_db=(-17.0, -14.0), type_pan=(0.02, 0.03)):
        """TODO lettering que aparece ganha SFX (regra, 29/11):
        - palavra que acende sozinha: Snap Mechanism 2 (3 estalos alternados), bold +2 dB;
        - linha que chega junto com o corte: batida macia let_c;
        - letra datilografada: máquina de escrever (type_a/type_b);
        - linha pequena do fecho: let_d."""
        import promo as P
        sn = self.load("snap_mechanism_2")
        snaps = [sn[:, int(o * self.SR):int((o + 0.17) * self.SR)] for o in (0.03, 0.21, 0.45)]
        k = 0
        for (a0, a1, key, opt) in P.TEXTS:
            for wd in P.L(key):
                t = max(wd["t"], a0)
                if t >= a1: continue
                if wd["t"] < a0 + 0.01:
                    if self._free(a0): self.sfx("let_c", a0, cut_db)
                else:
                    if self._free(t):
                        self.put(self.sfx_bus, snaps[k % 3], t, bold_db if wd["bold"] else snap_db, fade_out=0.04)
                        self.log.append((round(t, 3), "snap", bold_db if wd["bold"] else snap_db))
                    k += 1
        for j, ov in enumerate(P.OVERLAYS):
            if hasattr(ov, "typed"):
                text, t0, step = ov.typed
                g = type_db[0] if j == 0 else type_db[1]; pf = type_pan[0] if j == 0 else type_pan[1]
                for i, tt in enumerate(P.typed_events(text, t0, step)):
                    self.sfx("type_a" if i % 2 == 0 else "type_b", tt, g, pan=(i - len(text) // 2) * pf)
            if getattr(ov, "sub", None) and ov.sub[0]:
                if self._free(ov.sub[1]): self.sfx("let_d", ov.sub[1], -15)
        print("lettering SFX:", len(self.placed))

    # ---------------------------------------------------------------- saída
    def write(self, vo_db=-1.0, mus_db=6.0, sfx_db=-5.5, peak_db=-3.0):
        if not np.all(self.mus_env == 1.0): self.mus_bus *= self.mus_env; self.mus_env[:] = 1.0
        mix = self.vo_bus * db(vo_db) + self.mus_bus * db(mus_db) + self.sfx_bus * db(sfx_db)
        peak = np.abs(mix).max(); print("pico antes", round(20 * np.log10(peak + 1e-9), 2), "dBFS")
        norm = db(peak_db) / max(peak, 1e-6)
        os.makedirs(self.out, exist_ok=True)
        sf.write(f"{self.out}/mix_pre.wav", (mix * norm).T, self.SR, subtype="FLOAT")
        for nm, bus, g in [("vo", self.vo_bus, vo_db), ("mus", self.mus_bus, mus_db), ("sfx", self.sfx_bus, sfx_db)]:
            sf.write(f"{self.out}/stem_{nm}.wav", (bus * db(g) * norm).T, self.SR, subtype="FLOAT")
        with open(f"{self.out}/sfx_log.txt", "w") as fh:
            for row in sorted(self.log): fh.write(f"{row[0]:7.3f}  {row[1]:22s} {row[2]:+.1f} dB\n")
        print("ok ->", f"{self.out}/mix_pre.wav")
        return mix * norm
