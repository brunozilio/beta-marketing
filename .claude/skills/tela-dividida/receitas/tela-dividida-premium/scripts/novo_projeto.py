#!/usr/bin/env python3
"""Cria a pasta de um vídeo novo a partir do vídeo do avatar (HeyGen ou gravação).

Uso: python3 novo_projeto.py --video avatar.mp4 --projeto DIR [--perfil @perfil.ia] [--whisper medium]

Faz: quadros na cadência nativa (frames/av), transcrição com tempo por palavra (dados/palavras.js),
envelope da voz (dados/env.js, 100 amostras por segundo), centro do rosto (OpenCV) e dados/projeto.js.
Copia o modelo de cena (scene/) e os assets (fontes, ícones). Depois: sortear_estilo.py, recorte, cenas.
"""
import argparse, json, os, shutil, subprocess, sys
import numpy as np
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sh(*a): return subprocess.run(a, capture_output=True, text=True, check=True).stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--projeto', required=True)
    ap.add_argument('--perfil', default=''); ap.add_argument('--whisper', default='medium')
    ap.add_argument('--idioma', default='pt')
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto))
    for d in ['frames/av', 'mascaras', 'cut', 'dados', 'scene', 'out', 'assets']: os.makedirs(os.path.join(P, d), exist_ok=True)
    shutil.copy(a.video, os.path.join(P, 'avatar.mp4'))
    info = json.loads(sh('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', a.video))
    st = info['streams'][0]; num, den = st['r_frame_rate'].split('/'); fps = round(int(num) / int(den), 3)
    W, H, dur = st['width'], st['height'], float(info['format']['duration'])
    print(f'{W}x{H} a {fps} fps, {dur:.2f} s')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-q:v', '2', '-start_number', '1', os.path.join(P, 'frames/av/%04d.jpg')], check=True)
    n = len(os.listdir(os.path.join(P, 'frames/av')))
    # voz: envelope para as ondas e transcrição por palavra
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    hop = 160; k = len(x) // hop; r = np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1)); r = np.clip(r / max(np.percentile(r, 98), 1e-6), 0, 1.2)
    open(os.path.join(P, 'dados/env.js'), 'w').write('window.ENV=' + json.dumps([round(float(v), 3) for v in r]) + ';\n')
    from faster_whisper import WhisperModel
    try:
        import torch; dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    except Exception: dev = 'cpu'
    m = WhisperModel(a.whisper, device=dev, compute_type='float16' if dev == 'cuda' else 'int8')
    segs, _ = m.transcribe(x, language=a.idioma, word_timestamps=True, beam_size=5)
    W_ = [{'w': w.word.strip(), 'a': round(w.start, 3), 'b': round(w.end, 3)} for s in segs for w in s.words]
    json.dump(W_, open(os.path.join(P, 'dados/palavras.json'), 'w'), ensure_ascii=False, indent=0)
    open(os.path.join(P, 'dados/palavras.js'), 'w').write('window.PALAVRAS=' + json.dumps(W_, ensure_ascii=False) + ';\n')
    print(f'{len(W_)} palavras transcritas')
    # centro do rosto: mediana das detecções em 12 quadros espalhados
    import cv2
    xml = 'haarcascade_frontalface_default.xml'                            # o OpenCV 5 do pip não traz o arquivo: cópia em assets/
    cas = cv2.CascadeClassifier(os.path.join(getattr(getattr(cv2, 'data', None), 'haarcascades', ''), xml))
    if cas.empty(): cas = cv2.CascadeClassifier(os.path.join(SKILL, 'assets', xml))
    pts = []
    for i in np.linspace(1, n, 12).astype(int):
        g = cv2.cvtColor(cv2.imread(os.path.join(P, f'frames/av/{i:04d}.jpg')), cv2.COLOR_BGR2GRAY)
        f = cas.detectMultiScale(g, 1.1, 6, minSize=(H // 8, H // 8))
        if len(f): x0, y0, w0, h0 = max(f, key=lambda b: b[2] * b[3]); pts.append((x0 + w0 / 2, y0 + h0 * 0.45))
    fx, fy = (np.median([p[0] for p in pts]), np.median([p[1] for p in pts])) if pts else (W / 2, H * 0.33)
    print(f'rosto em ({fx:.0f}, {fy:.0f})' + ('' if pts else ' (não detectei: confira e ajuste em dados/projeto.js)'))
    k = 720 / H                                                            # as escalas abaixo foram calibradas num vídeo 1280x720
    projeto = {'dur': round(n / fps, 3), 'fps': fps, 'quadros': n, 'largura': W, 'altura': H, 'rosto': {'x': round(fx), 'y': round(fy)},
               'perfil': a.perfil, 'secoes': [], 'enquadramento': [[0, 'A']], 'escala': {'A': round(1.72 * k, 3), 'B': round(1.9 * k, 3)},
               'rostoY': {'A': 1090, 'B': 1110}, 'flashes': [], 'rapidos': []}
    json.dump(projeto, open(os.path.join(P, 'dados/projeto.json'), 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(P, 'dados/projeto.js'), 'w').write('window.PROJETO = ' + json.dumps(projeto, ensure_ascii=False) + ';\n')
    # modelo de cena e assets
    for f in ['index.html', 'nucleo.js', 'cenas.js']: shutil.copy(os.path.join(SKILL, 'assets/template/scene', f), os.path.join(P, 'scene', f))
    for d in ['fonts', 'icones']: shutil.copytree(os.path.join(SKILL, 'assets', d), os.path.join(P, 'assets', d), dirs_exist_ok=True)
    print(f'projeto pronto em {P}\npróximo: sortear_estilo.py --projeto {P} --cenas ... ; depois roto.py e refinar_recorte.py')

if __name__ == '__main__':
    main()
