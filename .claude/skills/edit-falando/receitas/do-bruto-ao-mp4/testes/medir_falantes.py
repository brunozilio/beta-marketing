# Compara falantes.json com o gabarito do podcast sintetico.
#   kit py medir_falantes.py <projeto> <gabarito.json> "A=id_da_pessoa,B=id_da_pessoa"
import sys, json
import numpy as np

proj, gab, mapa = sys.argv[1], json.load(open(sys.argv[2])), dict(x.split('=') for x in sys.argv[3].split(','))
DESLOC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
for f in gab['falas']:
    f['ini'] += DESLOC; f['fim'] += DESLOC
gab['duracao'] += DESLOC
fal = json.load(open(f'{proj}/falantes.json'))
HOP = 0.01
n = int(gab['duracao'] / HOP) + 10
det = {p['id']: np.zeros(n, bool) for p in fal['pessoas']}
for s in fal['segmentos']:
    for pid in s['pessoas']:
        det[pid][int(s['ini'] / HOP):int(s['fim'] / HOP)] = True
ok = tot = 0
sobre_ok = sobre_tot = 0
turnos = {}
for f in gab['falas']:
    turnos.setdefault((f['ini'], f['fim']), []).append(f['pessoa'])
for (a, b), quem in sorted(turnos.items()):
    i0, i1 = int(a / HOP), int(b / HOP)
    fala = np.zeros(i1 - i0, bool)
    for d in det.values():
        fala |= d[i0:i1]
    if len(quem) == 1:
        certo = det[mapa[quem[0]]][i0:i1] & fala
        outros = np.zeros(i1 - i0, bool)
        for pid, d in det.items():
            if pid != mapa[quem[0]]:
                outros |= d[i0:i1]
        acerto = (certo & ~outros).sum() / max(1, fala.sum())
        ok += (certo & ~outros).sum(); tot += fala.sum()
        print(f'{a:6.1f}-{b:6.1f} {quem[0]}: {acerto:6.1%} dos quadros com fala atribuidos so a ele')
    else:
        ambos = det[mapa['A']][i0:i1] & det[mapa['B']][i0:i1]
        print(f'{a:6.1f}-{b:6.1f} A+B: {ambos.mean():6.1%} dos quadros com os dois')
# fala em silencio do gabarito
fal_sil = 0
for d in det.values():
    pass
print(f'TOTAL turnos de uma pessoa: {ok / max(1, tot):.1%}')
