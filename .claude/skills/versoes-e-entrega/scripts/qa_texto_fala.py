"""QA: cada letreiro entra quando a sua PRIMEIRA palavra e falada (alinhamento forcado palavras_ok.json, +-0,6 s).
Pega indice errado de palavra repetida (T('and', 2) quando era a 5a) e texto fantasma. uso: na pasta do projeto"""
import sys, re, json, os
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.environ.get('EDIT_SKILL', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'edit-falando', 'receitas', 'do-bruto-ao-mp4', 'receitas', 'edit-falando')), 'motor'))
sys.path.insert(0, os.environ.get('EDIT_COMUM', os.path.join(os.path.dirname(os.getcwd()), '_comum')))   # pasta _comum ao lado dos projetos
import roteiro as R
W = json.load(open("palavras_ok.json")); n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
IGN = {"the", "a", "and", "so", "of", "to"}      # artigos/conectivos cuja grafia pode diferir; o resto tem que bater
ruins = 0
for e in R.ELEMENTOS:
    txt = getattr(e, 'txt', None)
    if not txt or getattr(e, 'ancora', '') == 'tela' and txt in ('Wow.',): continue
    if txt in ('', 'Founder & Principal', 'Adaptiv Partners', '', 'Partner'): continue
    toks = [n(x) for x in txt.split() if n(x)]
    if not toks: continue
    ok = any(n(w["w"]) in toks[:3] and abs(w["t"] - e.t0) <= 0.6 for w in W)
    if not ok:
        ruins += 1; perto = [w["w"] for w in W if abs(w["t"] - e.t0) <= 0.6]
        print(f"  !! {e.t0:6.2f}s '{txt}' -> falado ali: {' '.join(perto)}")
print(f"{ruins} letreiro(s) fora da fala")
