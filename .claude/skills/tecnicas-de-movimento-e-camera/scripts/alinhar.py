# Alinhamento forcado palavra a palavra (MMS_FA, torchaudio, GPU) do texto da Scribe contra a forma de onda.
# O texto tem que entrar totalmente sincronizado com a forma de onda.
# Os tempos do Whisper (palavras.txt) chegam ate 0,7 s ADIANTADOS ("depois" 4.60 x fala real ~5.3).
# Saida: palavras_fa.json [{w, ini, fim}] e palavras_fa.txt (conferencia).
import json, re, unicodedata
import numpy as np, torch, torchaudio
from scipy.io import wavfile
from torchaudio.pipelines import MMS_FA as B

sc = json.load(open('scribe.json', encoding='utf-8'))
ws = [w for w in sc['words'] if w.get('type') == 'word']
sr, wav = wavfile.read("audio16k.wav"); wav = wav.astype("float32") / (32768.0 if wav.dtype == np.int16 else 1.0)
if wav.ndim > 1: wav = wav.mean(1)
assert sr == 16000

import sys
LANG = 'pt_BR' if (len(sys.argv) > 1 and sys.argv[1].startswith('p')) else 'en'

def numeros(s):
    """'19' -> 'nineteen' / 'dezenove'; '588,000' -> palavras (so para alinhar; o texto mostrado fica com o numero)"""
    from num2words import num2words
    def f(m):
        try: return ' ' + num2words(int(m.group(0).replace(',', '').replace('.', '')), lang=LANG) + ' '
        except Exception: return m.group(0)
    return re.sub(r'\d[\d,.]*\d|\d', f, s)

def norm(s):
    s = numeros(s)
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z']", '', s)

dev = 'cuda' if torch.cuda.is_available() else 'cpu'
model = B.get_model(with_star=False).to(dev)
dic = B.get_dict(star=None)
aligner = B.get_aligner()

# blocos separados por pausa > 0,45 s na Scribe, com folga de 0,35 s de cada lado
blocos, cur = [], [ws[0]]
for a, b in zip(ws, ws[1:]):
    if b['start'] - a['end'] > 0.45: blocos.append(cur); cur = [b]
    else: cur.append(b)
blocos.append(cur)

out = []
for bl in blocos:
    t0 = max(0.0, bl[0]['start'] - 0.35); t1 = min(len(wav) / sr, bl[-1]['end'] + 0.35)
    x = torch.from_numpy(wav[int(t0 * sr):int(t1 * sr)]).unsqueeze(0).to(dev)
    toks = [norm(w['text']) for w in bl]
    keep = [i for i, t in enumerate(toks) if t]
    with torch.inference_mode():
        em, _ = model(x)
        spans = aligner(em[0], [[dic[c] for c in toks[i]] for i in keep])
    ratio = x.shape[1] / em.shape[1] / sr
    for i, sp in zip(keep, spans):
        out.append({'w': bl[i]['text'], 'ini': round(t0 + sp[0].start * ratio, 3), 'fim': round(t0 + sp[-1].end * ratio, 3),
                    'scribe': bl[i]['start']})

json.dump(out, open('palavras_fa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
with open('palavras_fa.txt', 'w', encoding='utf-8') as f:
    for o in out: f.write(f"{o['ini']:7.3f} {o['fim']:7.3f}  {o['w']}   (scribe {o['scribe']:.2f})\n")
print(len(out), 'palavras')
