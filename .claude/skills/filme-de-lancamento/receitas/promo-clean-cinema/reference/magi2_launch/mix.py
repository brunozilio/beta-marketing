#!/usr/bin/env python3
# Mixagem do lançamento MAGI-2 (versão de referência) sobre o mixlib do filme-de-lancamento.
# Cada SFX cai num evento de montagem do edit.py; o lettering é automático (m.lettering).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import edit as E
from mixlib import Mix

m = Mix(root=E.ROOT, dur=E.DUR, out=os.environ.get("MIX_OUT"))
m.vo(E.VSTART)

# ---- trilha (3 camadas do ElevenLabs Music): drone de um acorde, pulso nas features, acorde grave no "drop"
m.music("bed", 0.0, -9.0, fade_in=0.4, length=46.6, fade_out=1.1)
m.music("pulse", 18.04, -14.0, fade_in=0.6, length=19.0, fade_out=1.5)
m.music_to_end("resolve", 45.62, -5.0)            # até o último quadro, só 0,4 s de fade
m.hold_breath(15.70, 18.00)                        # "Até agora." -> silêncio -> MAGI-2
m.duck()

# ---- SFX de montagem (abertura)
m.sfx("riser", 0.10, -20, length=0.66, fade_out=0.05)
m.sfx("flash", 0.76, -8); m.sfx("click_a", 0.76, -10)
m.sfx("projector", 0.80, -15, length=0.30, fade_out=0.1)
m.sfx("boom_a", 1.00, -5)
m.sfx("crowd_set", 1.08, -19, length=0.44, fade_out=0.08)
m.sfx("click_b", 1.52, -12)
m.sfx("theater_hum", 1.52, -20, length=1.3, fade_out=0.1)
m.sfx("whoosh", 2.50, -14, length=0.3)
m.sfx("boom_b", 2.80, -4); m.sfx("flash", 2.80, -10)
m.sfx("flash", 3.00, -9); m.sfx("whoosh", 3.06, -10)
m.sfx("crowd_set", 3.16, -17, length=1.64, fade_out=0.2)
m.sfx("flash", 4.80, -9); m.sfx("clapper", 4.86, -8)
m.sfx("projector", 5.08, -14, length=1.32, fade_out=0.15)
m.sfx("flash", 6.40, -9); m.sfx("click_a", 6.40, -12)
m.sfx("pen", 6.46, -13, length=2.2, fade_out=0.3)
m.sfx("boom_c", 7.40, -8); m.sfx("click_b", 7.40, -10)
m.sfx("flash", 8.70, -8); m.sfx("boom_a", 8.72, -6)
for k, tt in enumerate([9.96, 10.08, 10.20, 10.32, 10.44]): m.sfx("click_a" if k % 2 else "click_b", tt, -11, pan=(-0.3 + k * 0.15))
m.sfx("click_a", 10.44, -12)
m.sfx("whoosh", 10.52, -13, length=0.4)
m.sfx("wind", 10.60, -16, length=2.3, fade_in=0.2, fade_out=0.4)
m.sfx("flash", 12.94, -9); m.sfx("boom_b", 12.96, -6)
m.sfx("counter", 12.98, -12, length=1.42, fade_out=0.15)
m.sfx("click_b", 14.40, -11); m.sfx("projector", 14.40, -16, length=1.3, fade_out=0.2)
m.sfx("flash", 15.70, -9)
m.sfx("heartbeat", 16.45, -10)
# ---- revelação: os SFX escolhidos pela pessoa na revisão
m.sfx("sharp_detail_riser", 17.10, -4.0)                                 # riser curto até o flash
m.sfx("boom_c", 18.00, -10)
m.sfx("desativar", 18.00, -2.0)                                          # nome do produto gigante
m.sfx("desativar", 48.53, -2.0)                                          # logo do produto
m.sfx("riser_1", 15.00, -3.0, fade_in=0.15, stretch_to=3.0)             # 15 -> 18 s, pico no reveal
m.sfx("flash", 19.62, -9); m.sfx("whoosh", 19.64, -11)
m.sfx("car", 19.70, -15, length=1.62, fade_in=0.15, fade_out=0.25)
m.sfx("click_a", 21.32, -11)
m.sfx("flash", 22.48, -9); m.sfx("heartbeat", 22.55, -11)
m.sfx("whisper", 24.08, -11, length=0.96, fade_out=0.15)
m.sfx("match", 25.06, -5, length=0.72, fade_out=0.12)
m.sfx("cello", 25.76, -13, length=1.44, fade_in=0.05, fade_out=0.4)
m.sfx("flash", 27.20, -9)
m.sfx("glitchs", 27.20, -3.0, length=0.92, fade_out=0.12)               # rajada "10 imagens"
m.sfx("whoosh", 28.00, -14, length=0.3)
for k in range(5): m.sfx("click_a", 29.20 + k * 0.12, -10, pan=(-0.2 + k * 0.1))
for k in range(5): m.sfx("heartbeat", 30.62 + k * 0.13, -15, length=0.25, fade_out=0.08)
m.sfx("flash", 31.98, -9)
m.sfx("click_a", 32.02, -9)
m.sfx("whoosh", 32.30, -10, length=0.8); m.sfx("riser", 32.30, -17, length=0.80, fade_in=0.15)
m.sfx("click_b", 33.10, -9)
m.sfx("riser", 34.25, -16, length=2.1, fade_in=0.3, fade_out=0.1)
m.sfx("wind", 34.10, -18, length=2.7, fade_in=0.3, fade_out=0.3)
m.sfx("boom_a", 36.86, -6); m.sfx("flash", 36.86, -9)
m.sfx("boom_b", 39.96, -6)
m.sfx("counter", 39.96, -13, length=2.0, rev=True, fade_out=0.4)
m.sfx("flash", 42.90, -9); m.sfx("click_b", 42.92, -12)
m.sfx("pen", 43.10, -21, length=1.2, fade_in=0.2, fade_out=0.3)
m.sfx("riser", 43.70, -13, length=2.0)
m.sfx("boom_c", 45.68, -6, length=1.6, fade_out=0.6)                    # drop: só o boom seco, sem cauda tonal
m.sfx("boom_a", 48.40, -7)
m.sfx("shimmer", 49.90, -12, fade_out=0.6)

m.lettering()
m.write()
