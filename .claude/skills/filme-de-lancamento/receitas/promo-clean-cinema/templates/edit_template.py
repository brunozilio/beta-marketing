#!/usr/bin/env python3
# Projeto filme-de-lancamento — copie para a pasta do projeto como edit.py e escreva a linha do tempo.
# Pasta do projeto: clips/sNN.mp4 (MAGI-2 16:9 1080p), audio/vo_proc/pNN.wav, audio/vo_words.json, audio/sfx, audio/music.
# Comandos:  PY edit.py check | PY edit.py still 0.5 3.2 ... | engine/render_all.sh edit.py
import sys, os, json

URL_PRODUTO = "exemplo.com.br"   # endereço do produto datilografado no fecho do filme (troque pelo do produto)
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
from promo import *

ROOT = os.path.dirname(os.path.abspath(__file__))
# 1:1 é o formato padrão (igual à referência). 9:16: w=1080, h=1920 (texto e cantos se adaptam).
setup(root=ROOT, w=1080, h=1080, fps=25, dur=8.0, bw={"s01"}, ghost="magi")   # ghost = palavra do script fantasma

# ---- fala: início de cada linha (s) na montagem; tempos de palavra vêm do gen_audio.py voproc
VO = json.load(open(f"{ROOT}/audio/vo_words.json")) if os.path.exists(f"{ROOT}/audio/vo_words.json") else {}
VSTART = [0.30, 3.40]
def wt(line, idx, lead=0.05):
    return vo_word_time(VO, VSTART, line, idx, lead) if VO else VSTART[line] + 0.35 * idx

# ---- frases: (palavra, peso, tempo). Pesos: r regular, m medium, b bold (SÓ a palavra-chave), k black (logo)
T("l0", [[("Fazer", "r", 0), ("cinema", "r", 0), ("sempre", "r", wt(0, 2)), ("custou", "r", wt(0, 3)), ("caro.", "b", wt(0, 4))]])
T("l1", [[("Até", "r", wt(1, 0)), ("agora.", "r", wt(1, 1))]])
T("logo", [[("PRODUTO", "k", 6.2)]], size=76, y=0.44)

# ---- montagem: S(t0, t1, fábrica, bw=P&B de arquivo, weave=gate weave). Sem buracos: check avisa.
S(0.00, 0.08, blackfn())
S(0.08, 0.76, cardfn())                                   # abertura datilografada (OVERLAY abaixo)
S(0.76, 0.80, flashfn())                                  # flash creme de 1 quadro na troca de frase
S(0.80, 2.60, play("s01", 0.3, z0=1.0, z1=1.05), bw=True, weave=True)
S(2.60, 2.64, flashfn())
S(2.64, 3.30, burst([("s01", 1.0), ("s01", 2.0), ("s01", 3.0)], 3, corners=True))
S(3.30, 5.40, cardfn(leak=(4.90, 5.40)))                  # cartão escuro com light leak antes do corte
S(5.40, 5.44, flashfn())
S(5.44, 6.10, giant("PRODUTO", 5.44, 6.10))               # o ÚNICO momento de letra gigante
S(6.10, DUR, ending("s01", 6.30))                         # fundo revela atrás do logo até o fim

# ---- texto sobre os planos: TX(t0, t1, chave, drop=[(t, [índices])] apaga o começo antes do corte)
TX(0.80, 2.60, "l0", drop=[(2.36, [0, 1])])
TX(3.30, 5.40, "l1")
TX(6.10, 99.0, "logo", bloom=False)

OVERLAY(opening_typed("Fazer cinema", 0.08, 0.76, t0=0.18))
OVERLAY(closing_url(URL_PRODUTO, 6.30, sub="já disponível no"))

if __name__ == "__main__":
    main()
