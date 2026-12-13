# Showreel premium 3D

Receita do modo cinema para anúncios (ADS e FEED) e VSL de topo de página: toda palavra tem que ser VISUAL, como um
showreel de motion designer, mas com cinema e objetos reais, não página web.

Antes de mudar uma regra daqui, confira se ela não responde a uma reprovação já dada ("muito HTML", recorte pixelado,
música alta, objeto encostado no cabelo). Não desfaça o que já foi pedido.

## Regras que valem sempre

**Corte sempre pela forma de onda.** Nunca pelo tempo da transcrição (Whisper, Scribe): ele vem adiantado até ~1 s e come
palavras. Cada borda em silêncio real ≥ 80 ms; vale curto dentro de palavra (p/t/k) não é silêncio; olhe ±1 s: se a fala
volta logo, a pausa é no meio da frase e a palavra entra; o vale entre palavras encadeadas se mede no áudio bruto. Palavra
faltando na retranscrição final é erro de corte: nunca entregue assim. Método completo na skill `corte-pela-forma-de-onda`.

**Nunca palavra solta.** Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha
numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao
lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta.
Exceção: termo-chave de destaque grande e colorido. Antes de renderizar, rode uma checagem automática em todos os
letreiros e só renderize com zero.

## O que entrega

- **Formato:** MP4 9:16 1080×1920, 24 fps, H.264 (VideoToolbox 40M no Mac, NVENC cq 16 com NVIDIA, libx264 crf 16 no resto) + AAC 320k. Áudio em −14 LUFS e true peak ≤ −1,2 dBTP. Sempre 1080, nunca 4K (a placa 4K é só fonte).
- **Imagem:** o vídeo ORIGINAL da pessoa, com:
  - câmera 3D virtual (push, órbita, whip com motion blur, rack focus);
  - luz do quarto que muda com a história (branco frio do alto → escuro azul "luz do kit" no drop);
  - por frase, um "mundo" de motion ligado ao SIGNIFICADO: tipografia editorial, herói 3D do Blender, UI do produto com profundidade, quadros reais do canal;
  - logo oficial no fim.
- **Som:** voz intacta + trilha da Epidemic com o drop alinhado à virada + SFX por evento visual.
- **Variantes:** ADS ("clica aqui embaixo": botão de vidro + cursor + setas) e FEED ("comenta KIT": painel de comentários sem logo de rede social).
  - O corpo é o mesmo e só o `cta.js` muda: o mestre fica no ADS e o FEED recebe uma cópia via `sync_*.sh`.
- **VSL (HERO):** só 9:16, fala intacta, planos de IA (Seedance) em momentos CURTOS. Exemplo no projeto `C001H`.

## Mapa da receita (`receitas/showreel-toda-palavra-visual/`)

| Pasta | O que tem |
|---|---|
| `receitas/showreel-toda-palavra-visual/motor/` | motor three.js/WebGL2: `core.js` em duas partes (composição, câmera 3D, recorte, motion blur, bloom, pós), `kit.js` (paleta, estilos de texto, `Phrase`, marca), `run.mjs` (servidor + Chromium + FFmpeg) |
| `receitas/showreel-toda-palavra-visual/scripts/` | `prep.py` (preparação), `roto_hd.py` + `roto_person.py` (recorte SAM 2.1 + RVM), `alinhar_placa.py`, `bbox_seq.py`, `trilha.py`, `mix.py`, `fazer.sh`, `fila.sh`, `qa_video.sh`, `folha.py`, `folha_video.py`, `log_sintetico.py`, `baixar_trilhas.py` + `es_mcp.py`, `instalar.sh`, `novo_projeto.sh`, `sr.py` (caminhos) |
| `receitas/showreel-toda-palavra-visual/blender/` | `comum.py` (setup, luzes-faixa, cromo, vidro, texto 3D, `simbolo_vidro()`), `simbolo_kit.py`, `palavra3d.py`, `cta_botao.py`, `b3d.sh` (trava de GPU), `cenas_exemplo/` (íris, odômetro, ampulheta, bússola, teclas, lâminas, película, anos, 24h, "10") |
| `receitas/showreel-toda-palavra-visual/references/` | detalhes por etapa: leia o arquivo da etapa em que estiver |

## O que não vem nesta skill

O código está aqui; os ativos ficam na pasta de ativos do time (`acervo/`, ver o `CLAUDE.md` do projeto). Se faltar algum,
pergunte à pessoa onde está antes de seguir. Nunca troque por som sintetizado nem por ativo inventado.
- **Projetos de exemplo** (`projetos_exemplo/`): storyboards reais. **C017A/C017F** (o mais completo), **C005** (protótipo v3, "a régua"), **C007A/F** (ADS/FEED), **C001** e **C001H** (VSL com planos de IA), com as utilidades `lib3.js`, `corpo_base.js`, `c17lib.js`, `lib.js`, `util.js`, `luz.js`, `tempos.js` e os `sync_*.sh`.
- **SFX** (`assets/sfx/`): 50 FLAC com os nomes usados pelo `sfx()`.
- **Assets do motor:** fontes (`motor/fonts/`), marca (`motor/assets/`: símbolo em peças, logo, `favicon.svg`, thumbs do canal).
- **Fontes do Blender** (`blender/fontes/`: Newsreader Display 300/500 Italic).
- **`local.json.exemplo`**, que o `instalar.sh` copia.
- **`core.js`** vem partido em duas partes. Monte na área de trabalho:
  `(cat core.parte-1.js; echo; cat core.parte-2.js) > core.js` dentro de `motor/`.

## Antes de tudo: máquina

- **Máquina nova:** siga `receitas/showreel-toda-palavra-visual/references/instalacao.md`.
  - `bash .claude/skills/edicao-premium-3d/receitas/showreel-toda-palavra-visual/scripts/instalar.sh <pasta da área de trabalho>` monta a área de trabalho (`<HOME>`).
  - Preencha `local.json` e confira com `python <HOME>/scripts/sr.py`.
  - Daqui em diante, `scripts/`, `blender/` e `motor/` nos comandos são as pastas da área de trabalho.
- **Caminhos:** tudo sai de `scripts/sr.py`, nunca de caminho fixo.
  - `HOME`: a área de trabalho com `motor/`, `projects/` e `scripts/`.
  - `MEDIA`: a mídia pesada por projeto.
  - Ferramentas: `PY_GPU`, `PY_MP`, `BLENDER`, `RVM_MODEL`.
- **Chaves:** só em variável de ambiente: `ELEVENLABS_API_KEY` (transcrição) e `EPIDEMIC_API_KEY` (download de trilha por script).
- **GPU:** prioridade sempre. O Chromium sobe com ANGLE d3d11 no Windows, metal no Mac e vulkan no Linux.
  - Confira `GPU:` no log do `run.mjs`.
  - Se aparecer SwiftShader, o render fica 10× mais lento: conserte antes de seguir.

## Fluxo: nesta ordem

### 1. Entrada e preparação
A entrada é um vídeo vertical **já polido** (cortado, com cor e voz prontas). Se vier bruto, faça o corte/cor/voz antes (outra
skill, ex.: `edit-falando`), porque este motor não mexe no corte nem no áudio da fala.

```bash
bash scripts/novo_projeto.sh C020A /caminho/polido_C020_ADS.mp4 C017A
```

Isso gera, em `<MEDIA>/C020A/`:
- `aroll/` (quadros);
- `audio/voz48.wav` e `palavras.json/.txt` (Scribe + alinhamento forçado MMS_FA na GPU, palavra a palavra);
- `cortes.json`;
- `rosto.json` (MediaPipe);
- recorte de referência em `matte_final/`;
- `cabelo.json` (topo do cabelo por quadro);
- `audio/env.json` (bandas para visualizadores);
- `projects/C020A/config.json` (`nframes`, `cuts`).

Confira o `palavras.txt`: nomes próprios errados quebram a legenda. O `prep.py` já troca "Cláudio/Cloud" por "Claude"; adapte para a marca nova.

### 2. Quarto em 3 luzes (Muse) e alinhamento
Ver `receitas/showreel-toda-palavra-visual/references/placas-e-luz.md`.
1. Escolha um quadro limpo do A-roll.
2. Gere na ferramenta de imagem conectada por MCP (Meta Muse Images 1.0, ~10 créditos cada) as três placas. Sem ferramenta
   conectada, diga isso e peça as placas à pessoa.
   - **placa limpa:** remove a pessoa e mantém o enquadramento;
   - **`relit_branco`:** luz branca fria do alto, raios e névoa;
   - **`relit_azul`:** quarto escuro, ponto de luz azul elétrico no alto.
3. Salve em `<MEDIA>/<ID>/plate.png`, `relit_branco.png` e `relit_azul.png`.
4. Rode `python scripts/alinhar_placa.py <ID> <MEDIA>/<ID>/plate.png`, que gera o `placa.json` por plano (SIFT só no fundo).

Uma sala serve vários vídeos gravados no mesmo lugar: reaproveite as placas.

### 3. Storyboard em código (`projects/<ID>/scenes.js`)
Ver `receitas/showreel-toda-palavra-visual/references/estilo-e-regras.md` (o QUE fazer) e
`receitas/showreel-toda-palavra-visual/references/motor-api.md` (COMO fazer).
1. Leia `palavras.txt` e escreva o PLANO no topo do `scenes.js`: tempo → frase → ideia visual → técnica. Siga o modelo do projeto de exemplo `C017A/scenes.js`.
2. Monte a estrutura:
   - comece com `await setupRoom()`;
   - `setPlateFn` com `p3d: 1` (câmera 3D);
   - `setPostFn` (bloom/streak/grão);
   - exporte `FONTS`, `FONTS3D` e `MUSIC = { drop, quiet, end }`.
3. Cada frase ganha um "mundo" próprio. Varie a técnica e não repita o mesmo truque em seguida.
4. Toda palavra falada aparece (`Phrase` palavra a palavra) ou leva `cover(i)` quando é visualizada de outro jeito.
5. Itere por **stills** (≤ 40 por rodada):
   - `cd <HOME>/motor && node run.mjs <ID> stills 1.2,3.4,... <pasta dos stills>`;
   - depois `python scripts/folha.py <pasta dos stills> 12`;
   - olhe as folhas E amplie os quadros com herói perto da cabeça.
6. `node run.mjs <ID> cues` precisa terminar com `palavras sem visual: []`.

### 4. Heróis 3D (Blender)
Ver `receitas/showreel-toda-palavra-visual/references/blender.md`.
- **Quanto:** ≤ 6 sequências por vídeo, ≤ 72 quadros cada, RGBA 1080², spp ≤ 96.
- **Teste:** primeiro 1 quadro, olhando sobre fundo cinza.
- **Render:** sempre pela trava, com `bash blender/b3d.sh <cena.py> <MEDIA>/<ID>/b3d/<nome> ...`.
- **Encaixe:** `python scripts/bbox_seq.py <pasta da sequência>` gera o `bbox.json`, usado pelo encaixe automático `hero2.fit`.
- **Marca:** o símbolo é SEMPRE o oficial, `simbolo_vidro()` (6 pílulas de vidro separadas, núcleo azul, girando em 3D). **Nunca cubo.**

### 5. Recorte só onde precisa
1. `node run.mjs <ID> mapa` lista os quadros em que há algo no `L.behind` e grava `pessoa_quadros.json`.
2. `python scripts/roto_hd.py <ID>` refaz o recorte só nesses quadros com SAM 2.1 + RVM.
   - Resolução média (1440×2560) por padrão: fica igual no 1080 final e basta.
3. O fundo continua sendo o vídeo ORIGINAL. A pessoa só é recortada quando algo passa atrás dela.

Método geral de recorte: skill `recorte-de-pessoa`.

### 6. Trilha, mix e render
Ver `receitas/showreel-toda-palavra-visual/references/audio.md`.
1. Escolha uma faixa da Epidemic que NUNCA tenha sido usada (registre).
2. Baixe para `<MEDIA>/_trilhas/<nome>.wav`.
3. Rode `bash scripts/fila.sh "ID trilha saida.mp4" ...`. A fila faz tudo: alinha o drop, gera as cues, mixa (trilha Lv −12, SFX −7,5, ducking), renderiza, faz o mux e as folhas.
   - **Um render por vez.** Nunca dois do mesmo ID ao mesmo tempo, porque o arquivo sai corrompido.
   - **Voz "afinando de propósito":** `PITCH="a:b:fator,..."`.

### 7. QA antes de mandar e entrega
Ver `receitas/showreel-toda-palavra-visual/references/qa-e-entrega.md`.
1. Rode `bash scripts/qa_video.sh <ID> saida.mp4 t1,t2,...`. Ele confere quadros, duração, LUFS e TP e monta as folhas de recorte e o ZOOM nos heróis.
2. Olhe TODA folha `qa3/rev_*.jpg` e os zooms. Itens obrigatórios:
   - nada no rosto (testa ao queixo);
   - herói com folga do cabelo, sem "coroa";
   - legenda nunca sobre o herói;
   - recorte de borda seca, sem halo;
   - logo final visível;
   - −14,0 LUFS.
3. Corrija e re-renderize antes de mandar. Mande cada vídeo assim que passar.

## Regras que mais derrubam (resumo; detalhe nas referências)

1. **Nada de "cara de HTML":**
   - nada de card chapado, chip/pílula de UI ou mono pequeno;
   - no máximo 2 momentos de UI por vídeo, sempre com profundidade;
   - objeto + luz + tipografia editorial.
2. **Fundo = vídeo original sempre.**
   - A luz muda por gradação (`alt` + `altMix`).
   - Nunca trocar o fundo inteiro por placa ou foto.
3. **Herói nunca encosta no cabelo nem cobre a testa.**
   - Use folga explícita: `hero2.fit({ ov: -30 })` ou `cy = hair3(t) − …`.
   - Reduza o herói se não couber entre a legenda (y 230–420) e a cabeça.
   - Só encoste de propósito quando a fala pedir, ex.: "esse kit **acopla**".
4. **Legenda nunca sobre herói** e nunca encostando na próxima: `out: before(i)`.
5. **Tipografia:**
   - Geist 300/400 + Gambetta itálico com degradê (destaque);
   - Newsreader itálico para palavra gigante atrás da cabeça;
   - nunca letra grossa condensada (Bebas etc.).
6. **Marca:**
   - símbolo e logo oficiais (`BRAND`, `simbolo_vidro`), nunca recriar;
   - paleta navy/azul/gelo/branco;
   - vermelho só para "problema".
7. **Flash ≤ 0,16** (blend screen) e glow nunca contornando a cabeça.
8. **Áudio:**
   - música e SFX baixos (trilha −12 LU sob a voz, SFX −7,5);
   - trilha diferente em cada vídeo;
   - SFX só onde há evento visual.

## Trabalhar com subagentes

Num lote, cada storyboard pode ir para um subagente: delegue com a ferramenta Agent, usando o modelo de pedido de
`receitas/showreel-toda-palavra-visual/references/brief-agente.md`.

O orquestrador (você):
- prepara mídia, placas e trilhas;
- mantém UMA fila de render;
- faz o QA final de cada vídeo;
- nunca dispara render manual com uma fila ativa.
