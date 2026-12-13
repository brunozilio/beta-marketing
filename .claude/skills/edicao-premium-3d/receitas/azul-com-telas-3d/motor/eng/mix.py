"""Mix do short: voz polida (POLIDOS) + trilha do Epidemic (normalizada, ducking, final da música no fim do vídeo)
+ efeitos nos eventos do roteiro. Níveis = receita validada do edit-premium e cliques de letra BEM baixos
(palavra-chave −36 dB, 1ª palavra da frase −52 dB). Master −14 LUFS, pico −1,2 dBTP.
uso: python mix.py NN  -> proj/<NN>/mix.wav"""
import os, re, sys, glob, random, subprocess, functools
import numpy as np
import base as B
import elems as E

def _raiz_projeto():
    """pasta que contém o .claude (raiz do projeto), procurando a partir deste arquivo e da pasta atual"""
    for d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        while True:
            if os.path.isdir(os.path.join(d, ".claude")): return d
            p = os.path.dirname(d)
            if p == d: break
            d = p
    return os.getcwd()

# pasta com sfx_kit/ e sfx_epidemic/: AZUL_SFX, senão <ACERVO>/edicao-premium-3d (ACERVO padrão = <raiz do projeto>/acervo)
_SKILL = os.environ.get("AZUL_SFX") or os.path.join(os.environ.get("ACERVO") or os.path.join(_raiz_projeto(), "acervo"),
                                                     "edicao-premium-3d")
KIT = os.path.join(_SKILL, "sfx_kit")                     # cliques de letra do edit-falando + whooshes (kit validado)
EPI = os.path.join(B.EDIT, "audio_lib", "sfx")            # efeitos Epidemic do projeto (se houver)
EPI2 = os.path.join(_SKILL, "sfx_epidemic")               # efeitos Epidemic da receita (pop Bubbly, impactos...)
MUS = os.path.join(B.EDIT, "audio_lib", "music")

# ---------------------------------------------------------------- níveis (dB). Ganho direto = kit; ALVO = pico RMS 1 ms
# efeitos -3 dB em geral; swoosh da tela 3D e impactos das letras 3D -5 dB; trilha -2 dB
SFX_DB = -3.0
WHOOSH_CAMERA_DB = -12.9 + SFX_DB  # best_whoosh no meio de cada movimento rápido de câmera
WHOOSH_CENA_DB = -26.8 + SFX_DB    # whoosh suave na entrada e na saída das telas cheias
INICIO_DB, FINAL_DB = -9.9 + SFX_DB, -15.8 + SFX_DB  # flash no começo; "acute whoosh" com o FIM do arquivo no último quadro
ALVO = {"key": -36.0 + SFX_DB, "frase": -52.0 + SFX_DB, "pop": -38.0, "impact": -20.0, "papel": -25.0 + SFX_DB,
        "ding": -27.0 + SFX_DB, "riser": -22.0 + SFX_DB, "boom": -18.0 + SFX_DB, "swoosh": -27.0}
TP_SHORT = {}        # {NN: -1.6} se o audio_qa acusar true peak acima de -1,0 dBTP nesse short (padrão -1,2)
SEM_SUBIDA = set()   # {NN}: short cujo mix o usuário JÁ aprovou sem a subida da introdução (fica idêntico)
TRILHA_REF_LUFS, TRILHA_DB = -15.3, -15.0          # 5 dB abaixo da receita
# letreiros = RECEITA DO EDIT-FALANDO (skill edit-falando, motor/mix.py), o mesmo do
# Edit Premium do edit-falando: um clique por linha, alternando os 3 do kit sem repetir seguido (1o estalo do
# snap, clique de mouse, enter), o estalo no quadro da entrada; 'forte' na linha grande, 'leve' nas pequenas; SEM brilho
# (ele só existe nas palavras atrás da cabeça) e sem swish. Níveis do edit-falando com o -3 dB de efeitos deste projeto.
ALVO_LETRA = {"forte": -29.2 + SFX_DB, "leve": -46.1 + SFX_DB}     # pico RMS de 1 ms do clique
VARIACOES = ["t_snap1", "t_mouse", "t_enter"]
# pop do emblema (casa/anel), bem baixo: UM pop-up curto e limpo, sempre o mesmo (Epidemic 'UI Buttons, Bubbly, Select', 7cce069c)
TIPO_ARQ = {"pop": ["popup_c_Bubbly"], "impact": ["impact_1", "impact_2"], "papel": ["papel"],
            "ding": ["ding_1"], "riser": ["riser"], "boom": ["boom"], "swoosh": ["swoosh_1"]}

def arquivo(nome):
    for d in (KIT, EPI, EPI2):
        a = sorted(glob.glob(os.path.join(d, nome + ".*")))
        if a: return a[0]
    raise FileNotFoundError(f"efeito sonoro '{nome}' não encontrado em {KIT}, {EPI} nem {EPI2}: copie os SFX da pasta de "
                            "ativos (acervo/edicao-premium-3d/sfx_kit e sfx_epidemic) ou aponte AZUL_SFX para a pasta que os contém")

@functools.lru_cache(maxsize=64)
def medir(nome):
    """(pico RMS 1 ms dB, início do estalo s, instante do pico s, duração s)"""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arquivo(nome), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                                     capture_output=True).stdout, np.int16).astype(float) / 32768
    e = np.array([np.sqrt((x[i * 48:(i + 1) * 48] ** 2).mean()) for i in range(len(x) // 48)])
    ed = 20 * np.log10(e + 1e-9)
    ini = next(i for i in range(len(ed)) if ed[i] > ed.max() - 20) / 1000.0
    return float(ed.max()), ini, float(np.argmax(ed)) / 1000.0, len(x) / 48000.0

def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(v[-1]) if v else TRILHA_REF_LUFS

def eventos(R, dur):
    """lista (arquivo, t, ganho dB, alinhamento) a partir do roteiro já finalizado"""
    sfx, rnd, ult = [], random.Random(7), None
    # letreiros: clique na entrada de cada linha; palavra-chave (linha grande) −36, 1ª linha do bloco −52, resto mudo
    linhas = [el for el in R.elementos if isinstance(el, E.Linha)]
    for c in R.cenas: linhas += [el for el in c.elementos if isinstance(el, E.Linha)]
    blocos = {}                                        # linhas do mesmo lock-up saem juntas (mesmo t1)
    for l in linhas:
        if l.itens: blocos.setdefault(round(l.t1, 2), []).append(l)
    for bl in blocos.values():
        bl.sort(key=lambda l: l.itens[0][1])
        for i, l in enumerate(bl):
            chave = l.estilo in ("black", "bold") and l.tam >= 110
            papel = "key" if chave else ("frase" if i == 0 else None)
            if papel is None: continue
            t = l.itens[0][1]
            v = rnd.choice([x for x in VARIACOES if x != ult]); ult = v
            sfx.append((v, t, ALVO_LETRA["forte" if papel == "key" else "leve"] - medir(v)[0], "estalo"))
    # telas cheias: whoosh suave na entrada e na saída
    bordas = []
    for c in R.cenas:
        sfx.append(("whoosh_a", c.t0, WHOOSH_CENA_DB, "pico")); bordas.append(c.t0)
        if c.t1 < dur - 0.2: sfx.append(("whoosh_b", c.t1, WHOOSH_CENA_DB, "pico")); bordas.append(c.t1)
    # câmera: movimentos rápidos (≤ 1,2 s) ganham o best_whoosh no meio
    for mv in getattr(R.cam, "moves", []) or []:
        t0, d = mv[0], mv[1]
        if len(mv) > 3 and mv[3] == "suave": continue  # destaque: o roteiro já põe um whoosh suave no meio
        if d <= 1.2: sfx.append(("best_whoosh", t0 + d / 2, WHOOSH_CAMERA_DB, "pico"))
    # pontuais do roteiro
    cont = {}
    for t, tipo, g in sorted(R.sons):
        if tipo == "txt_entrada": continue             # sem swish de entrada
        if tipo in ("txt_forte", "txt_leve", "txt_key", "txt_frase", "txt_linha"):   # clique do edit-falando, alternando
            v = rnd.choice([x for x in VARIACOES if x != ult]); ult = v
            papel = "forte" if tipo in ("txt_forte", "txt_key") else "leve"
            sfx.append((v, t, ALVO_LETRA[papel] + g - medir(v)[0], "estalo"))
            continue
        if tipo == "whoosh":
            if any(abs(t - b) < 0.08 for b in bordas): continue
            sfx.append(("whoosh_a", t, WHOOSH_CENA_DB + g, "pico")); continue
        lst = TIPO_ARQ.get(tipo)
        if not lst: print("AVISO som sem arquivo:", tipo); continue
        k = cont.get(tipo, 0); cont[tipo] = k + 1
        nm = lst[k % len(lst)]
        sfx.append((nm, t, ALVO[tipo] + g - medir(nm)[0], "pico" if tipo != "riser" else "fim"))
    sfx.append(("inicio_flash", 0.0, INICIO_DB, "inicio"))
    sfx.append(("final_acute", dur, FINAL_DB, "fim"))
    # o pop do emblema toca SOZINHO: tira clique/brilho/swish de letra que caem junto (+-0,18 s), senão vira uma salada
    # de sons no aparecimento da casa e do anel
    pops = [t for nm, t, _, _ in sfx if nm in TIPO_ARQ["pop"]]
    letra = set(VARIACOES)
    sfx = [x for x in sfx if not (x[0] in letra and any(abs(x[1] - tp) < 0.18 for tp in pops))]
    return sfx

def inicio_auto(path, dur, d_tri, cauda=2.0):
    """o edit da Epidemic tem vídeo + 15 s e o final musical (decay) nesses 15 s extras: escolhe o início para o
    CORPO da música acabar 'cauda' s antes do fim do vídeo (o decaimento natural fecha o CTA, regra 'vai até o fim')"""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                                     capture_output=True).stdout, np.int16).astype(float) / 32768
    blk = 2000
    env = np.array([20 * np.log10(np.sqrt((x[i:i + blk] ** 2).mean()) + 1e-9) for i in range(0, len(x) - blk, blk)])
    # corpo = parte FORTE da música (p75): com a mediana, a cauda que já cai conta como corpo e o clímax vem
    # cedo, deixando o CTA quase sem trilha (faixa cinematográfica com build + clímax + decaimento)
    env = np.convolve(env, np.ones(4) / 4, mode="same")      # janelas de 1 s: um pico isolado na cauda não conta
    corpo = np.percentile(env[: max(4, len(env) - 32)], 85)
    vivos = np.nonzero(env >= corpo - 6)[0]
    t_e = (vivos[-1] + 1) * blk / 8000 if len(vivos) else d_tri
    return float(min(max(0.0, t_e - (dur - cauda)), max(0.0, d_tri - dur)))

def subida_intro(path, ini, dur, saida, folga=4.0, teto=10.0, sr=48000):
    """trilha cinematográfica com introdução longa e baixa deixa o GANCHO sem música (os 10 primeiros segundos
    6-13 dB abaixo do resto). Como um editor no fader: na introdução, enquanto o nível (janela
    de 3 s) fica mais de 'folga' dB abaixo da média da trilha no vídeo, sobe até 'teto' dB; quando o corpo entra o ganho
    desce suave a 0 (corpo, clímax e final intocados). Grava o trecho já cortado em 'saida'; devolve o maior ganho."""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", path,
                                      "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout,
                      np.float32).reshape(-1, 2).astype(np.float64)
    blk = sr // 2
    nb = len(x) // blk
    pot = np.array([(x[k * blk:(k + 1) * blk] ** 2).mean() + 1e-12 for k in range(nb)])
    nivel = 10 * np.log10(np.convolve(pot, np.ones(6) / 6, mode="same"))              # janela de 3 s
    util = pot[: max(1, nb - 8)]                                                        # sem os 4 s finais (decaimento)
    alvo = 10 * np.log10(util.mean()) - folga
    # o corpo entrou quando o nível FICA no alvo por 2 s (um ataque forte no 1o meio segundo não conta, #16)
    corpo = next((k for k in range(nb) if np.all(nivel[k:k + 4] >= alvo)), nb)
    g = np.zeros(nb)
    g[:corpo] = np.clip(alvo - nivel[:corpo], 0, teto)
    if corpo < nb: g[corpo:min(nb, corpo + 3)] = np.linspace(g[corpo - 1] if corpo else 0, 0, min(nb, corpo + 3) - corpo + 1)[1:]
    g = np.convolve(np.pad(g, 4, mode="edge"), np.ones(5) / 5, mode="same")[4:-4]      # sem degrau (média de 2,5 s)
    if corpo < nb: g[corpo + 3:] = 0.0
    # NO MEIO não mexe: quedas curtas de 1-2 s (fim de frase) são dinâmica da música; preencher pede
    # ganho rápido que bombeia. Pausa ESTRUTURAL longa se resolve no edit do Epidemic (AVOID).
    tg = (np.arange(nb) + 0.5) * blk
    ganho = 10 ** (np.interp(np.arange(len(x)), tg, g) / 20)
    y = (x * ganho[:, None]).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", saida], input=y.tobytes(), check=True)
    return float(g.max()) if nb else 0.0

def conferir_fim(path, ini, dur):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                                     capture_output=True).stdout, np.int16).astype(float) / 32768
    x = x[int(ini * 8000):]
    db = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * 8000):int(b * 8000)] ** 2).mean()) + 1e-9)
    corpo = np.median([db(s, s + 1) for s in np.arange(1, max(2, dur - 4), 1)])
    ruins = [s for s in np.arange(max(0, dur - 6), dur - 2, 1.0) if db(s, s + 1) < corpo - 9]
    print(f"AVISO TRILHA: cai antes do fim ({ruins[0]:.0f}s)" if ruins else "trilha vai até o fim: ok")

def mixar(n, R=None):
    if R is None:                                      # (não usar 'import render': o _EDIT tem outro render.py)
        import importlib
        sys.path.insert(0, os.path.join(B.MOTION, "roteiros"))
        R = importlib.import_module(f"r{n:02d}").montar()
    dur = B.n_quadros(n) / B.FPS
    voz = glob.glob(os.path.join(B.EDIT, "audio", f"{n:02d}_*.wav"))[0]
    tri = glob.glob(os.path.join(MUS, f"{n:02d}_*.wav"))[0]
    d_tri = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tri],
                                 capture_output=True, text=True).stdout)
    ini = getattr(R, "trilha_inicio", None)
    if ini is None: ini = inicio_auto(tri, dur, d_tri)              # o FINAL da música cai no fim do vídeo
    conferir_fim(tri, ini, dur)
    g_tri = TRILHA_DB + getattr(R, "trilha_db", 0.0) + (TRILHA_REF_LUFS - lufs(tri))
    pre = os.path.join(B.pasta(n), "trilha_pre.wav")              # trecho do vídeo, com a introdução levantada
    sobe = subida_intro(tri, ini, dur, pre, teto=0.0 if n in SEM_SUBIDA else 10.0)
    sfx = eventos(R, dur)
    nomes = sorted({s[0] for s in sfx})
    ins = ["-i", voz, "-i", pre]
    for nm in nomes: ins += ["-i", arquivo(nm)]
    idx = {nm: k + 2 for k, nm in enumerate(nomes)}
    fil = ["[0:a]aresample=48000,highpass=f=70,acompressor=threshold=0.10:ratio=2:attack=8:release=160:makeup=1.3,asplit=2[voz][sc]",
           f"[1:a]asetpts=PTS-STARTPTS,aresample=48000,volume={g_tri:.2f}dB,afade=t=in:d=0.6,"
           f"afade=t=out:st={dur - 1.2:.3f}:d=1.2,atrim=0:{dur:.3f}[mus0]",
           "[mus0][sc]sidechaincompress=threshold=0.035:ratio=5:attack=40:release=650:makeup=1[mus]"]
    labels = ["[voz]", "[mus]"]
    for nm in nomes:
        usos = [s for s in sfx if s[0] == nm]
        _, ini_e, t_pico, d = medir(nm)
        cps = [f"[{nm}_{j}]" for j in range(len(usos))]
        fil.append(f"[{idx[nm]}:a]aresample=48000,asplit={len(usos)}" + "".join(cps) if len(usos) > 1
                   else f"[{idx[nm]}:a]aresample=48000,anull{cps[0]}")
        for j, (_, t, g, al) in enumerate(usos):
            off = {"estalo": ini_e, "pico": t_pico, "inicio": 0.0, "fim": d}[al]
            ms = max(0, int(round((t - off) * 1000)))
            fil.append(f"{cps[j]}volume={g:.2f}dB,adelay={ms}|{ms}[s_{nm}_{j}]"); labels.append(f"[s_{nm}_{j}]")
    fil.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{dur:.3f}[pre]")
    pasta = B.pasta(n)
    out = os.path.join(pasta, "mix.wav")

    def rodar(master, saida):
        script = os.path.join(pasta, "mix_filtro.txt")
        open(script, "w", encoding="utf-8").write(";\n".join(fil + [master]))
        r = subprocess.run(["ffmpeg", "-hide_banner", "-y"] + ins + ["-/filter_complex", script, "-map", "[out]"] + saida,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode: raise RuntimeError(r.stderr[-2000:])
        return r.stderr
    # master em 2 passadas: a passada única do loudnorm ficava até 1,5 LU abaixo de -14 em vídeo curto
    # teto de true peak: o AAC sobe o pico entre amostras ~0,3 dB (mirar -1,2 para medir até -1,0 no arquivo)
    import json
    tp = TP_SHORT.get(n, -1.2)
    m = json.loads(re.findall(r"\{[^{}]*\}", rodar(f"[pre]loudnorm=I=-14:TP={tp}:LRA=11:print_format=json[out]",
                                                    ["-f", "null", "-"]))[-1])
    rodar(f"[pre]loudnorm=I=-14:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true[out]",
          ["-ar", "48000", "-c:a", "pcm_s24le", out])
    print(f"mix #{n:02d}: trilha {os.path.basename(tri)} desde {ini:.1f}s ({g_tri:+.1f} dB, intro +{sobe:.1f} dB), "
          f"{len(sfx)} efeitos -> {out}")
    return out

if __name__ == "__main__":
    mixar(int(sys.argv[1]))
