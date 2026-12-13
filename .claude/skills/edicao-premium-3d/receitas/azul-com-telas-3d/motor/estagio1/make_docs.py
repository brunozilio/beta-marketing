"""POLIDOS/LEIA-ME.md + POLIDOS/CUTLIST.md (Portuguese docs; file names stay in English for)."""
import json, os, re, subprocess
from pathlib import Path
from spec import SHORTS, THEMES, SETUP, LANG

ROOT = Path(__file__).resolve().parent.parent   # <projeto> (scripts em <projeto>/_EDIT)
OUT = ROOT / "POLIDOS"
FPS = 24000 / 1001
edl = {r["n"]: r for r in json.load(open("edl.json", encoding="utf-8"))}

ASSUNTO = {
    1: "Comprou casa, casou, chegou bebê? Proteja o que mais importa (inglês)",
    2: "O mesmo roteiro do 01, em espanhol",
    3: "Parabéns pela primeira casa: como proteger o investimento (hipoteca)",
    4: "Doença, lesão ou diagnóstico ameaçam a casa; dado das execuções hipotecárias nos EUA",
    5: "Execuções hipotecárias: perder a casa por más decisões financeiras; quase metade é por problema médico",
    6: "Estresse constante é uma bomba silenciosa: infarto, AVC e as finanças (inglês)",
    7: "O mesmo roteiro do 06, em espanhol",
    8: "O estresse não se vê, mas cobra caro: quem cuida dos seus se você cair primeiro",
    9: "Você constrói para os outros: quem protege a sua casa se não puder trabalhar? (construção)",
    10: "O dono de negócio é o motor de tudo: benefício em vida protege renda, negócio e família",
    11: "A pergunta que o empresário evita: e se você não puder trabalhar amanhã?",
    12: "Para agentes: você protege os clientes, mas e você?",
    13: "Para agentes: soluções que funcionam × produtos vazios (recrutamento)",
    14: "Apólice não é comprar e esquecer: a revisão anual",
    15: "4 motivos para revisar a apólice todo ano",
    16: "Endereço antigo e beneficiários desatualizados: revise a apólice",
    17: "14 de fevereiro: amor que se demonstra e se protege",
    18: "O presente que não dá para embrulhar (datas comemorativas)",
}
SETUP_PT = {"couch_beige": "sofá · roupa bege · LED ciano", "couch_pink": "sofá · blusa rosa · LED magenta",
            "counter_pink": "bancada · blusa rosa · janela"}

def ltc_start(clip):
    x = (ROOT / os.environ.get("AZUL_BRUTOS", "Brutos") / f"{clip}M01.XML").read_text(encoding="utf-8")
    v = re.search(r'frameCount="0" value="(\d{8})"', x).group(1)
    ff, ss, mm, hh = int(v[0:2]), int(v[2:4]), int(v[4:6]), int(v[6:8])
    return ((hh * 60 + mm) * 60 + ss) * 24 + ff

def tc(frames):
    f = frames % 24; s = frames // 24
    return f"{s // 3600 % 24:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{f:02d}"

def mmss(sec):
    return f"{int(sec // 60)}:{sec % 60:05.2f}"

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())

rows, cut = [], [f"# CUTLIST · {ROOT.name} (polidos)\n",
                 "Texto final de cada short (para legenda) e os trechos usados de cada clipe original. "
                 "TC de origem = timecode gravado pela FX3 (23,976, NDF). Tempo no short em min:seg.\n"]
for s in SHORTS:
    r = edl[s["n"]]
    tag = f"{s['n']:02d}_{s['name']}"
    f = OUT / THEMES[s["theme"]] / f"{tag}.mp4"
    d = dur(f) if f.exists() else r["seconds"]
    lang = "ES" if LANG.get(s["name"]) == "es" else "EN"
    rows.append(f"| {s['n']:02d} | `{THEMES[s['theme']]}/{tag}.mp4` | {ASSUNTO[s['n']]} | {lang} | {mmss(d)} | {s['clip']} | {SETUP_PT[SETUP[s['clip']]]} | {len(r['intervals']) - 1} |")
    t0 = ltc_start(r["clip"])
    cut.append(f"\n## {s['n']:02d} · {s['name'].replace('_', ' ')}  ({lang}, {mmss(d)}, clipe {s['clip']})\n")
    cut.append(f"*Decupagem:* {s['note']}.\n")
    cut.append("**Texto final:** " + " ".join(iv["text"] for iv in r["intervals"]) + "\n")
    cut.append("| # | no short | TC origem (in → out) | trecho |\n|---|---|---|---|")
    acc = 0
    for k, iv in enumerate(r["intervals"]):
        a = acc / FPS; acc += iv["f1"] - iv["f0"]; b = acc / FPS
        txt = iv["text"] if len(iv["text"]) < 90 else iv["text"][:44] + " … " + iv["text"][-40:]
        cut.append(f"| {k + 1} | {mmss(a)} → {mmss(b)} | {tc(t0 + iv['f0'])} → {tc(t0 + iv['f1'])} | {txt} |")
    cut.append("")

leia = f"""# {ROOT.name} · POLIDOS

Os 18 shorts gravados em 27/01 (FX3, vertical 9:16, S-Log3), **decupados, cortados e com a cor aprovada**, separados por assunto.
É a base para a próxima etapa da edição: legenda, motion, trilha, mixagem final.

## Os 18 shorts

| # | arquivo | assunto | idioma | duração | clipe original | cenário | cortes |
|---|---|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

As pastas por tema: 01 casa e família · 02 estresse e saúde · 03 donos de negócio · 04 para agentes · 05 revisão de apólice · 06 datas comemorativas.
Os nomes de arquivo estão em inglês.

## O que foi feito

**Decupagem.** Cada roteiro foi gravado em um clipe com vários takes e paradas. De cada frase ficou o melhor take: a última versão aprovada pela direção no set, a fala no roteiro certo, sem tropeço.
Saíram os falsos começos, as palavras erradas, as conversas com a direção e as repetições. O que saiu de cada short está no CUTLIST.

**Corte pelo waveform, não pelo timestamp.**
- Cada corte cai em silêncio medido na energia do áudio (janelas de 10 ms; o estúdio tem ruído de fundo a −76 dB e a voz fica ~55 dB acima).
- O começo e o fim de cada palavra vêm da onda. A transcrição só serve para achar a palavra.
- Consoantes surdas finais ("s", "f", "th") e iniciais ("s", "h", "f") ficam protegidas.
- O ponto de corte cai num quadro inteiro dentro do silêncio, então imagem e áudio continuam sincronizados quadro a quadro.

**Respiros.**
- Pausa entre frases acima de 0,42 s vira 0,28 s. Depois de vírgula, acima de 0,38 s vira 0,22 s. Dentro da frase, acima de 0,28 s vira 0,12 s.
- Pausa que encolheria menos de 0,12 s fica como está, para não criar micro-pulo de imagem.
- As respirações que ficaram dentro das pausas mantidas foram abaixadas em 15 dB, sem cortar tempo. O detector reconhece a respiração pelo espectro: ruído agudo sem voz.

**Conferência.**
- Todos os shorts foram retranscritos depois da montagem e comparados palavra por palavra com o roteiro: 15 idênticos.
- As 3 diferenças são variação do transcritor, longe dos cortes: "1.5" lido como "one point five", "stress"/"stressed", "payment"/"payments".
- As 172 bordas de corte foram checadas na energia; nenhuma corta fala.

## Cor
- **S-Log3 → Rec.709** com o CST do DaVinci. Exposição corrigida no log: −0,9 stop no sofá bege, −0,8 no sofá rosa, −0,4 na bancada, com o rosto em ~60–63%.
- O balanço de branco já estava certo: o microfone branco mede neutro.
- **Look aprovado: C + contraste 30%.**
  - Fuji 3513 a 20% + La Crème (Rec709 Cream) a 20%.
  - Depois uma curva S de contraste de 30% (pivô no meio, sem clipar).
- LUTs (entrada S-Log3, Data Level automático) instaladas no DaVinci em `LUT\\Cliente\\MelissaVazquez_v1_C_ct30_<couch_beige|couch_pink|counter_pink>.cube`. Servem para regradear a partir dos originais.

## Técnico
- Vídeo: 2160×3840 (9:16 4K), 23,976 fps, HEVC 10-bit (Main10), BT.709, 25–29 Mbps no sofá e 44–47 Mbps na bancada (o fundo da janela tem mais detalhe). ~2,9 GB no total.
- Áudio: AAC 320k, 48 kHz, voz com passa-alta de 70 Hz e limitador só nos picos de plosiva.
  - Loudness −16 LUFS integrado, pico real ≤ −1,5 dBTP, igual em todos.
  - A mixagem final (trilha, −14 LUFS) fica para a próxima etapa.

## Observações
- **Uma câmera só:** todo corte é seco (jump cut). Na próxima etapa dá para esconder com zoom ou punch-in alternado em cada corte. O CUTLIST tem o tempo de cada um.
- **Sofá (01, 02, 06, 07, 08, 09, 10, 11, 17):** a lente faz vinheta escura nos cantos de baixo (~250 px a partir do canto). Um zoom de ~15% ou um reenquadramento tira.
- **02 e 07 em espanhol:** são as versões ES dos roteiros 01 e 06.
- **16:** a regravação de "And what's even worse…" foi feita depois de reposicionar a apresentadora. O enquadramento muda um pouco nesse corte.
"""
(OUT / "LEIA-ME.md").write_text(leia, encoding="utf-8")
(OUT / "CUTLIST.md").write_text("\n".join(cut), encoding="utf-8")
print("docs ok")
