# Recorta um asset gerado por IA (Muse Images 1.0, editar_imagem) sobre fundo verde chapado #00B140 e salva PNG com alpha.
#   python <skill>/motor/recorte_verde.py entrada.webp nome [--skill]
# -> <projeto>/assets/nome.png (ou <skill>/assets/props/nome.png com --skill, para reusar em outros videos)
# Pega os objetos grandes (>= 5% do maior), PREENCHE os buracos (tela verde de celular, folha verde etc. nao somem) e tira o verde da borda.
import sys, os
import numpy as np, cv2
from PIL import Image
import config

def recortar(entrada, saida):
    im = np.asarray(Image.open(entrada).convert('RGB')).astype(np.float32)
    h, w, _ = im.shape
    borda = np.concatenate([im[:20].reshape(-1, 3), im[-20:].reshape(-1, 3), im[:, :20].reshape(-1, 3), im[:, -20:].reshape(-1, 3)])
    fundo = np.median(borda, 0)
    fg = (np.linalg.norm(im - fundo, axis=2) > 60).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    areas = st[1:, cv2.CC_STAT_AREA]
    m = np.isin(lab, 1 + np.where(areas >= 0.05 * areas.max())[0]).astype(np.uint8)   # todos os objetos grandes
    ff = m * 255; mk = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, mk, (0, 0), 128)
    m = (ff != 128).astype(np.uint8)
    # buraco preenchido que e o PROPRIO fundo verde (laco de barbante, vao entre objetos) volta a ser transparente;
    # verde de outro tom (tela de celular antigo, folha) fica
    m[np.linalg.norm(im - fundo, axis=2) < 45] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.1)
    rgb = im.copy(); borda_m = (a > 0.01) & (a < 0.99)
    rgb[..., 1] = np.where(borda_m, np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) * 1.02), rgb[..., 1])
    ys, xs = np.where(a > 0.02)
    out = np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(out, 'RGBA').save(saida)
    return out.shape[1], out.shape[0]

if __name__ == '__main__':
    entrada, nome = sys.argv[1], sys.argv[2]
    pasta = config.PROPS_DIR if '--skill' in sys.argv else config.caminho('assets')
    os.makedirs(pasta, exist_ok=True)
    w, h = recortar(entrada, os.path.join(pasta, nome + '.png'))
    print(f'{os.path.join(pasta, nome + ".png")}  {w}x{h}')
