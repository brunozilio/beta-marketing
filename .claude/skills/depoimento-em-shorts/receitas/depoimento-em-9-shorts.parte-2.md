# Depoimento em 9 shorts (padrão SEP), parte 2

Continuação de `depoimento-em-9-shorts.parte-1.md` (ao lado deste arquivo), que traz a entrega, as regras e os passos 1 a 11. `$S` = a pasta `depoimento-em-9-shorts/scripts/`.

## Pipeline (continuação)

12. **Preset de cor** (quando a pessoa fez um). Liste os stills da galeria com `p.GetGallery().GetCurrentStillAlbum().GetStills()` e os rótulos, e exporte só o still certo: `album.ExportStills([still], r"<root>\_EDIT\grade\only_first", "p111", "drx")`.
    - Ponha `grade_drx` no project.json e refaça o build. Ele aplica o preset em todo clipe V1 e V2 com `GetNodeGraph().ApplyGradeFromDRX(drx, 0)`.
    - Confira contra um clipe que a pessoa coloriu à mão (`GetNodeGraph().GetLUT(1)`).
    - Se o LUT não bate com o log da câmera (ex.: LUT Leica L-Log em Sony S-Log3), diga uma vez; não troque.

12b. **Material log, sem preset:**
    - Monte LUTs candidatos com `python $S/look.py saida.cube <base.cube> <stops> <curva>`. Ele mexe na exposição no domínio S-Log3, aplica o LUT base e depois uma curva (`none`, `c2` contraste médio, `c2hl`, `hl` altas mais baixas).
    - Bases: o CST do DaVinci (S-Log3/S-Gamut3.Cine para Rec.709, com tone mapping, gerado como cubo) e o `Leica\Leica L-Log to Rec.709 Gamma 2.4.cube` do Resolve.
    - Aplique os candidatos com ffmpeg (`lut3d`, mais o scale+crop do desqueeze) em 4 quadros (as duas câmeras, 2 tomadas). Monte uma grade com os números de luma (preto / meio / máximo) e entregue o arquivo com o caminho completo.
    - Peça a escolha com AskUserQuestion na conversa principal (rodando como subagente, devolva um bloco `APROVAÇÃO:`) e não renderize nada antes do ok.
    - O CST puro fica chapado, porque essas equipes expõem claro (pretos ~21%, meios ~56%). O look Leica com a curva `hl` é a base aceita.
    - **Equilibre as câmeras nos ROSTOS, não no quadro inteiro.** Casar o quadro inteiro deixa a câmera fechada mais escura no rosto (a janela engana a média em até +0,5 stop).
      - Use `$S/looks_v2.py` + `$S/measure_faces.py` (cópias de referência: copie para `<root>/_EDIT/grade/v2` e adapte as caixas). Desenhe caixas de pele por tomada e câmera sobre uma grade (testa e bochechas, sem barba nem cabelo) em instantes sincronizados (`cam_t = zoom_t − zoom_minus_cam_sec`).
      - Compare em log (stops) e com cor (luma B/A, R/G, B/G). Um sofá cinza serve de neutro para conferir.
      - Exemplo medido: pele de B só +0,15 stop acima de A e pele da FX3 mais fria (B/G +15%). Correção: B −0,15 em relação a A, mais WB linear R ×1,04 / B ×0,92. Alvo: luma ±5% e cor ±4%.
      - Mande uma grade A|B do mesmo instante (aberta × fechada) para o ok.
    - **Look cinematográfico (quando pedido):** primeiro corrija e case, depois ponha emulação de película em força parcial no fim, pretos densos sem esmagar e pele natural.
      - Look SEP V2 aprovado = 50% Leica + 50% Kodak 2383 D65, o LUT `Film Looks` do Resolve, que espera **Cineon**. Alimente com S-Log3 → linear → matriz S-Gamut3.Cine→709 → Cineon, a −0,7 stop para os meios baterem com o Leica.
      - Depois a curva `DENSE` (em `looks_v2.py`): pretos ~0 a 2%, máximo ~0,92.
      - Caminho de película alimentado claro demais sai lavado. Calibre os meios contra a base antes de mostrar.
    - Copie os cubos escolhidos para a subpasta `SEP` da pasta de LUTs do Resolve (Windows `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT\`, macOS `/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/`; `RESOLVE_LUT_DIR` e `LUT_SUBDIR` sobrepõem) **com nome de arquivo novo a cada versão**, para o Resolve não servir um cubo antigo do cache. Ponha `grade_lut` por câmera.
      - O build roda `RefreshLUTList` e `SetLUT(1, …)` em cada item V1/V2 conforme a câmera.
      - Revisão só de cor: aplique o LUT de novo nas timelines que existem (sem rebuild) e confira as contagens.
    - Não encadeie `OpenPage("color")` + `ExportCurrentFrameAsStill` em várias timelines numa chamada logo depois de um `SetLUT` em massa: isso trava o host de scripts do Resolve (toda chamada seguinte expira, até `GetCurrentPage`). Exporte um still por chamada, ou confira a cor nos renders.
    - **Interior de igreja com LED, S-Log3** (aprovado nos prints). Scripts de referência em `$S/slog3_grade/` (ordem e o que adaptar no README de lá):
      - **Meça primeiro:** pele, paredes, camisa e cadeiras, em linear de cena, em instantes A|B sincronizados (`measure.py`, `measure_anchors.py`).
      - **A CAM B pode precisar de correção de WB da câmera** (ex.: R/1,04, B/0,93), coerente na pele, na camisa e nas paredes.
      - **Paredes magenta:** G 3 a 8% abaixo de (R+B)/2 deixa a pele rosada (matiz YCbCr 98 a 104°; 108 a 114° é o aprovado e acima de 118° lê laranja). A correção é um tint verde por pessoa, não um empurrão na pele (ex.: ×1,04 e ×1,06, mais forte no canto mais magenta).
      - **Os caminhos de película 2383/Leica empurram a pele de volta para magenta-vermelho** (~102°). Termine o look com uma rotação de pele em Oklab limitada por croma, para ~29° (= YCbCr ~109°), com C < 0,075, para cadeiras vermelhas e lábios não mexerem.
      - **Resolva a exposição por pessoa × câmera no rosto, depois do look:** alvos 0,455 / 0,495 antes do acabamento, ~0,48 / ~0,52 depois do glow. B cai no nível do rosto de A (ex.: +0,49 stop numa vista 3/4 do lado da sombra, +0,25 noutra pessoa).
      - **SEP V2 em cenário com muito vermelho:** comprima o croma alto (as cadeiras viram neon), use um pé denso mais suave e um ombro de luma 0,66 → 0,905.
      - **Medição:** use uma máscara de pele fixa por quadro (feita sobre a imagem do CST) para todas as opções. Máscara refeita em cada imagem com cor mexe os números do rosto em até +0,07.
      - **Cubos:** o `bake.py` confere cada cubo com ffmpeg lut3d (média ~0,1/255). Instale como `SEP/<Cliente>_vN_<LOOK>_<quem>_CAM-<cam>.cube`.
    - **Casa branca com luz de janela, SEP V2** (variante em `$S/slog3_grade/x_scarabelli/`):
      - `opts.py` dessa variante tem `WB = {quem: {cam: ganhos}}`, porque uma mesma câmera filmou dois ambientes em dois dias.
      - Parede branca R/G 1,218, B/G 1,072 (rosa-magenta): neutralize a maior parte com R ×0,855, B ×0,925, deixando a parede num branco quente.
      - FX3 (CAM B) mais azul que a FX30 (A): pele B/G ×1,136, parede ×1,05. Correção R ×1,01, B ×0,90; B ainda pede +0,6 stop no rosto, porque a vista 3/4 mostra o lado da sombra.
      - Alvos de rosto antes do acabamento: 0,49; pele mais escura com fonte subexposta, 0,43 (pediu +1,81 stop).
      - Pele em YCbCr 119/123 fica natural ao lado de brancos limpos.
      - Os prints saem enquadrados como a timeline (`stills.py`: desqueeze para 2560×1080, recorte central, quadro do punch-in para pessoa de uma câmera), para ninguém julgar rosto comprimido.
      - Confira o punch a 100% procurando compressão.
      - A QA por plano (`qa.py`, copiado para `_EDIT\qa\`) reproduz a geometria do punch a partir do project.json e compara médias de blocos 8×8 (imune ao grão). Referência: média 1,66/255, pior 2,25.

12c. **Material Rec.709, sem preset** (sem log e sem anamórfico). Validado passo a passo com prints (AskUserQuestion a cada passo, ou bloco `APROVAÇÃO:` se subagente). Cópias de referência: `$S/looks_rec709.py`, `$S/measure_regions.py`, `$S/stills_rec709.py`.
    1. **Equilibre a câmera fechada com a aberta na pele.**
       - Use quadros sincronizados nos mesmos instantes e os mesmos pixels de pele antes e depois (máscara do quadro sem cor).
       - Aplique ganhos por canal em luz linear (OETF Rec.709 inversa), seguidos de um ombro Hermite C1 que leva a entrada mais clara a 1,0. O ganho não estoura, e o branco fica onde a outra câmera o tem.
       - Exemplo medido: CAM B 11% mais escura e mais azul pediu (1,229, 1,286, 1,072). Resultado: luma ±2%, cor ±1%.
    2. **Correção por pessoa:** pretos de sol do meio-dia em 13 a 16% pedem assentar o ponto de preto com uma curva, mantendo a pele onde está.
    3. **Look F:** 50% Kodak 2383 (cubo `Film Looks` do Resolve: Rec.709 → linear → Cineon, −0,2 stop calibrado na pele) + 50% da imagem, depois um pé. Mesma família do SEP V2.
    4. **"Exposição muito alta, ela está no sol":** baixe meios e pele com uma curva que mantém o ponto de branco (ex.: ~−0,4 stop na pele).
       - Corte linear de exposição acinzenta os brancos (camisa, porta) e reprova na hora.
       - Valide a exposição primeiro, glow e grão depois.
    5. **Glow pede altas mais baixas** ("como vai aplicar glow, tem que descer mais o stop do highlight"): a zona das altas desce ~1/3 de stop (brancos ~84% depois do glow), com pele e meios intactos.
    6. **Glow 5% + grão leve.**
       - Não há API de script para ResolveFX, então o `finish.py` aplica com ffmpeg em masters ProRes: Pro-Mist em screen 0,05 (gblur 12), glow de altas em screen 0,12 (joelho `0/0 0.50/0 0.80/1 1/1`, gblur 26), grão de luma `noise c0s=4` temporal.
       - Os parâmetros ficam em `finish` no project.json. Mostre um recorte a 100% de grão leve contra médio; o padrão é o leve.
    - **LUTs:** um por pessoa e câmera, `grade_lut: {"<pessoa1>": {"A": .., "B": ..}, "<pessoa2>": {..}}`, com nome de arquivo novo a cada versão. Em timelines que existem, aplique com `davinci_apply_lut.py` (ONLY em lotes, confere GetLUT), sem rebuild.
    - Confira o cubo contra o look em Python com ffmpeg `lut3d` num quadro (diferença média ~0,5/255).
    - **Câmera secundária estourada, cor diferente entre A e B, pedido de "mais frio":**
      - **Case na pele E na roupa.** Ganhos por canal resolvidos só na pele deixam uma camisa azul 20% mais cinza em B.
        - Ajuste uma matriz 3×3 em luz linear na pele + camisa + paletó (erro relativo, para roupa escura contar; confira se as caixas não pegam a lapela), regularizada para os ganhos da pele.
        - Ganho por canal só quando as regiões pareadas são todas de um matiz (pele e camisa rosa), senão verdes e azuis derivam.
      - **Mais frio:** R ×0,975, B ×1,035 linear nas duas câmeras, antes do look.
      - **Meça o estouro na fonte primeiro:** marque em magenta, num still, todo canal ≥ 250. Roupa ou janela estourada na câmera não tem detalhe a recuperar: só nível e cor mudam.
      - **Comprima o topo de B pela LUMA e escale o RGB pela razão**, para matiz e saturação se manterem. Brancos descem ~1 stop (80 → 68%) e o rosto fica no nível de A (pele B/A 0,91 a 1,00). Croma +5% no geral e +12% no topo comprimido.
      - Nunca comprima altas por canal: descora as cores claras (saturação −15% entre 55 e 70% de luma e −35 a 50% acima) e a imagem lê mais estourada. Um roll-off que só leva os brancos de 82 a 77% é invisível.
      - Baixar B inteiro em 1/2 stop deixa o rosto 0,4 a 0,7 stop mais escuro que em A e pula no corte.
      - Quando a pessoa repete "estourado", mexa cerca de 1 stop, não 1/4.
      - Antes de qualquer re-render, mande prints de pares A|B com o acabamento inteiro (glow + grão). Ponha a versão atual na primeira linha, meça a pele B/A de cada opção e deixe a pessoa escolher.
      - **A devolução de croma pula a pele.** Devolver croma por igual deixa a pele de B 6 a 24% mais saturada que a de A ("pele amarela"). Pese por uma janela de matiz de pele (117° ± 20° em atan2(Cr, Cb)) e resolva o fator da pele para saturação B/A = 1,00.
      - **Exposição: leia os scopes contra a OUTRA pessoa.** Rosto a 53 a 56% contra 38 a 45% da outra pessoa, lado iluminado ~78% no nível da janela e pretos a 1%: correção de ~−1/3 stop no rosto (mediana ~48%, pico ~61%), janela ~69%, pretos ~3%.
      - Nunca puxe uma janela abaixo do rosto que ela ilumina: vira uma placa cinza.
      - "Tira o highlight da janela e do rosto… pode deixar um pouco mais claro" = altas do rosto para BAIXO, o resto para cima.
      - **Pele laranja com números casados:** confira o matiz. Pele a 118 a 122° contra 108 a 112° da outra pessoa, e uma janela ciano ao lado do rosto soma laranja por contraste. Correção: matiz da pele −6° para o rosa, croma −8% e brancos de janela neutros.
      - **Máscaras (no lugar de power window):** a API do Resolve não tem windows nem qualifiers (só Magic Mask e mattes de clipe que pedem ligação manual). O `finish.py` aceita `"finish": {"masks": {"cube", "who", "cam", "dir"}}`:
        - Em todo plano `<who>` `<cam>` (intervalos de quadro do cuts.json), ele mistura o cubo usando `<dir>/<tomada>_<cam>.png` como peso, antes do glow.
        - É um `maskedmerge` por tomada com `enable='between(n,a,b)+…'`.
        - Os stills de máscara são finitos (`-t`) e a saída é limitada a `total_frames`, porque o maskedmerge desse ffmpeg não tem `shortest`.
        - Máscara de exemplo: borda direita do rosto (pele nos 70% de cima e nos 62% da esquerda, maior mancha; tijolo do lado de fora da janela tem cor de pele) sobre todo quadro usado a cada 0,5 s, depois +40 px e um smoothstep de 110 px.
        - Folhas de conferência em `masks/check_*.jpg`.
        - Confira contra um render sem máscara: idêntico fora dos planos, só o lado da janela muda dentro, e as bordas caem nos quadros exatos.
        - Diga no LEIA-ME que a máscara não está na timeline do DaVinci.
    - **Reclamação de áudio** ("zunindo… não está clean… use o tratamento de IA… bota um compressor"):
      - Primeiro ache o ruído nas pausas com um espectro (ex.: tons de ar-condicionado em 149/413/472/647 Hz, +20 dB acima do piso; vento abaixo de 80 Hz).
      - Depois rode `davinci_audio.py` com `"audio_ai"` no project.json: Voice Isolation 100 na trilha A1, mais o Dialogue Leveler em cada item A1 como compressor.
        - VI 80 e 100 quase não diferem (pausas −12,5 contra −14,8 dB, fala −0,7 dB nos dois).
        - O leveler leva o LRA de 8,1 para 5,3 LU, sem degrau nos cortes.
      - Depois `"finish": {"audio": {"highpass_hz": 70, "loudnorm": {"I": -16, "TP": -1.5, "LRA": 11}}}`, para o `finish.py` fazer loudnorm em duas passadas na entrega.
      - Render só de áudio no Resolve (`ExportVideo False`, wav) não inicia. Para testar, renderize um mov (ProRes Proxy + lpcm).
      - **Armadilha:** depois dessa tentativa só de áudio, o primeiro job das filas seguintes renderiza **sem vídeo**, mesmo com o job listando `IsExportVideo: True`.
        - Correção: `SetRenderSettings({"ExportVideo": True, "ExportAudio": True})` sozinho primeiro, depois as configurações completas, com um job descartável de 5 quadros antes do real.
        - **Sempre rode ffprobe em todo master procurando a trilha de vídeo antes do finish.py.** O finish.py falha num master só de áudio.

12d. **Rec.709 antigo com uma câmera variando a exposição** (câmera em manual com nuvens passando). Pedido típico: "mais moderno, pele menos magenta, equilibrada, grão + halation + glow 5%, premium".
    - **Diagnostique em âncoras, por câmera.** O `measure_regions.py` recebe caixas lidas num still com grade (`grid/*.jpg`): pele (máscara YCrCb), sofá cinza, camisa e blusa, em instantes A|B sincronizados. Leia em Oklab L/C/h.
      - Pele natural fica em h 49 a 55°. Exemplo medido: A em 11 a 22° (magenta), B em 34 a 43° (avermelhada).
      - Amostre também o nível de pele de cada tomada nas duas câmeras: uma câmera varia, a outra fica estável.
    - **Exposição por plano (`shot_trims.py`):**
      - Meça a pele crua em 3 quadros de cada item V1/V2 e ajuste para a referência da câmera em passos de 0,1 stop, limitado a ±1,2.
      - Sem isso, câmera em exposição manual sob nuvens pulsa a cada corte A/B (ex.: −0,9 stop em 5 min).
      - Exemplo: A pediu −0,5 a +0,6 stop, B ±0,2, total de 15 LUTs.
    - **Véu de flare:** a câmera de frente para as janelas tem pretos levantados e azulados que acompanham a exposição. Tire DEPOIS da normalização de exposição, como constante: flare = 0,5% mais escuro normalizado de A menos o de B.
      - Offset ajustado na razão blusa/sofá antes de normalizar esmaga as tomadas mais escuras.
    - **Cor:**
      - Matriz 3×3 em luz linear ajustada em pele, sofá, camisa e blusa. Cada quadro é normalizado pelo nível da pele, o sofá pesa 3, e uma regularização puxa para o balanço de branco do sofá.
      - Depois, ajustes por banda em Oklab por câmera: matiz da blusa de A, croma da camisa.
      - Depois um puxão pequeno da pele para h 48, limitado a ±22° em volta de 40°.
      - **Proteja os lábios.** Pese o puxão da pele pelo croma, para C > 0,068 não mexer: um puxão largo deixa os lábios laranja (h 24 → 42).
    - **Look:**
      - contraste log fílmico + Kodak 2383 a 65% (Rec.709 → linear → Cineon, −0,45 stop);
      - modelagem de saturação em Oklab;
      - split tone;
      - **ombro de altas na LUMA** com RGB escalado pela razão (joelho de A 0,72 → topo 0,885; B, que pega mais janela, 0,62 → 0,86) → janelas ~82 a 84% depois do glow nas duas;
      - um pé de luma pequeno em A.
    - **Entregue os stills.** Use `stills_rec709.py`: uma grade A|B por opção com o acabamento, mais uma folha de recortes a 100%. Meça a pele B/A (alvo 0,95 a 1,07) e os brancos das janelas.
    - **Asse e aplique.**
      - O `bake_luts.py` assa um cubo por (câmera, ajuste) com nome versionado.
      - O `davinci_apply_shot_luts.py` põe o LUT de cada item V1/V2: V1 ordenado pelo início = segmentos 1:1, V2 = os segmentos que têm outro ângulo. Ele lê de volta o `GetLUT`.
      - Confira um cubo contra o look em Python com ffmpeg lut3d (média ~0,4/255) e um `ExportCurrentFrameAsStill` contra ele (~2/255).
    - **Acabamento:** o `finish.py` aceita chaves opcionais de halation: `"hal_knee": "0/0 0.62/0 0.95/1 1/1", "hal_rgb": [1, 0.3, 0.05], "hal_sigma": 8, "hal_screen": 0.30`, ao lado do glow (mist 0,05 + altas 0,12) e do grão c0s 4.

13. **Render:** `EDIT = r"…"; PREV = "v1"` (sem PREV no primeiro render) + exec do `davinci_render.py`.
    - O H264_NVIDIA do Resolve ignora o `VideoQuality` em kbps (sai sempre ~16 Mbps).
    - Com acabamento de fora, renderize masters com `OUT = EDIT + r"\render_base"; FMT = ("mov", "ProRes422HQ")` (~2,5 GB por short).
    - Depois rode `python $S/finish.py`, que escreve `EXPORTS 16x9\NN_*.mp4` (H.264 ~20 Mbps: VideoToolbox no macOS, NVENC CQ18 com NVIDIA, senão libx264 CRF 16; tags BT.709, PCM → AAC 320k).
    - Glow e grão não estão na timeline do DaVinci: diga isso no LEIA-ME.
    - Leva ~2 min por short a partir de UHD HEVC. Acompanhe pela pasta EXPORTS com um bash em segundo plano (ou Monitor) e confirme `GetRenderJobStatus` = Complete.
14. **QA dos renders:**
    - `python $S/lipsync.py`: todo plano com atraso abaixo de 1 quadro, ou seja, < 42 ms (típico 10 a 30 ms).
    - ffprobe nas especificações.
    - Junte o quadro de 1,5 s de cada exportação numa grade 3×3 e olhe (abertura na frontal, com cor, coisa redonda redonda).
    - Com desqueeze preenchendo, faça também uma folha de contato por short (quadro do meio de cada plano) e procure rosto cortado nas laterais. Corrija com `"pan": [[short, indice_seg, pan_px, "motivo"]]` no `project.json` e renderize de novo esse short (ex.: um único `-120` resolve um plano).
15. **Documentos:** `python $S/cutlist.py vN`, depois escreva ou atualize o `LEIA-ME.md` (estrutura descrita em Entrega, parte 1).

## Rodada de notas (vN+1)
Guarde `shorts_spec.py`, `build_cuts.py` e `cuts.json` como `_vN` primeiro. Leve os tempos das notas da pessoa para os segmentos com o `cuts.json` (`rec`/FPS = tempo no short) e trace a energia ali. Corrija a causa no motor ou no spec, não só um ponto, e rode de novo os passos 7 a 15. Responda em português: o que mudou, as durações novas e o que ficou como estava e por quê.

**Notas do revisor do cliente num short só, depois que a pasta do projeto saiu do disco** (notas em inglês, timecodes HH:MM:SS:FF, sobre uma versão que o editor deles já vestiu com SFX):
- **Refaça só aquele short a partir das tomadas.**
  - Diga à pessoa exatamente quais arquivos de câmera baixar, lidos dos cortes antigos e do project.json (tomada → nomes de arquivo da CAM A/CAM B). A plataforma de origem ordena em "Custom", então o arquivo pode estar no fim da lista.
  - Espere o log de download completar e o ffprobe dar a duração inteira. MP4 parcial não tem o átomo moov.
  - Monte um `_EDIT` novo só com essas tomadas (`"footage": ""` quando os arquivos estão na raiz). Sincronize e transcreva de novo.
  - Recrie o spec e os overrides desse short. Uma passada nova do Scribe muda algumas grafias ("ol'" e "old"), então as frases podem pedir ajuste. Confira que o short refeito bate com a duração entregue antes de mudar qualquer coisa.
- **Leve os timecodes para uma retranscrição do áudio montado, não para o spec.** A diagramação das notas pode parear um timecode com o item errado (uma nota "corta o 'so…'" ao lado de 01:03:15 pode se referir a um "So…" solto em 0:06).
- **"Deixa respirar depois de X":** termine X dentro do silêncio dele (override `end`) e comece o pedaço seguinte ~1,2 s antes, em ruído de sala limpo (override `start`). Isso dá ~1,5 s com o rosto calado da pessoa, e nunca enche com riso ou respiração de alguém.
- **"Sobe o áudio dele, os SFX cobrem":** exportações perto de −28 LUFS (áudio de câmera, sem loudnorm) ficam enterradas pelos SFX de outro editor.
  - Nivele por plano: RMS da fala (quadros acima do percentil 40) em direção à mediana do short, 75% da diferença, limitado entre −3 e +6 dB. Ponha como `AudioVolume` do A1 na timeline.
  - Depois finalize o áudio do render com ffmpeg, copiando o vídeo: `highpass=f=70,acompressor=threshold=-28dB:ratio=2.5:attack=8:release=150:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=11` (duas passadas), AAC 320k.
  - Resultado de referência: −16,1 LUFS, TP −1,5, LRA 7,9 → 4,2.
  - **−16 LUFS é o nível padrão de entrega** de depoimento.
- **Legendas:** gere um `.srt` da transcrição do verify do corte final, para ficar em sincronia com a exportação. Quebre em pontuação e pausas (> 0,45 s), com ≤ 40 caracteres por legenda. Tire uh/um e falsos começos, use caixa de frase, e ponha Mom/Dad em maiúscula só quando usados como nome.
- No DaVinci, `RelinkClips(itens, pastaNova)` aponta de novo os arquivos de câmera movidos. Renomeie a timeline antiga para `_vN` em vez de apagar. Exporte de novo o still da galeria (DRX) do projeto, porque o `_EDIT\grade` antigo foi junto com a pasta.

## Ajustes do plano de ângulos (build_cuts.py)
- `GENTLE = dict(gentle=True, min_shot=4.0, bridge_max=1.6)`.
- O inserto lateral é partido numa pausa entre 3,5 e 6,5 s (ou nos 10 ms mais quietos, se não houver pausa).
- A frontal só ganha inserto lateral quando passa de `max_front` (16 s).
- Para mudar um short só: `CFG["<nome>"] = dict(GENTLE, max_front=12.0)`.
- `"lat_hold": 9.5` no `project.json` mantém inteira uma lateral de até 9,5 s, em vez de partir em lateral de 5 s + um resto frontal de 3 a 4 s.
  - Em respostas cheias de pausa, essa partição fica frenética (ex.: B4,6 A4,3 B4,3).
  - Subir `min_shot`/`bridge_max` não resolve ali, porque os flashes vêm da partição do inserto, não das pausas tiradas.
- Um plano de 2 a 3 s entre dois pedaços, em volta de uma deixa fora de câmera, pode ser alongado com um override `end` dentro da pausa antes da deixa (ex.: "passionate about it-" [direção: "Before"] "before, now…").
- O `cutlist.py` escreve toda palavra ouvida no trecho de áudio de cada segmento, de quem for. O `g["text"]` só segue o falante principal, e as falas mantidas da outra pessoa ("And I'm Amorim", "Saved my life") faltavam no CUTLIST.

## Nunca palavra solta
Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta. Exceção: termo-chave de destaque grande e colorido. ANTES de renderizar, rode uma checagem automática em todos os letreiros e só renderize com zero.
