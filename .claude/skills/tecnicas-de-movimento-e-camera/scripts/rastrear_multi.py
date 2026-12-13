"""Rastreio com VARIOS rostos (casal no mesmo quadro). Rode de dentro da pasta do projeto (ex.: ~/Edits/ar_NN).
  python rastrear_multi.py detectar     -> faces_todos.json (todas as deteccoes, a cada 2 quadros)
  python rastrear_multi.py escolher     -> faces.json (o rosto-alvo de cada plano, para o motor)
alvos.json (opcional): {"<indice do plano>": "dir" | "esq" | "par"} -- padrao "dir" (o rosto mais a direita = Roberto no
casal; com um rosto so, ele). "par" = centro entre os dois rostos (enquadra o casal), largura = do maior rosto."""
import json, os, sys
import numpy as np, cv2

sys.path.insert(0, os.path.join(os.environ.get('EDIT_SKILL', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'edit-falando', 'receitas', 'do-bruto-ao-mp4', 'receitas', 'edit-falando')), 'motor'))
import config

def detectar():
    import mediapipe as mp
    v = config.info_video()
    cap = cv2.VideoCapture(config.SRC)
    fd = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.45)
    W, H = v['largura'], v['altura']
    out = []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % 2 == 0:
            r = fd.process(cv2.cvtColor(cv2.resize(fr, (1280, 720)), cv2.COLOR_BGR2RGB))
            fs = []
            for d in (r.detections or []):
                b = d.location_data.relative_bounding_box
                if b.width * W < 0.03 * W: continue
                fs.append({'cx': (b.xmin + b.width / 2) * W, 'cy': (b.ymin + b.height / 2) * H,
                           'w': b.width * W, 'h': b.height * H, 's': float(d.score[0])})
            out.append({'i': i, 'f': fs})
        if i % 500 == 0: print('quadro', i, flush=True)
        i += 1
    json.dump({'n': i, 'amostras': out}, open(config.caminho('faces_todos.json'), 'w'))
    print('faces_todos.json', i, 'quadros')

def escolher():
    """por plano: separa os rostos em 2 grupos pela posicao (casal parado) e segue sempre o mesmo grupo"""
    d = json.load(open(config.caminho('faces_todos.json')))
    n = d['n']
    cortes = [0] + json.load(open(config.caminho('cortes.json')))['quadros'] + [n]
    alvos = json.load(open(config.caminho('alvos.json'))) if os.path.exists(config.caminho('alvos.json')) else {}
    out = {}
    casal = []
    for k in range(len(cortes) - 1):
        am = [a for a in d['amostras'] if cortes[k] <= a['i'] < cortes[k + 1]]
        todos = [f for a in am for f in a['f']]
        if not todos:
            for a in am: out[a['i']] = {'i': a['i'], 'cx': None}
            continue
        wmax = np.percentile([f['w'] for f in todos], 90)
        todos = [f for f in todos if f['w'] > 0.45 * wmax]
        xs = np.array(sorted(f['cx'] for f in todos))
        # 2 grupos se houver um vao grande entre as posicoes
        gaps = np.diff(xs) if len(xs) > 1 else np.array([0])
        j = int(np.argmax(gaps)) if len(gaps) else 0
        if len(xs) > 1 and gaps[j] > 0.6 * wmax:
            cen = [float(np.median(xs[:j + 1])), float(np.median(xs[j + 1:]))]
        else:
            cen = [float(np.median(xs))]
        if len(cen) == 2: casal.append(k)
        modo = alvos.get(str(k), 'dir')
        for a in am:
            fs = [f for f in a['f'] if f['w'] > 0.45 * wmax]
            def perto(c):
                c2 = [f for f in fs if abs(f['cx'] - c) < 0.8 * wmax]
                return min(c2, key=lambda f: abs(f['cx'] - c)) if c2 else None
            if modo == 'par' and len(cen) == 2:
                e, r = perto(cen[0]), perto(cen[1])
                if e and r:
                    out[a['i']] = {'i': a['i'], 'cx': (e['cx'] + r['cx']) / 2, 'cy': (e['cy'] + r['cy']) / 2,
                                   'w': max(e['w'], r['w']), 'h': max(e['h'], r['h'])}
                else:
                    out[a['i']] = {'i': a['i'], 'cx': None}
                continue
            c = cen[0] if (modo == 'esq' or len(cen) == 1) else cen[-1]
            f = perto(c)
            out[a['i']] = ({'i': a['i'], 'cx': f['cx'], 'cy': f['cy'], 'w': f['w'], 'h': f['h']} if f
                           else {'i': a['i'], 'cx': None})
    faces = [out[a['i']] for a in d['amostras']]
    json.dump({'n': n, 'faces': faces}, open(config.caminho('faces.json'), 'w'))
    json.dump(casal, open(config.caminho('planos_casal.json'), 'w'))           # planos com os dois rostos
    print('faces.json', sum(1 for f in faces if f['cx'] is not None), '/', len(faces))

if __name__ == '__main__':
    {'detectar': detectar, 'escolher': escolher}[sys.argv[1]]()
