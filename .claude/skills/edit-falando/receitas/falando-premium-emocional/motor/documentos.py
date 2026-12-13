# Documentos ficticios (ingles) para as telas cheias. Marca generica, numeros ficticios, valor desfocado.
# Cada funcao devolve (rgba float 0-1, marcas) onde marcas = {nome: (x0, y0, x1, y1)} em px do documento.
# Fontes: so as que vao no pacote (Inter Tight = sans; Libre Baskerville = serifa de documento). Rodam em qualquer SO.
import os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import config

PW, PH = 1275, 1650
HN, BASK = 'sans', 'serifa'          # nomes logicos das familias do pacote
TINTA = (38, 36, 34)
CINZA = (110, 105, 98)
_D = config.FONTES_DIR
# (familia, idx) -> (arquivo, peso)   idx: sans 1=bold 10=medium 7=light; serifa 0=regular 1=bold 2=italico
_MAPA = {('sans', 1): ('InterTight.ttf', 700), ('sans', 10): ('InterTight.ttf', 560), ('sans', 7): ('InterTight.ttf', 300),
         ('sans', 0): ('InterTight.ttf', 400), ('serifa', 0): ('LibreBaskerville.ttf', 400),
         ('serifa', 1): ('LibreBaskerville.ttf', 700), ('serifa', 2): ('LibreBaskerville-Italic.ttf', 400)}

@functools.lru_cache(maxsize=64)
def f(path, tam, idx=0):
    arq, peso = _MAPA[(path, idx)]
    if not os.path.exists(f'{_D}/{arq}'):
        raise FileNotFoundError(f'Fonte nao encontrada: {_D}/{arq}. Ponha os arquivos de fonte em {_D} '
                                f'(rode restaurar_assets.sh desta receita; ver ASSETS-NO-ACERVO.md).')
    fo = ImageFont.truetype(f'{_D}/{arq}', tam)
    try: fo.set_variation_by_axes([peso])
    except Exception: pass
    return fo

def papel(seed):
    rng = np.random.default_rng(seed)
    base = np.ones((PH, PW, 3), np.float32) * np.array([0.975, 0.965, 0.945], np.float32)
    fibra = cv2.GaussianBlur(rng.standard_normal((PH, PW)).astype(np.float32), (0, 0), 1.2) * 0.012
    manchas = cv2.GaussianBlur(rng.standard_normal((PH // 8, PW // 8)).astype(np.float32), (0, 0), 6)
    manchas = cv2.resize(manchas, (PW, PH)) * 0.02
    return np.clip(base + (fibra + manchas)[..., None], 0, 1)

def paragrafo(d, x, y, texto, fonte, larg, cor=TINTA, entre=1.45):
    palavras = texto.split(); linha = ''
    for p in palavras:
        teste = (linha + ' ' + p).strip()
        if d.textlength(teste, font=fonte) > larg:
            d.text((x, y), linha, font=fonte, fill=cor); y += int(fonte.size * entre); linha = p
        else:
            linha = teste
    if linha: d.text((x, y), linha, font=fonte, fill=cor); y += int(fonte.size * entre)
    return y

def logo(d, x, y):
    # monograma generico: dois aneis + filete
    d.ellipse((x, y, x + 64, y + 64), outline=(150, 118, 62), width=4)
    d.ellipse((x + 16, y + 16, x + 48, y + 48), outline=(150, 118, 62), width=3)

def finalizar(img_pil, desfocar=()):
    a = np.asarray(img_pil, np.float32) / 255
    for (x0, y0, x1, y1) in desfocar:
        a[y0:y1, x0:x1] = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 9)
    return a

def carta(seed=3):
    """carta da seguradora: numeros de apolice, sinistro, data, telefone e valor (desfocado)"""
    base = (papel(seed) * 255).astype(np.uint8)
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    M = 110; marcas = {}
    logo(d, M, 100)
    d.text((M + 90, 104), 'CLAIMS DEPARTMENT', font=f(HN, 30, 10), fill=TINTA)
    d.text((M + 90, 146), 'Life & Health Benefits', font=f(HN, 24, 7), fill=CINZA)
    d.line((M, 205, PW - M, 205), fill=(150, 118, 62), width=2)
    fb = f(BASK, 30); fbb = f(BASK, 30, 1)
    y = 250
    d.text((PW - M, y), 'March 14, 2024', font=fb, fill=TINTA, anchor='ra'); marcas['data'] = (PW - M - 230, y - 6, PW - M + 6, y + 40)
    y = 330
    for rot, val, nome in [('Policy Number:', 'LT-7401-2236', 'apolice'), ('Claim Number:', 'CL-5821-047', 'sinistro')]:
        d.text((M, y), rot, font=fbb, fill=TINTA)
        x2 = M + int(max(d.textlength(r_, font=fbb) for r_ in ('Policy Number:', 'Claim Number:'))) + 18
        d.text((x2, y), val, font=fb, fill=TINTA)
        marcas[nome] = (x2 - 10, y - 6, x2 + int(d.textlength(val, font=fb)) + 12, y + 40); y += 52
    y += 40
    d.text((M, y), 'RE: Notice of Claim Determination', font=fbb, fill=TINTA); y += 80
    d.text((M, y), 'Dear Policyholder,', font=fb, fill=TINTA); y += 64
    y = paragrafo(d, M, y, 'We have completed the review of the claim submitted under the policy referenced above. '
                  'Based on the information provided and the terms of your coverage, the benefit described '
                  'below has been approved for payment.', fb, PW - 2 * M)
    y += 36
    d.text((M, y), 'Payment Amount:', font=fbb, fill=TINTA)
    xv = M + int(max(d.textlength(r_, font=fbb) for r_ in ('Payment Amount:', 'Payment Method:'))) + 22
    d.text((xv, y), '$ 148,500.00', font=f(BASK, 34, 1), fill=TINTA)
    desf = [(xv + 20, y - 4, xv + int(d.textlength('$ 148,500.00', font=f(BASK, 34, 1))) + 6, y + 46)]
    marcas['valor'] = (M - 12, y - 8, xv + int(d.textlength('$ 148,500.00', font=f(BASK, 34, 1))) + 14, y + 46); y += 58
    d.text((M, y), 'Payment Method:', font=fbb, fill=TINTA); d.text((xv, y), 'Direct deposit', font=fb, fill=TINTA); y += 90
    y = paragrafo(d, M, y, 'If you have any questions regarding this notice, please contact our Claims Department at',
                  fb, PW - 2 * M)
    tel = '1-800-555-0142'
    d.text((M, y), tel, font=fbb, fill=TINTA)
    marcas['telefone'] = (M - 10, y - 6, M + int(d.textlength(tel, font=fbb)) + 12, y + 40)
    d.text((M + int(d.textlength(tel, font=fbb)), y), ', Monday through Friday, 8 a.m. to 6 p.m.', font=fb, fill=TINTA)
    y += 120
    d.text((M, y), 'Sincerely,', font=fb, fill=TINTA); y += 70
    d.text((M, y), 'Claims Review Team', font=f(BASK, 30, 2), fill=TINTA)
    d.text((M, PH - 90), 'This notice was generated for the policyholder named in our records.', font=f(HN, 20, 7), fill=CINZA)
    return finalizar(im, desf), marcas

def apolice(seed=7):
    base = (papel(seed) * 255).astype(np.uint8)
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    M = 110; marcas = {}
    logo(d, M, 96)
    d.text((M + 90, 100), 'LIFE INSURANCE POLICY', font=f(HN, 34, 1), fill=TINTA)
    d.text((M + 90, 146), 'Policy Provisions', font=f(HN, 24, 7), fill=CINZA)
    d.line((M, 205, PW - M, 205), fill=(150, 118, 62), width=2)
    fb = f(BASK, 28); fh = f(HN, 28, 1)
    y = 250
    secoes = [
        ('Section 5. Premium Payments',
         'Premiums are payable on or before each due date. A grace period of 31 days is allowed for the payment '
         'of each premium after the first.'),
        ('Section 6. Beneficiary',
         'The beneficiary is as named in the application unless later changed by written request of the owner.'),
        ('Section 7. Incontestability Period',
         'During the first two (2) years from the Policy Date, the Company may contest the validity of this policy '
         'based on a material misrepresentation in the application. After this period, the policy becomes '
         'incontestable, except for nonpayment of premium.'),
        ('Section 8. Claims',
         'Proof of claim must be provided in writing. Benefits are payable upon approval of the claim.'),
    ]
    for tit, txt in secoes:
        d.text((M, y), tit, font=fh, fill=TINTA)
        if tit.startswith('Section 7.'):
            x1 = M + int(d.textlength(tit, font=fh))
            marcas['titulo7'] = (M + int(d.textlength('Section 7. ', font=fh)) - 8, y - 6, x1 + 10, y + 40)
            marcas['secao7'] = (M - 30, y - 30, PW - M + 30, y + 330)
        y += 56
        y0 = y
        y = paragrafo(d, M, y, txt, fb, PW - 2 * M)
        if tit.startswith('Section 7.'):
            # "first two (2) years" fica na primeira linha do paragrafo
            pre = 'During the '
            xa = M + int(d.textlength(pre, font=fb)); xb = xa + int(d.textlength('first two (2) years', font=fb))
            marcas['dois_anos'] = (xa - 8, y0 - 6, xb + 8, y0 + 38)
        y += 44
    d.text((M, PH - 90), 'Form LP-100  |  Page 4 of 12', font=f(HN, 20, 7), fill=CINZA)
    return finalizar(im), marcas

if __name__ == '__main__':
    for nome, fn in [('carta', carta), ('apolice', apolice)]:
        a, m = fn()
        v = (a * 255).astype(np.uint8).copy()
        for k, (x0, y0, x1, y1) in m.items(): cv2.rectangle(v, (x0, y0), (x1, y1), (230, 60, 60), 2)
        cv2.imwrite(f'teste/doc_{nome}.jpg', v[..., ::-1]); print(nome, m)
