# Conferencia antes de entregar (rode de dentro do projeto). Gera imagens em teste/ e mede o audio.
#   python <skill>/motor/conferir.py saida/NOME.mp4
#   - cortes.jpg: o quadro antes e o depois de CADA troca de camera (nada borrado, duplicado ou em P&B)
#   - folha.jpg: 1 quadro a cada 2,5 s (textos na zona segura, rosto inteiro, palavras atras da cabeca no canto)
#   - volume integrado, pico e trilha x voz
import os, sys, re, subprocess
import numpy as np, cv2
import config
import motor as M

def quadros(video, idxs):
    sel = '+'.join(f'eq(n\\,{i})' for i in idxs)
    r = subprocess.run([config.FF, '-v', 'error', '-i', video, '-vf', f"select='{sel}',scale=180:-2", '-fps_mode', 'passthrough',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    h = int(round(180 * 1920 / 1080 / 2) * 2)
    n = len(r.stdout) // (180 * h * 3)
    return [np.frombuffer(r.stdout, np.uint8)[k * 180 * h * 3:(k + 1) * 180 * h * 3].reshape(h, 180, 3) for k in range(n)]

def grade(ims, cols, nomes=None):
    if not ims: return None
    h, w = ims[0].shape[:2]
    if nomes:
        for im, nm in zip(ims, nomes):
            cv2.putText(im, str(nm), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    while len(ims) % cols: ims.append(np.zeros((h, w, 3), np.uint8))
    return np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])

def flick(video, cs):
    """num corte limpo a imagem muda UMA vez (quadro c). Se o quadro c+1 tambem muda muito em relacao a c
    (mais de 20% da mudanca do corte e bem acima do movimento normal), o quadro c saiu errado.
    Medido no video de exemplo 02 v1: corte limpo d1/dc <= 0,10; flick 0,28 a 1,1."""
    ruins = []
    for c in cs:
        ims = [cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) for im in quadros(video, [c - 2, c - 1, c, c + 1])]
        if len(ims) < 4: continue
        d0, dc, d1 = (np.abs(ims[k + 1] - ims[k]).mean() for k in range(3))
        if d1 > max(0.20 * dc, 2.5 * d0 + 2): ruins.append(c)
    return ruins

def main():
    video = sys.argv[1]
    os.makedirs(config.caminho('teste'), exist_ok=True)
    cs = [int(round(c * M.FPS)) for c in M.CORTES[1:-1]]
    idx = sorted({i for c in cs for i in (c - 1, c)})
    ims = [im.copy() for im in quadros(video, idx)]
    g = grade(ims, 8, idx)
    if g is not None: cv2.imwrite(config.caminho('teste', 'cortes.jpg'), g)
    passo = int(2.5 * M.FPS)
    idx2 = list(range(0, M.N_QUADROS, passo))
    g2 = grade([im.copy() for im in quadros(video, idx2)], 8, [f'{i / M.FPS:.1f}s' for i in idx2])
    cv2.imwrite(config.caminho('teste', 'folha.jpg'), g2)
    r = subprocess.run([config.FF, '-hide_banner', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
    flicks = flick(video, cs)
    print(f'teste/cortes.jpg ({len(cs)} cortes), teste/folha.jpg')
    print('FLICK (1 quadro com enquadramento errado logo depois do corte) em: ' + ', '.join(
        f'{c} ({c / M.FPS:.2f}s)' for c in flicks) if flicks else 'flick nos cortes: nenhum')
    print(f'volume integrado {I[-1] if I else "?"} LUFS (alvo -14), pico {P[-1] if P else "?"} dBFS (alvo <= -1)')

if __name__ == '__main__':
    main()
