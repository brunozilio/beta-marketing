# Rastreia o rosto em todos os quadros (a cada 2) para a camera virtual. -> faces.json
#   python <skill>/motor/rastrear_rosto.py
# Funciona com video horizontal, vertical ou quadrado (a imagem e reduzida sem distorcer).
# No fim mostra, plano a plano, onde esta o rosto na saida 1080x1920 e quanto espaco sobra dos lados
# (ajuda a decidir onde cabe bloco de texto, sobretudo no video vertical).
import json, cv2
import numpy as np
import config
import mediapipe as mp

def main():
    v = config.info_video()
    cap = cv2.VideoCapture(config.SRC)
    fd = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    W, H = v['largura'], v['altura']
    k = 960.0 / max(W, H)                                  # lado maior em 960 px, proporcao mantida
    rw, rh = max(2, int(round(W * k))), max(2, int(round(H * k)))
    out = []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % 2 == 0:
            sm = cv2.resize(fr, (rw, rh), interpolation=cv2.INTER_AREA)
            r = fd.process(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))
            if r.detections:
                b = max(r.detections, key=lambda d: d.score[0]).location_data.relative_bounding_box
                out.append({'i': i, 'cx': (b.xmin + b.width / 2) * W, 'cy': (b.ymin + b.height / 2) * H,
                            'w': b.width * W, 'h': b.height * H})
            else:
                out.append({'i': i, 'cx': None})
        if i % 500 == 0: print('quadro', i, flush=True)
        i += 1
    d = {'n': i, 'faces': out}
    d.update(config.carimbo_fonte())
    json.dump(d, open(config.caminho('faces.json'), 'w'))
    falt = sum(1 for f in out if f['cx'] is None)
    print(f'faces.json: {i} quadros, rosto achado em {len(out) - falt}/{len(out)} amostras')
    if len(out) and falt == len(out):
        print('AVISO: nenhum rosto encontrado. A camera fica no centro do quadro.')
    resumo(d)

def resumo(d):
    """onde o rosto fica na saida (zoom 1, com a trava de cabeca), plano a plano"""
    import motor as M
    achados = [f for f in d['faces'] if f['cx'] is not None]
    if not achados: return
    if M.VERTICAL:
        print('\nplano  tempo            rosto na saida (x, y, largura)  plano    livre esq / dir (px)')
    else:
        print('\nplano  tempo            rosto na saida (y, largura)  plano    livre esq com o=0.70 / dir com o=0.30 (px)')
    for k in range(len(M.CORTES) - 1):
        a, b = int(round(M.CORTES[k] * M.FPS)), int(round(M.CORTES[k + 1] * M.FPS))
        fs = [f for f in achados if a <= f['i'] < b]
        if not fs:
            print(f'{k:>4}   {M.CORTES[k]:6.2f}-{M.CORTES[k + 1]:6.2f}s  sem rosto (camera mantem a ultima posicao)')
            continue
        cx = float(np.median([f['cx'] for f in fs])); cy = float(np.median([f['cy'] for f in fs]))
        fw = float(np.median([f['w'] for f in fs]))
        s = M.OW / M.BASE_W                                   # escala fonte -> saida com z=1
        lw = fw * s; cab = 0.62 * lw + 14
        hy = min(max(cy + 0.10 * M.BASE_H, M.BASE_H / 2), M.SH - M.BASE_H / 2)
        oy = (cy - (hy - M.BASE_H / 2)) * s
        fech = 'fechado' if fw / M.BASE_H > 0.38 else 'aberto'

        def x_saida(o):                                       # onde o rosto fica com a camera em o (presa na imagem)
            wx = cx + (0.5 - o) * M.BASE_W
            wx = min(max(wx, M.BASE_W / 2), M.SW - M.BASE_W / 2)
            x = (cx - (wx - M.BASE_W / 2)) * s
            return min(max(x, cab), M.OW - cab) if cab < M.OW / 2 else M.OW / 2   # trava de cabeca
        if M.VERTICAL:
            ox = x_saida(0.5)
            print(f'{k:>4}   {M.CORTES[k]:6.2f}-{M.CORTES[k + 1]:6.2f}s  x {ox:5.0f}  y {oy:5.0f}  larg {lw:4.0f}'
                  f'          {fech:8s} {max(0, ox - cab):4.0f} / {max(0, M.OW - ox - cab):4.0f}')
        else:
            e, d_ = x_saida(0.70) - cab, M.OW - (x_saida(0.30) + cab)
            print(f'{k:>4}   {M.CORTES[k]:6.2f}-{M.CORTES[k + 1]:6.2f}s  y {oy:5.0f}  larg {lw:4.0f}'
                  f'          {fech:8s} {max(0, e):4.0f} / {max(0, d_):4.0f}')
    if M.VERTICAL:
        print('\nVideo vertical: camera so com zoom e deriva. Bloco lateral so cabe onde sobra >= 300 px;'
              ' senao use L.forte, L.capa (atras da cabeca) ou L.bloco(..., x=None) que se ajusta sozinho.')

if __name__ == '__main__':
    main()
