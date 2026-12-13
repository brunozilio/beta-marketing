#!/usr/bin/env python3
# Mixagem filme-de-lancamento — copie como mix.py para a pasta do projeto (ao lado do edit.py).
# Regra: TODO som cai num evento do edit.py (flash, corte, rajada, palavra). Nada em grade de tempo.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_d = os.path.dirname(os.path.abspath(__file__))
_rel = os.path.join(".claude", "skills", "filme-de-lancamento", "receitas", "promo-clean-cinema", "engine")
_cands = [os.environ.get("PROMO_ENGINE", ""), os.path.join(_d, "..", "engine")]
while True:
    _cands.append(os.path.join(_d, _rel)); _up = os.path.dirname(_d)
    if _up == _d: break
    _d = _up
ENGINE = next((c for c in _cands if c and os.path.exists(os.path.join(c, "promo.py"))), None)
if not ENGINE:
    sys.exit("Não achei o motor (promo.py). Defina PROMO_ENGINE com a pasta engine/ da receita promo-clean-cinema da skill filme-de-lancamento.")
sys.path.insert(0, ENGINE)
import edit as E
from mixlib import Mix

m = Mix(root=E.ROOT, dur=E.DUR)
m.vo(E.VSTART)                                     # audio/vo_proc/pNN.wav nos inícios da montagem

# trilha: drone de um acorde do começo, pulso a partir da revelação, acorde grave no drop até o fim
m.music("bed", 0.0, -9.0, fade_in=0.4, length=E.DUR - 7.8, fade_out=1.1)
m.music("pulse", 5.44, -14.0, fade_in=0.6, length=19.0, fade_out=1.5)
m.music_to_end("resolve", E.DUR - 8.8, -5.0)       # acorde final até o ÚLTIMO quadro
m.hold_breath(3.30, 5.40)                          # silêncio antes da revelação
m.duck()

# abertura
m.sfx("riser", 0.10, -20, length=0.66, fade_out=0.05)
m.sfx("flash", 0.76, -8); m.sfx("click_a", 0.76, -10)
m.sfx("boom_a", 1.00, -5)
# cada flash: flash + sub-boom com pitch caindo
m.sfx("flash", 2.60, -9); m.sfx("boom_b", 2.62, -6)
# rajada: cliques de película (ou o glitch, cortado no tamanho da rajada)
m.sfx("glitchs", 2.64, -3.0, length=0.66, fade_out=0.12)
# revelação: riser de 3,0 s com pico no flash + "Desativar" no nome do produto (e de novo no logo)
m.sfx("riser_1", 5.44 - 3.0, -3.0, fade_in=0.15, stretch_to=3.0)
m.sfx("sharp_detail_riser", 5.44 - 0.9, -4.0)
m.sfx("boom_c", 5.44, -10); m.sfx("desativar", 5.44, -2.0)
m.sfx("boom_a", 6.10, -7); m.sfx("desativar", 6.13, -2.0)
m.sfx("shimmer", 6.30, -12, fade_out=0.6)

m.lettering()                                      # snap em toda palavra, let_c em linha com corte, datilografia
m.write()
