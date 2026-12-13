# Conferencia antes de entregar (rode de dentro do projeto). Gera imagens em teste/ e mede o arquivo final.
#   python <skill>/motor/conferir.py saida/NOME.mp4
#   - cortes.jpg: o quadro antes e o depois de CADA troca de camera (nada borrado, duplicado ou em P&B)
#   - folha.jpg: 1 quadro a cada 2,5 s, com a linha da zona segura (y 1340) em vermelho e a de 240 no topo
#   - quadros e duracao de video e audio, volume integrado e pico
import os, sys, re, json, subprocess
import numpy as np, cv2
import config
import motor as M

LW = 180                                    # largura de cada miniatura
LH = int(round(LW * 1920 / 1080 / 2) * 2)

def quadros(video, idxs):
    if not idxs: return []
    sel = '+'.join(f'eq(n\\,{i})' for i in idxs)
    r = subprocess.run([config.FF, '-v', 'error', '-i', video, '-vf', f"select='{sel}',scale={LW}:{LH}", '-fps_mode', 'passthrough',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    n = len(r.stdout) // (LW * LH * 3)
    return [np.frombuffer(r.stdout, np.uint8)[k * LW * LH * 3:(k + 1) * LW * LH * 3].reshape(LH, LW, 3).copy() for k in range(n)]

def grade(ims, cols, nomes=None, zona=False):
    if not ims: return None
    h, w = ims[0].shape[:2]
    for k, im in enumerate(ims):
        if zona:
            for yy, cor in ((1340, (0, 0, 255)), (240, (0, 0, 255))):
                y = int(yy * h / 1920); cv2.line(im, (0, y), (w, y), cor, 1)
        if nomes: cv2.putText(im, str(nomes[k]), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    while len(ims) % cols: ims.append(np.zeros((h, w, 3), np.uint8))
    return np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])

def sondar(video):
    r = subprocess.run([config.FFPROBE, '-v', 'error', '-count_packets', '-show_entries',
                        'stream=codec_type,nb_read_packets,duration,width,height,r_frame_rate,bit_rate', '-of', 'json', video],
                       capture_output=True, text=True)
    try: return {s['codec_type']: s for s in json.loads(r.stdout)['streams']}
    except Exception: return {}

def main():
    if len(sys.argv) < 2:
        raise SystemExit('uso: conferir.py saida/NOME.mp4')
    video = sys.argv[1]
    if not os.path.exists(video) and os.path.exists(config.caminho(video)):
        video = config.caminho(video)          # caminho relativo à pasta do projeto (EDIT_PROJETO)
    os.makedirs(config.caminho('teste'), exist_ok=True)
    cs = [int(round(c * M.FPS)) for c in M.CORTES[1:-1]]
    idx = sorted({i for c in cs for i in (c - 1, c)})
    g = grade(quadros(video, idx), 8, idx)
    if g is not None: cv2.imwrite(config.caminho('teste', 'cortes.jpg'), g)
    passo = max(1, int(2.5 * M.FPS))
    idx2 = list(range(0, M.N_QUADROS, passo))
    g2 = grade(quadros(video, idx2), 8, [f'{i / M.FPS:.1f}s' for i in idx2], zona=True)
    cv2.imwrite(config.caminho('teste', 'folha.jpg'), g2)
    r = subprocess.run([config.FF, '-hide_banner', '-nostats', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
    s = sondar(video); v, a = s.get('video', {}), s.get('audio', {})
    nq = int(v.get('nb_read_packets', 0) or 0)
    dv, da = float(v.get('duration', 0) or 0), float(a.get('duration', 0) or 0)
    print(f'teste/cortes.jpg ({len(cs)} cortes), teste/folha.jpg')
    print(f'video {v.get("width")}x{v.get("height")}: {nq} quadros (esperado {M.N_QUADROS})'
          f'{"" if nq == M.N_QUADROS else "  <- CONFERIR"}; video {dv:.2f} s, audio {da:.2f} s'
          f'{"" if abs(dv - da) < 0.1 else "  <- CONFERIR"}')
    print(f'volume integrado {I[-1] if I else "?"} LUFS (alvo -14), pico {P[-1] if P else "?"} dBFS (alvo <= -1)')
    print(f'arquivo: {os.path.getsize(video) / 1e6:.1f} MB')

if __name__ == '__main__':
    main()
