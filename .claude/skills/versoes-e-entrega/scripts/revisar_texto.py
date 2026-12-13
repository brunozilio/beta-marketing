"""revisar_texto.py: monta o roteiro do projeto (cwd) e acusa problemas de TEXTO (notas 10/10)."""
import sys, os, re
sys.path.insert(0, os.path.join(os.environ.get('EDIT_SKILL', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'edit-falando', 'receitas', 'do-bruto-ao-mp4', 'receitas', 'edit-falando')), 'motor')); sys.path.insert(0, os.getcwd())
import roteiro
probs = []
els = [e for e in roteiro.ELEMENTOS if getattr(e, 'txt', None)]
# agrupa palavras emitidas separadamente na mesma linha (mesmo y, mesmo t1, mesmo estilo)
linhas = {}
for e in els:
    k = (round(e.y), round(e.t1, 2), e.estilo if hasattr(e, 'estilo') else '')
    linhas.setdefault(k, []).append(e)
for k, es in sorted(linhas.items(), key=lambda kv: min(x.t0 for x in kv[1])):
    es.sort(key=lambda x: x.x)
    txt = ' '.join(x.txt for x in es); t = min(x.t0 for x in es)
    ws = txt.split()
    if len(ws) == 1 and len(re.sub(r'\W', '', ws[0])) <= 4 and ws[0].upper() != ws[0]:
        bloco = [' '.join(x.txt for x in sorted(v, key=lambda x: x.x)) + f'[{v[0].estilo}]' for kk, v in sorted(linhas.items()) if kk[1] == k[1]]
        probs.append(f'{t:7.2f} PALAVRA SOLTA  "{txt}"   bloco: ' + ' / '.join(bloco))
    if re.search(r'--|–|—', txt): probs.append(f'{t:7.2f} TRAVESSAO  "{txt}"')
    if re.search(r'living benefit', txt) or re.search(r'', txt): probs.append(f'{t:7.2f} LIVING BENEFIT  "{txt}"')
    if re.search(r'[Bb]enefícios', txt): probs.append(f'{t:7.2f} PLURAL  "{txt}"')
    if len(txt) > 30: probs.append(f'{t:7.2f} LINHA LONGA ({len(txt)})  "{txt}"')
print('\n'.join(probs) if probs else 'TEXTO: OK')
