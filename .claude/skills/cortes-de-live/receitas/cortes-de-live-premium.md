# Cortes de live em shorts premium

> **Regra máxima: corte sempre pela forma de onda.** Nunca pelo timestamp do Whisper ou da transcrição (vem adiantado até ~1 s e come palavras). Cada borda em silêncio real ≥ 80 ms; vale curto dentro de palavra (p/t/k) não é silêncio; olhe ±1 s: se a fala volta logo, a pausa é no meio da frase e a palavra entra; vale entre palavras encadeadas se mede no áudio bruto. Palavra faltando na retranscrição final = erro de corte, nunca entregue. Detalhes na skill `corte-pela-forma-de-onda`.

Receita aprovada: live 16:9 em inglês virando 3 shorts 9:16 com motor próprio (canvas no Chromium). É um padrão próprio: não misture com o motor da skill `edit-falando`; siga as referências que a pessoa mandar no pedido.

`<SK>` = esta receita, `.claude/skills/cortes-de-live/receitas/cortes-de-live-premium/` (onde estão `motor/` e `references/`). `<P>` = pasta do projeto novo.

## Ambiente (macOS, Windows ou Linux)

| uso | atalho |
| --- | --- |
| Python com librosa/soundfile/scipy/matplotlib/rembg (corte, build, mix, recorte) | `PYA` = caminho desse Python na máquina |
| Python com faster-whisper (transcrição; CUDA se houver NVIDIA, senão CPU int8) | `PYW` = caminho desse Python na máquina |
| Node 22 (render Playwright) | `node` |
| rclone (Drive, remote `zimdrive:`) | `rclone` |

Se algum desses ambientes não existir na máquina, pergunte à pessoa onde está antes de instalar outro.

Os scripts escolhem a aceleração pela máquina: no macOS, VideoToolbox no FFmpeg (encode e `-hwaccel videotoolbox`) e Chromium com ANGLE Metal; com GPU NVIDIA, NVENC, `-hwaccel cuda`, d3d11 no Windows e Whisper/rembg em CUDA; sem nenhum dos dois, libx264 e CPU. Scripts de `<SK>/motor/corte/` rodam **de dentro de `<P>`**; scripts do motor rodam **de dentro de `<P>/ed`**.

## Os 4 portões (pare em cada um e mostre à pessoa)

A pessoa valida por etapa: na conversa principal, peça o ok com AskUserQuestion; rodando como subagente, pare e devolva um bloco `APROVAÇÃO:` com o que precisa ser aprovado. Não emende tudo numa rodada só, a não ser que ela peça ("vai até o fim").

1. **Cortes escolhidos**: lista dos 3 campeões com gancho, trechos, duração e por que vira.
2. **Bases** (16:9, sem edição): `cortes/<nome>_BASE.mp4` para a pessoa assistir.
3. **S1 editado**: primeiro short completo. Só depois de "aprovado, faz o S2 e o S3 nesse padrão" seguem os outros.
4. **Entrega**: finais com QA completo, na pasta local + Drive.

---

## Passo 0: projeto

```
PYA <SK>/motor/novo_projeto.py "<P>" "<URL do YouTube ou caminho do mp4>"
```
Cria `src/live.mp4`, `plano_cortes.py` (exemplo a substituir), `ed/` com o motor (engine.js, render.mjs, build/mix/remap, fontes, SFX, assets de exemplo, playwright), e `sheets/quadro_60s.jpg`. **Leia esse quadro**: onde está o rosto (x do centro → usado no passo 7), se há faixa/logo da live na borda.

## Passo 1: transcrever a live inteira

```
cd <P>; PYW <SK>/motor/corte/transcrever_live.py en "Nome do Falante, termos, siglas"
```
Lê-se **`transcricao_segmentos.txt`** (frases com tempo) e `pausas.txt`. Não leia `palavras.json` inteiro no contexto (é enorme e não ajuda a escolher).

## Passo 2: escolher os cortes (portão 1)

Leia `<SK>/references/escolha-dos-cortes.md`. Em resumo:
- **Estrutura:** GANCHO forte (≤ ~10 s, a frase mais chocante/curiosa daquele assunto, pode vir de depois na live) → **PAUSA ~1,7 s** (ele calado, room tone real) → CONTEÚDO que entrega o gancho. Total ideal **75–90 s**, nunca > 100 s.
- **Tem que concluir o raciocínio.** Leia a transcrição ALÉM do último trecho escolhido; corte no meio, nunca o fecho. Se o fecho natural for o próprio gancho, repita-o no fim (loop).
- Pode reordenar e pular trechos da live; cada pedaço precisa soar contínuo.
- Escreva `plano_cortes.py` (formato no exemplo que o passo 0 cria em `<P>`) e mostre à pessoa a tabela: nome, gancho (citação), resumo, duração estimada, por que é viral.

## Passo 3: cravar as emendas no waveform

Leia `<SK>/references/corte-no-waveform.md` antes. Fluxo:
```
PYW <SK>/motor/corte/retranscrever.py en 60-118 180-260 ...      # janelas dos cortes, sem VAD → palavras_janelas.json
PYA <SK>/motor/corte/cortar.py                                    # → cortes.json + AVISOS + "ENERGIA SEM PALAVRA"
PYA <SK>/motor/corte/risco.py > risco.txt; PYA <SK>/motor/corte/qa_lista.py risco.txt   # bordas suspeitas → qa/risco_*.png
PYA <SK>/motor/corte/wav.py plot <nome> <ini> <fim> [marcas]     # olhar uma emenda de perto → wave/<nome>.png
```
Todo aviso e toda borda de risco é **olhada** no PNG (forma de onda + envelope + espectrograma). Corrija com entrada/saída fixa no trecho ou com `REMOVER`, rode `cortar.py` de novo.

## Passo 4: bases (portão 2)

```
PYA <SK>/motor/corte/render_bases.py            # → cortes/<nome>_BASE.mp4 (quadro e amostra exatos)
PYW <SK>/motor/corte/conferir_emendas.py cortes/<nome>_BASE.mp4 en      # início e fim retranscritos SEM prompt
PYA <SK>/motor/corte/qa_bordas.py <prefixo>     # todas as bordas de um short em qa/<nome>_NN.png
```
Rode o checklist das notas do cliente (corte-no-waveform.md §Checklist) e só então mande as bases.

## Passo 5: trilha, SFX e assets

Leia `<SK>/references/audio-e-entrega.md` (trilha) e `<SK>/references/motor-v4.md` (assets).
- **Trilha:** uma faixa Epidemic **diferente por short**, instrumental, com groove/energia (não épica clichê). Baixe WAV em `ed/music/<S>_<faixa>.wav`. Alinhe uma batida forte ao fim da pausa (o "drop" quando o conteúdo começa) via `MUSIC_OFFSET`.
- **SFX:** o kit aprovado já vem em `ed/sfx/` (boom, whoosh, swish, pop, shimmer, riser, papel, kaching, counter, click, t_snap1/t_mouse/t_enter). Não precisa baixar de novo.
- **Objetos 3D:** gerar com a ferramenta de geração de imagem conectada por MCP (modelo **Muse Images 1.0** `muse-image-1`, quando houver; sem ela, diga isso e peça os objetos à pessoa), objetos isolados em fundo liso claro, material azul/vidro/cromo da paleta, luz de estúdio; depois `PYA recortar_assets.py assets/x.webp...` e **ler a prancha `cap/_recortes.jpg`**. Gere sem perguntar: a autorização para assets é permanente.

## Passo 6: palavras das bases

```
PYW <SK>/motor/corte/palavras_base.py en "termos com grafia certa"     # → ed/<nome>.words.json / .txt
```

## Passo 7: plates

```
cd <P>/ed; PYA extrair_plates.py <cx_do_rosto>        # fr_p (full com pan) + fr_w (card/círculo)
```
Leia 1 quadro de `fr_p` e 1 de `fr_w`: rosto inteiro, folga em cima, sem faixa da live. Ajuste `cx` se precisar.

## Passo 8: roteiro do motor

Leia `<SK>/references/motor-v4.md` inteiro (formato de cada campo, com exemplos). Escreva `ed/sb_<S>.py` colado nas palavras de `ed/<nome>.words.txt`:
- `PHRASES`: lockup por frase, com a **palavra de SENTIDO** em destaque (K/B/S), nunca palavra vazia.
- `BG` + `WHIPS` + `VIDEO`: alterna mundos (navy / light-mesa / black) a cada ~3–7 s, com whip.
- `SCENES`: um visual ligado ao sentido de cada ideia: papel na mesa com marca-texto na fala, objeto recortado que cai com sombra, odômetro/anel/gráfico para número, kin para contraste de palavras, capa na pausa, lower third com nome e cargo nos primeiros segundos do conteúdo.
- `SFX`: whoosh no whip, boom nos impactos, pop no marca-texto, shimmer/riser na capa.

```
PYA build.py <S>             # imprime cada frase com o estilo de cada palavra → confira
node render.mjs <S> stills 1.5,5.0,10.2,...    # stills em cap/ → LEIA as imagens (entradas/saídas de cada cena)
```
Revise cada still contra as **regras do motor** abaixo antes do render de vídeo.

## Passo 9: render, mix, final (portão 3 no S1; portão 4 nos três)

```
node render.mjs <S> video out/<S>_video.mp4 6      # 6 workers; SUB=6 / SUBF=12 subquadros (motion blur real)
PYA mix.py <S>                                           # voz tratada + trilha com ducking + SFX + cliques → −14 LUFS
PYA finalizar.py <S> "../entrega/final/<Nome>_Short_01_<Titulo>.mp4"    # mux + LUFS/TP + pretos + prancha
```
Depois do `finalizar.py`, faça o **QA completo** (`<SK>/references/audio-e-entrega.md`, seção QA): texto da tela × fala, prancha de quadros lida, áudio (início, emendas e fim retranscritos com `conferir_emendas.py`), trilha presente nos primeiros segundos e até o fim. Entregue só quando estiver tudo certo.

## Regras do motor (valem para todo short)

1. **Nada com cara de HTML.** Sem caixa, card de UI, pílula, chip, borda fina, "code element", fonte de sistema, animação linear. Elementos são objetos físicos (papel com textura e sombra, objeto 3D com sombra de contato, tipografia grande) com motion blur real e easing fino.
2. **Destaque = palavra de SENTIDO.** "Most people" / "they go to retire", não a palavra mais longa. A frase-chave encaixa no lockup (largura fechada, entrelinha justa, tail curto ao lado da key, na mesma baseline).
3. **Objetos sem fundo.** Sempre recortados, com sombra de contato e sombra projetada; nunca imagem com fundo branco.
4. **Capa da pausa sem foto do falante**: kicker em mono + linha em serifa + palavra em itálico grande, centralizada. A imagem parada nunca fica congelada seca.
5. **Círculo/card mostram o rosto inteiro** com folga (nunca só os olhos).
6. **Variar mundos**: claro (mesa off-white + sombra de folhagem `gobo` por cima), preto (spot), navy. Paleta do cliente: navy `#091D45`, azul `#289FE7`, gelo `#95CFF3`, branco.
7. **Cliques de lettering bem baixinhos** (key −36 dB, 1ª palavra −52 dB): já no `mix.py`.
8. **O que vale para um short vale para os outros**: corrigiu num, aplique nos três antes de entregar.
9. **Safe zone do Reels**: texto entre y 250 e 1500, x 70–1025 (até x 887 abaixo de y 1110). O motor já respeita no lockup; confira cenas posicionadas à mão.

## Notas do cliente depois da entrega

Para corrigir uma base que já tem roteiro (tirar "right?", tropeço, palavra comida):
1. `copy cortes.json cortes_v1.json` (a versão que o roteiro usou).
2. Ajuste `plano_cortes.py` (`REMOVER`, entrada/saída fixa), `cortar.py`, `render_bases.py <prefixo>`, `palavras_base.py`, `extrair_plates.py <cx> <prefixo>`.
3. Roteiro novo (ex.: `sb_S3v2.py`) que herda o antigo remapeado:
```python
import sb_<S> as B, remap
_m = remap.apply(B, B.NAME, "cortes_v1.json"); R = _m["R"]
NAME = B.NAME; DUR = _m["DUR"]; NFRAMES = round(DUR * 30)
FOCUS, TRACK, AUTO_PANS = B.FOCUS, B.TRACK, True
MUSIC_OFFSET = round(B.MUSIC_OFFSET + (R(<fim_da_pausa_antigo>) - <fim_da_pausa_antigo>), 3)
PHRASES, VIDEO, BG, WHIPS, ZOOMS, SCENES, SFX, FIX = (_m[k] for k in ("PHRASES", "VIDEO", "BG", "WHIPS", "ZOOMS", "SCENES", "SFX", "FIX"))
```
4. Render, mix, finalizar com sufixo `_v2` no nome, QA das notas uma a uma (espectrograma e retranscrição de cada ponto citado) e responder ponto a ponto. Só diga que todos os pontos estão corrigidos depois de provar cada um.

## Entrega

- Pasta local `<P>/entrega/final/`. Resolução 1080×1920, H.264, AAC 256k, −14 LUFS, TP ≤ −1.
- **Cliente com entregáveis em inglês: nomes de arquivo em INGLÊS** (`_Short_01_Uncle_Sam_401k.mp4`).
- Drive: `zimdrive:MENSALISTAS/<cliente>/<ANO>/<MÊS>/CORTES Podcast <Falante>` (criar a pasta do mês se não existir): subir com rclone sozinho, sem pedir para a pessoa arrastar nada.
- Dizer onde está a pasta e o link do Drive.

## Referências

- `<SK>/references/escolha-dos-cortes.md`: como achar os 3 campeões, estrutura gancho, pausa e conteúdo, fecho.
- `<SK>/references/corte-no-waveform.md`: algoritmo do `cortar.py`, ferramentas, checklist das notas do cliente.
- `<SK>/references/motor-v4.md`: formato do roteiro, mundos, modos de vídeo, catálogo de cenas, tipografia, assets.
- `<SK>/references/audio-e-entrega.md`: trilha, SFX, níveis, QA completo, entrega.

## Nunca palavra solta
Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta. Exceção: termo-chave de destaque grande e colorido. ANTES de renderizar, rode uma checagem automática em todos os letreiros e só renderize com zero.
