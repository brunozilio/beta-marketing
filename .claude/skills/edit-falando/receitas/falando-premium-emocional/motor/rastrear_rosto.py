# Rastreia o rosto em todos os quadros (a cada 2) para a camera virtual. -> faces.json
#   python <skill>/motor/rastrear_rosto.py
import json, cv2
import config
import mediapipe as mp

def main():
    v = config.info_video()
    cap = cv2.VideoCapture(config.SRC)
    fd = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    W, H = v['largura'], v['altura']
    out = []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % 2 == 0:
            sm = cv2.resize(fr, (960, 540))
            r = fd.process(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))
            if r.detections:
                b = max(r.detections, key=lambda d: d.score[0]).location_data.relative_bounding_box
                out.append({'i': i, 'cx': (b.xmin + b.width / 2) * W, 'cy': (b.ymin + b.height / 2) * H,
                            'w': b.width * W, 'h': b.height * H})
            else:
                out.append({'i': i, 'cx': None})
        if i % 500 == 0: print('quadro', i, flush=True)
        i += 1
    json.dump({'n': i, 'faces': out}, open(config.caminho('faces.json'), 'w'))
    falt = sum(1 for f in out if f['cx'] is None)
    print(f'faces.json: {i} quadros, rosto achado em {len(out) - falt}/{len(out)} amostras')

if __name__ == '__main__':
    main()
