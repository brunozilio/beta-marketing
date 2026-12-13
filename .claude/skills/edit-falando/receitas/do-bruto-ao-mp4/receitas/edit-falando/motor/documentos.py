# Documentos ficticios em portugues para as telas cheias (mesa vista de cima).
# Marca generica (troque pelo nome do usuario so se ele pedir), numeros ficticios, valores sensiveis desfocados.
# Nunca imitar marca, banco, aplicativo ou jornal real.
#
# Cada funcao devolve (rgb float 0-1, marcas) onde marcas = {nome: (x0, y0, x1, y1)} em px do documento.
# As marcas servem para o marca-texto (Camada(..., marca_texto=[('valor', t0, dur)])) e para mirar a camera
# (camada.marca_mundo(t, 'valor')).
#
#   recibo     recibo de pagamento         marcas: data, numero, valor, descricao, assinatura
#   contrato   contrato de prestacao       marcas: titulo, partes, clausula, prazo, assinatura
#   conversa   print de conversa           marcas: msg1, msg2, msg3, msg4 (balao inteiro)
#   planilha   planilha de resultado       marcas: titulo, destaque (linha), total, grafico
#   carta      carta formal                marcas: data, assunto, trecho, assinatura
#
# Para mudar textos, crie no roteiro.py:  DOCUMENTOS = {'meu_recibo': lambda: D.recibo(valor='R$ 2.300,00')}
# (import documentos as D) e use ('doc', 'meu_recibo') na Camada.
# Fontes: so as do pacote (Inter Tight e Libre Baskerville, OFL). Rodam em qualquer sistema.
import functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import config

PW, PH = 1275, 1650                    # folha A4/carta em ~150 dpi
TINTA = (38, 36, 34)
CINZA = (110, 105, 98)
LINHA = (200, 194, 184)
ACENTO = (150, 118, 62)                # dourado escuro (le bem sobre papel)
MARCA = 'Empresa Exemplo'
_D = config.FONTES_DIR
_ARQ = {('sans', 700): 'InterTight.ttf', ('sans', 560): 'InterTight.ttf', ('sans', 400): 'InterTight.ttf',
        ('sans', 300): 'InterTight.ttf', ('serifa', 400): 'LibreBaskerville.ttf',
        ('serifa', 700): 'LibreBaskerville.ttf', ('serifa_it', 400): 'LibreBaskerville-Italic.ttf'}

@functools.lru_cache(maxsize=64)
def f(familia, tam, peso=400):
    fo = ImageFont.truetype(config.exigir_fonte(f'{_D}/{_ARQ[(familia, peso)]}'), tam)
    try: fo.set_variation_by_axes([peso])
    except Exception: pass
    return fo

def papel(seed, w=PW, h=PH, cor=(0.975, 0.965, 0.945)):
    rng = np.random.default_rng(seed)
    base = np.ones((h, w, 3), np.float32) * np.array(cor, np.float32)
    fibra = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2) * 0.012
    manchas = cv2.GaussianBlur(rng.standard_normal((h // 8, w // 8)).astype(np.float32), (0, 0), 6)
    manchas = cv2.resize(manchas, (w, h)) * 0.02
    return np.clip(base + (fibra + manchas)[..., None], 0, 1)

def paragrafo(d, x, y, texto, fonte, larg, cor=TINTA, entre=1.45):
    palavras = texto.split(); linha = ''
    for p in palavras:
        teste = (linha + ' ' + p).strip()
        if d.textlength(teste, font=fonte) > larg and linha:
            d.text((x, y), linha, font=fonte, fill=cor); y += int(fonte.size * entre); linha = p
        else:
            linha = teste
    if linha: d.text((x, y), linha, font=fonte, fill=cor); y += int(fonte.size * entre)
    return y

def logo(d, x, y, cor=ACENTO):
    """monograma generico: dois aneis"""
    d.ellipse((x, y, x + 64, y + 64), outline=cor, width=4)
    d.ellipse((x + 16, y + 16, x + 48, y + 48), outline=cor, width=3)

def cabecalho(d, M, titulo, sub, marca):
    logo(d, M, 100)
    d.text((M + 90, 102), titulo, font=f('sans', 32, 700), fill=TINTA)
    d.text((M + 90, 146), sub or marca, font=f('sans', 24, 300), fill=CINZA)
    d.line((M, 205, PW - M, 205), fill=ACENTO, width=2)

def caixa(d, txt, fonte, x, y, folga=10, alto=None):
    """retangulo (x0, y0, x1, y1) em volta de um texto escrito em (x, y)"""
    w = int(d.textlength(txt, font=fonte))
    return (x - folga, y - 6, x + w + folga, y + (alto or int(fonte.size * 1.35)))

def finalizar(img_pil, desfocar=()):
    a = np.asarray(img_pil, np.float32) / 255
    for (x0, y0, x1, y1) in desfocar:
        a[y0:y1, x0:x1] = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 9)
    return a

# ------------------------------------------------------------------ recibo
def recibo(seed=3, marca=MARCA, numero='0427', data='14 de março de 2026', pagador='Cliente Exemplo',
           valor='R$ 4.800,00', descricao='Prestação de serviços de consultoria referente ao mês de março.',
           desfocar_valor=True):
    im = Image.fromarray((papel(seed) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    M = 110; marcas = {}
    cabecalho(d, M, 'RECIBO DE PAGAMENTO', marca, marca)
    fb, fbb = f('serifa', 30), f('serifa', 30, 700)
    y = 250
    d.text((M, y), f'Nº {numero}', font=fbb, fill=TINTA); marcas['numero'] = caixa(d, f'Nº {numero}', fbb, M, y)
    d.text((PW - M, y), data, font=fb, fill=TINTA, anchor='ra')
    wd = int(d.textlength(data, font=fb)); marcas['data'] = (PW - M - wd - 10, y - 6, PW - M + 10, y + 40)
    y = 360
    d.text((M, y), 'Valor', font=f('sans', 26, 560), fill=CINZA); y += 44
    fv = f('serifa', 64, 700)
    d.text((M, y), valor, font=fv, fill=TINTA)
    marcas['valor'] = caixa(d, valor, fv, M, y, 14, 86)
    desf = [(M + 4, y - 2, M + int(d.textlength(valor, font=fv)) + 8, y + 84)] if desfocar_valor else []
    y += 150
    y = paragrafo(d, M, y, f'Recebemos de {pagador} a importância acima, referente a:', fb, PW - 2 * M) + 16
    y0 = y
    y = paragrafo(d, M, y, descricao, f('serifa_it', 30), PW - 2 * M)
    marcas['descricao'] = (M - 12, y0 - 8, PW - M + 12, y + 4)
    y += 40
    for rot, val in (('Forma de pagamento', 'Transferência bancária'), ('Emitente', marca),
                     ('CNPJ', '00.000.000/0001-00')):
        d.text((M, y), rot, font=f('sans', 24, 560), fill=CINZA)
        d.text((M + 360, y), val, font=fb, fill=TINTA); y += 56
    y = PH - 330
    d.line((M + 380, y, PW - M - 380, y), fill=TINTA, width=2)
    d.text((PW // 2, y + 18), marca, font=f('serifa_it', 28), fill=TINTA, anchor='ma')
    d.text((PW // 2, y + 60), 'Assinatura do emitente', font=f('sans', 22, 300), fill=CINZA, anchor='ma')
    marcas['assinatura'] = (M + 360, y - 70, PW - M - 360, y + 100)
    d.text((M, PH - 90), 'Documento fictício para fins de demonstração.', font=f('sans', 20, 300), fill=CINZA)
    return finalizar(im, desf), marcas

# ------------------------------------------------------------------ contrato
def contrato(seed=7, marca=MARCA, contratante='Cliente Exemplo', prazo='12 (doze) meses',
             clausula=('O CONTRATADO se compromete a entregar os serviços descritos no Anexo I dentro do prazo '
                       'combinado, com padrão de qualidade previamente aprovado pelo CONTRATANTE.')):
    im = Image.fromarray((papel(seed) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    M = 110; marcas = {}
    cabecalho(d, M, 'CONTRATO DE PRESTAÇÃO', 'de serviços  |  ' + marca, marca)
    fb, fh = f('serifa', 27), f('sans', 27, 700)
    y = 245
    marcas['titulo'] = caixa(d, 'CONTRATO DE PRESTAÇÃO', f('sans', 32, 700), M + 90, 102)
    y0 = y
    y = paragrafo(d, M, y, f'Pelo presente instrumento, de um lado {marca}, doravante CONTRATADO, e de outro '
                  f'{contratante}, doravante CONTRATANTE, têm entre si justo e contratado o seguinte:', fb, PW - 2 * M)
    marcas['partes'] = (M - 12, y0 - 8, PW - M + 12, y)
    y += 30
    secoes = [('Cláusula 1ª. Do objeto', clausula),
              ('Cláusula 2ª. Do prazo', f'O presente contrato vigora por {prazo}, contados da data de assinatura, '
                                        'podendo ser renovado por acordo entre as partes.'),
              ('Cláusula 3ª. Do pagamento', 'Os valores e as condições de pagamento constam do Anexo II.'),
              ('Cláusula 4ª. Da rescisão', 'Qualquer das partes pode rescindir este contrato mediante aviso '
                                           'prévio por escrito de 30 (trinta) dias.')]
    for k, (tit, txt) in enumerate(secoes):
        d.text((M, y), tit, font=fh, fill=TINTA); y += 50
        yt = y
        y = paragrafo(d, M, y, txt, fb, PW - 2 * M)
        if k == 0: marcas['clausula'] = (M - 14, yt - 8, PW - M + 14, y + 2)
        if k == 1:
            pre = 'O presente contrato vigora por '
            xa = M + int(d.textlength(pre, font=fb)); xb = xa + int(d.textlength(prazo, font=fb))
            marcas['prazo'] = (xa - 8, yt - 6, xb + 8, yt + 38)
        y += 34
    y = PH - 300
    for i, quem in enumerate(('CONTRATADO', 'CONTRATANTE')):
        x0 = M + i * (PW - 2 * M) // 2 + 20; x1 = x0 + (PW - 2 * M) // 2 - 80
        d.line((x0, y, x1, y), fill=TINTA, width=2)
        d.text(((x0 + x1) // 2, y + 16), quem, font=f('sans', 22, 560), fill=CINZA, anchor='ma')
    marcas['assinatura'] = (M, y - 80, PW - M, y + 60)
    d.text((M, PH - 90), 'Documento fictício para fins de demonstração  |  Página 1 de 3', font=f('sans', 20, 300), fill=CINZA)
    return finalizar(im), marcas

# ------------------------------------------------------------------ print de conversa
def conversa(seed=5, contato='Cliente', mensagens=None, hora='09:41'):
    """print de conversa de celular, visual neutro (nao imita aplicativo real).
    mensagens = [(lado, texto, hora)] com lado 'eu' ou 'outro'."""
    mensagens = mensagens or [('outro', 'Oi! Vi o vídeo que você postou ontem.', '09:12'),
                              ('outro', 'Quanto custa pra fazer um igual pra minha empresa?', '09:12'),
                              ('eu', 'Oi! Te mando a proposta ainda hoje.', '09:30'),
                              ('outro', 'Fechado. Pode começar semana que vem?', '09:41')]
    W, H = 900, 1600
    base = np.ones((H, W, 3), np.float32) * np.array([0.955, 0.958, 0.965], np.float32)
    rng = np.random.default_rng(seed)
    base += cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.0)[..., None] * 0.004
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    marcas = {}
    d.text((50, 34), hora, font=f('sans', 30, 560), fill=TINTA)
    d.rectangle((0, 100, W, 230), fill=(250, 250, 252))
    d.line((0, 230, W, 230), fill=(222, 224, 230), width=2)
    d.ellipse((60, 122, 146, 208), fill=(196, 202, 214))
    d.text((103, 165), contato[:1].upper(), font=f('sans', 40, 700), fill=(250, 250, 252), anchor='mm')
    d.text((170, 128), contato, font=f('sans', 36, 700), fill=TINTA)
    d.text((170, 176), 'online', font=f('sans', 24, 300), fill=CINZA)
    y = 290; fm = f('sans', 34, 400); fh = f('sans', 20, 400)
    for k, (lado, txt, hr) in enumerate(mensagens):
        linhas = []; lin = ''
        for p in txt.split():
            t2 = (lin + ' ' + p).strip()
            if d.textlength(t2, font=fm) > 560 and lin: linhas.append(lin); lin = p
            else: lin = t2
        if lin: linhas.append(lin)
        lw = max(d.textlength(l, font=fm) for l in linhas)
        bw = int(lw + 64 + 70); bh = int(len(linhas) * 46 + 50)
        x0 = W - 40 - bw if lado == 'eu' else 40
        cor = (214, 230, 255) if lado == 'eu' else (255, 255, 255)
        d.rounded_rectangle((x0 + 3, y + 4, x0 + bw + 3, y + bh + 4), 28, fill=(226, 228, 233))
        d.rounded_rectangle((x0, y, x0 + bw, y + bh), 28, fill=cor)
        for i, l in enumerate(linhas):
            d.text((x0 + 32, y + 20 + i * 46), l, font=fm, fill=TINTA)
        d.text((x0 + bw - 22, y + bh - 16), hr, font=fh, fill=CINZA, anchor='rs')
        marcas[f'msg{k + 1}'] = (x0 - 6, y - 6, x0 + bw + 6, y + bh + 6)
        y += bh + 26
    d.rounded_rectangle((30, H - 130, W - 30, H - 50), 40, fill=(255, 255, 255), outline=(222, 224, 230), width=2)
    d.text((80, H - 90), 'Mensagem', font=f('sans', 30, 300), fill=(160, 160, 168), anchor='lm')
    return finalizar(im), marcas

# ------------------------------------------------------------------ planilha de resultado
def planilha(seed=9, titulo='Resultado do trimestre', linhas=None, destaque=2, moeda='R$'):
    """planilha com tabela e grafico de barras. linhas = [(rotulo, valor_a, valor_b)] (ex.: mes, receita, custo)."""
    linhas = linhas or [('Janeiro', 18400, 12100), ('Fevereiro', 21900, 12800), ('Março', 34600, 13900)]
    W, H = 1500, 1100
    im = Image.fromarray((papel(seed, W, H, (0.985, 0.985, 0.98)) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    marcas = {}
    M = 80
    d.text((M, 70), titulo, font=f('sans', 46, 700), fill=TINTA)
    marcas['titulo'] = caixa(d, titulo, f('sans', 46, 700), M, 70)
    d.text((M, 136), 'Valores fictícios para demonstração', font=f('sans', 24, 300), fill=CINZA)
    cols = [('Mês', M), ('Receita', M + 330), ('Custos', M + 620), ('Resultado', M + 910)]
    y = 230
    d.rectangle((M - 20, y - 14, W - M + 20, y + 52), fill=(232, 228, 220))
    for nome, x in cols: d.text((x, y), nome, font=f('sans', 28, 700), fill=TINTA)
    y += 78
    fmt = lambda v: f'{moeda} {v:,.0f}'.replace(',', '.')
    tot = [0, 0]
    for i, (rot, a, b) in enumerate(linhas):
        if i == destaque:
            marcas['destaque'] = (M - 20, y - 14, W - M + 20, y + 52)
        d.text((cols[0][1], y), rot, font=f('sans', 30, 560), fill=TINTA)
        d.text((cols[1][1], y), fmt(a), font=f('sans', 30, 400), fill=TINTA)
        d.text((cols[2][1], y), fmt(b), font=f('sans', 30, 400), fill=TINTA)
        d.text((cols[3][1], y), fmt(a - b), font=f('sans', 30, 700), fill=(40, 110, 70) if a >= b else (160, 50, 40))
        d.line((M - 20, y + 58, W - M + 20, y + 58), fill=LINHA, width=1)
        tot[0] += a; tot[1] += b; y += 76
    d.text((cols[0][1], y + 6), 'Total', font=f('sans', 32, 700), fill=TINTA)
    tt = fmt(tot[0] - tot[1])
    d.text((cols[3][1], y + 6), tt, font=f('sans', 34, 700), fill=TINTA)
    marcas['total'] = caixa(d, tt, f('sans', 34, 700), cols[3][1], y + 6, 12)
    # grafico de barras (resultado por linha)
    gx0, gy1 = M + 40, H - 80; gh = 300
    vals = [a - b for _, a, b in linhas]; vmax = max(max(vals), 1)
    bw = 120; gap = 90
    for i, v in enumerate(vals):
        x = gx0 + i * (bw + gap); hgt = int(gh * max(v, 0) / vmax)
        cor = ACENTO if i == destaque else (170, 165, 158)
        d.rectangle((x, gy1 - hgt, x + bw, gy1), fill=cor)
        d.text((x + bw // 2, gy1 + 12), linhas[i][0][:3], font=f('sans', 24, 560), fill=CINZA, anchor='ma')
    d.line((gx0 - 20, gy1, gx0 + len(vals) * (bw + gap), gy1), fill=TINTA, width=2)
    marcas['grafico'] = (gx0 - 30, gy1 - gh - 20, gx0 + len(vals) * (bw + gap), gy1 + 50)
    return finalizar(im), marcas

# ------------------------------------------------------------------ carta
def carta(seed=11, marca=MARCA, data='São Paulo, 14 de março de 2026', assunto='Confirmação de aprovação',
          destinatario='Prezado(a) cliente,',
          corpo=('Temos a satisfação de informar que a sua solicitação foi analisada e aprovada pela nossa equipe. '
                 'Os próximos passos e os prazos estão descritos no documento anexo.'),
          trecho='A partir desta data, o atendimento passa a ser prioritário.',
          assinatura='Equipe de Atendimento'):
    im = Image.fromarray((papel(seed) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    M = 110; marcas = {}
    cabecalho(d, M, marca.upper(), 'Atendimento ao cliente', marca)
    fb, fbb = f('serifa', 30), f('serifa', 30, 700)
    y = 250
    d.text((PW - M, y), data, font=fb, fill=TINTA, anchor='ra')
    wd = int(d.textlength(data, font=fb)); marcas['data'] = (PW - M - wd - 10, y - 6, PW - M + 10, y + 40)
    y = 360
    d.text((M, y), f'Assunto: {assunto}', font=fbb, fill=TINTA)
    marcas['assunto'] = caixa(d, f'Assunto: {assunto}', fbb, M, y)
    y += 90
    d.text((M, y), destinatario, font=fb, fill=TINTA); y += 64
    y = paragrafo(d, M, y, corpo, fb, PW - 2 * M) + 30
    yt = y
    y = paragrafo(d, M, y, trecho, f('serifa', 30, 700), PW - 2 * M)
    marcas['trecho'] = (M - 12, yt - 8, PW - M + 12, y + 2)
    y += 40
    y = paragrafo(d, M, y, 'Ficamos à disposição para qualquer dúvida pelos nossos canais de atendimento.', fb, PW - 2 * M)
    y += 90
    d.text((M, y), 'Atenciosamente,', font=fb, fill=TINTA); y += 70
    d.text((M, y), assinatura, font=f('serifa_it', 32), fill=TINTA)
    marcas['assinatura'] = caixa(d, assinatura, f('serifa_it', 32), M, y, 12)
    d.text((M, PH - 90), 'Documento fictício para fins de demonstração.', font=f('sans', 20, 300), fill=CINZA)
    return finalizar(im), marcas

MODELOS = {'recibo': recibo, 'contrato': contrato, 'conversa': conversa, 'planilha': planilha, 'carta': carta}

if __name__ == '__main__':
    # python <skill>/motor/documentos.py  -> teste/doc_<nome>.jpg com as marcas desenhadas (para conferir)
    import os
    os.makedirs(config.caminho('teste'), exist_ok=True)
    for nome, fn in MODELOS.items():
        a, m = fn()
        v = (a * 255).astype(np.uint8).copy()
        for k, (x0, y0, x1, y1) in m.items(): cv2.rectangle(v, (x0, y0), (x1, y1), (230, 60, 60), 2)
        p = config.caminho('teste', f'doc_{nome}.jpg')
        cv2.imwrite(p, v[..., ::-1]); print(p, sorted(m))
