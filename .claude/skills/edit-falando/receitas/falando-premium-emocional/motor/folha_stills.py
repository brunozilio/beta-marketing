# Folha de revisao dos stills de teste (rode de dentro do projeto, depois de render.py quadros ...):
#   python <skill>/motor/folha_stills.py
# -> teste/folha_s0.jpg, folha_s1.jpg ... (16 stills por folha, com a safe zone do Reels desenhada em amarelo)
import glob
import numpy as np, cv2
import config

SZ = [(70, 250, 1025, 250), (1025, 250, 1025, 1110), (1025, 1110, 887, 1110), (887, 1110, 887, 1500),
      (887, 1500, 70, 1500), (70, 1500, 70, 250)]

def main():
    fs = sorted(glob.glob(config.caminho('teste', 'q_*.jpg')))
    t = []
    for f in fs:
        im = cv2.imread(f)
        for (x0, y0, x1, y1) in SZ: cv2.line(im, (x0, y0), (x1, y1), (0, 255, 255), 2)
        cv2.putText(im, f.split('q_')[1][:-4], (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 2.6, (0, 0, 255), 6)
        t.append(cv2.resize(im, (270, 480)))
    for k in range(0, len(t), 16):
        g = t[k:k + 16]
        while len(g) < 16: g.append(np.zeros_like(t[0]))
        cv2.imwrite(config.caminho('teste', f'folha_s{k // 16}.jpg'), np.vstack([np.hstack(g[i:i + 8]) for i in (0, 8)]))
    print(len(t), 'stills')

if __name__ == '__main__':
    main()
