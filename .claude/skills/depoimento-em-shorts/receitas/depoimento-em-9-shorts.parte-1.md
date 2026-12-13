# Depoimento em 9 shorts (padrão SEP), parte 1

> **Regra máxima: corte sempre pela forma de onda.** Nunca pelo timestamp do Whisper ou da transcrição (vem adiantado até ~1 s e come palavras). Cada borda em silêncio real ≥ 80 ms; vale curto dentro de palavra (p/t/k) não é silêncio; olhe ±1 s: se a fala volta logo, a pausa é no meio da frase e a palavra entra; vale entre palavras encadeadas se mede no áudio bruto. Palavra faltando na retranscrição final = erro de corte, nunca entregue. Detalhes na skill `corte-pela-forma-de-onda`.

Receita de depoimento de agente e cliente filmado com duas câmeras (e, às vezes, gravador separado) virando shorts 16:9 em timelines do DaVinci Resolve. Esta parte traz a entrega, as regras e os passos 1 a 11 (do reconhecimento às timelines). A parte 2 (`depoimento-em-9-shorts.parte-2.md`, ao lado deste arquivo) traz cor, render, QA, documentos, rodada de notas e os ajustes do plano de ângulos.

Fale com a pessoa em português. LEIA-ME e CUTLIST da entrega em português; as citações da transcrição ficam no idioma original.

## Entrega (não pergunte, é o padrão)
- 9 shorts, cada um de **90 a 120 s**, cada um abrindo num **gancho que para a rolagem** e chega à revelação na primeira frase:
  - 3 do ponto de vista do **agente** (AG1 a AG3);
  - 3 do ponto de vista do **cliente** (CL1 a CL3);
  - 3 **mistos** (MX1 a MX3), em que as falas do agente e do cliente se completam.
- **Nenhuma fala se repete** entre os 9. Respirações, erros e falsos começos saem sem cortar palavra nem tirar fala do contexto. A história flui.
- **Entrevista bilíngue** (cada resposta gravada duas vezes, por exemplo em português e depois em inglês): nunca misture idiomas no mesmo short.
  - Conte primeiro a fala única por idioma (um idioma só pode dar ~11 min, pouco para 9 × 90 a 120 s).
  - Pergunte à pessoa como dividir. Uma divisão aprovada: **12 vídeos, 6 por idioma, cada idioma com 2 AG, 2 CL e 2 MX**, numerados 01 a 06 EN e 07 a 12 PT, com `_EN_`/`_PT_` no nome da timeline.
  - "Nenhuma fala repete" passa a valer dentro de cada idioma.
- O casal pode ser também o agente (vende seguro e usou a própria apólice). Então AG = a fala de agente, CL = a história da família, MX = os dois.
- **DaVinci:** um **projeto novo** chamado "<CLIENTE> - Shorts 16x9".
  - Bins: Cam A, Cam B, Audio, Timelines.
  - Uma timeline por short, `01_AG1_<NOME>_<slug>` … `09_MX3_…`.
  - Trilhas: V1 é o ângulo ativo; V2 é o outro ângulo, com os mesmos cortes, **desligado**; A1 é o áudio mestre.
  - Cor de clipe por pessoa. Marcadores: vermelho = gancho, azul = beat (com a fala inteira na nota), amarelo = pausa dramática depois do gancho.
- **Cor:**
  - Se a pessoa fez um preset na galeria de Color (ex.: still "1.1.1"), aplique em **todos os clipes V1 e V2** e exporte com cor.
  - **Material log (S-Log3) sem preset: nunca exporte chapado.** Mande stills de algumas variantes e espere o ok (passo 12b, parte 2). O look SEP aprovado é o "Leica" (LUT `Leica\Leica L-Log to Rec.709 Gamma 2.4.cube`), com exposição casada por câmera e altas luzes mais baixas.
  - **Material Rec.709 sem preset: ainda assim faça cor** (passo 12c, parte 2). No mínimo, equilibre a câmera fechada com a aberta na pele. Look de película com glow e grão: mande stills e espere o ok.
- **Anamórfico:** equipes SEP podem filmar **anamórfico 1,33x** e nada nos arquivos diz isso (passo 1). Desfaça a compressão (`"desqueeze": 1.3333`, preenchendo 16:9) antes de montar. Render comprimido reprova.
- **Exportação:** `<root>\EXPORTS 16x9\NN_<timeline>.mp4`, H.264 1920×1080 23,976, AAC 48k. Versões anteriores vão para `_versao_anterior\<nome>_vN.mp4`.
- **Documentos:** escreva `LEIA-ME.md` (tabela, método, estrutura das timelines, o que ficou de fora e por quê, "o que mudou na vN") e `CUTLIST.md` (texto inteiro de cada beat).

## Regras que não se afrouxam
1. **Só corte dentro de silêncio real medido na energia do áudio**, nunca nos vãos da transcrição.
   - O ElevenLabs Scribe comprime pausas e marca o fim das palavras ~0,1 a 0,4 s atrasado.
   - Região de silêncio = ≥ 50 ms abaixo de um limiar adaptado ao ruído de sala.
   - Oclusões de plosiva criam "silêncios" de 30 a 40 ms dentro da palavra: nunca confie em vão abaixo de 50 ms.
2. **Micro vãos (40 a 90 ms)** se medem à mão com `trace.py` e vão para `overrides.json`. Lembre a grade de quadros de 23,976 (41,7 ms): confira em que quadro o corte cai de fato.
3. **Pausas naturais até 0,8 s ficam**; maiores encolhem para 0,4 s. Vício ou gagueira só sai quando o silêncio o isola dos dois lados.
4. **Câmera frontal primeiro.** Todo short abre na câmera de frente, e ela carrega 60 a 75% do tempo. A lateral é um **inserto de 3 a 7 s "para dar impacto"**.
   - Todo corte real troca de ângulo, para um corte que tira tempo nunca virar jump cut.
   - Tomada longa troca de ângulo **sem tirar tempo** (corte multicâmera limpo).
   - Nunca deixe um flash de 1 a 2 s de um ângulo: segure a pausa (ponte).
5. Quando a outra pessoa fala por cima, um "uhum/yeah" solto pode entrar; uma resposta real nunca é picada.
6. Respeite o que a direção diz no set, na transcrição ("isso não vamos usar", compliance: nenhum nome de seguradora). Leia a transcrição inteira, inclusive a conversa fora de câmera, antes de escolher os beats.

## Pipeline
`$S` = a pasta `depoimento-em-9-shorts/scripts/` ao lado desta receita. Rode todo script Python com **cwd = `<root>\_EDIT`**. Transcrição e `verify.py` precisam do Python do ambiente com a chave do Scribe (variável de ambiente ou `.env` desse ambiente, nunca no chat); o resto usa `python` comum. Prefixe `PYTHONIOENCODING=utf-8`.

1. **Reconhecimento.** Liste a pasta do material (pessoas / CAM A / CAM B / AUDIO / B-roll).
   - `ffprobe` nos arquivos (FX30 = UHD HEVC 23,976 com áudio PCM; o XML Sony `M01.XML` ao lado traz o timecode).
   - **Checagem de compressão anamórfica (obrigatória):** num quadro em resolução cheia de cada câmera, meça um objeto redondo numa parede de frente (relógio, prato, espelho) sobre uma grade de pixels. Razão altura/largura de ~1,33 = anamórfico 1,33x (lentes 1,5x dão ~1,5). `LensControlInformation status="none"` no XML (lente manual) é indício, não prova. Exemplo: relógio de 260×342 px = 1,33x.
     - **Confirme por câmera E por dia/ambiente com o teste de desfoque.**
       - Um círculo pode estar girado em relação à câmera, e rostos variam.
       - Lente esférica desfoca igual em x e y. Anamórfica desfoca mais na vertical na gravação comprimida.
       - Meça a largura da borda de 10 a 90% na horizontal, atravessando uma borda vertical, e na vertical, atravessando uma borda horizontal, do MESMO objeto plano e fora de foco: moldura de quadro na parede, tampa escura de poste contra janela, ponta de corrimão.
       - Anamórfico dá razões bem acima de 1 (medidas reais: 1,31 / 1,58 / 2,06 / ~2); lente esférica dá 1,00.
       - Evite objetos 3D e degraus com sombra: uma mesa leu 0,83 e uma máquina de escrever 3,04, os dois pela sombra.
     - **"A imagem está achatada":** a imagem descomprimida parece mais larga que os arquivos comprimidos que a pessoa viu antes. Revalide com números e mostre o relógio antes e depois, em vez de mudar o fator no olho. Fonte comprimida que "parece natural" ainda pode ser anamórfica: o teste de desfoque decide.
   - **Checagem de log:** leia `CaptureGammaEquation` no XML (`s-log3-cine` = log; planeje o look no passo 12b).
     Sem `M01.XML` ao lado dos arquivos? O mesmo XML NRT vem embutido no MP4: `(head -c 3000000 f; tail -c 3000000 f) | tr -c '[:print:]
' '
' | grep -o 'CaptureGammaEquation[^<>]*'` (também `modelName`, `Lens modelName`; sem nome de lente = lente manual, então faça a checagem anamórfica).
   - **Quadros para cor têm de ser decodificados como o Resolve alimenta o LUT.**
     - **Matriz:** arquivos Sony XAVC não trazem tag de matriz, e o ffmpeg então decodifica com BT.601. Passe sempre `in_color_matrix=bt709`.
     - **Faixa:** leia antes com `ffprobe -select_streams v:0 -show_entries stream=color_range`.
     - **XAVC HS S-Log3 da FX3/FX3A vem marcado `pc` (full).** O Resolve (Data Level do clipe: Auto) alimenta o LUT com P = code/1023, então extraia com `in_range=pc:out_range=pc`.
     - **Marcado `tv`:** P = (code−64)/876, então extraia com `in_range=tv:out_range=pc`.
     - Receita e prints feitos na decodificação tv com material full renderizam mais chapados que o print aprovado (sombras sobem, altas descem; rostos quase iguais perto do code ~444). A conferência por plano acusa (7/255 em vez de ~1,6). Correção: assar o cubo com o remapeamento de entrada P_receita = (1023·P − 64)/876 (`RESOLVE_FULL` no `bake.py`).
     - **Antes de renderizar o lote:** renderize o short 01, finalize e compare seus planos com a receita (≤ ~2/255 com grão). Só então renderize os outros 8.
   - A primeira tomada costuma ser conversa antes da entrevista (preparação, conversa fora de câmera sobre o sinistro ou a seguradora). Leia para achar as regras da direção, mas não corte dela.
   - **Confira se o original de câmera de cada tomada chegou** antes de dizer qualquer outra coisa à pessoa.
     - Conte os `.MP4` de cada câmera contra os arquivos `M01.XML`/`.pek` e as `Duration` dos XML.
     - XML sem o MP4 = arquivo nunca enviado.
     - O log do Drive dizendo "download concluído" não prova nada: baixar de novo só duplica a mesma pasta.
     - Confirme na própria plataforma de onde veio o material (pelo Claude in Chrome com a sessão da pessoa): tamanho das pastas e busca pelos nomes de arquivo (se só aparecem `.pek`/`.XML`, o vídeo não subiu).
     - Então diga à pessoa, sem rodeio, que os arquivos nunca foram enviados, para ela pedir à produção.
   - **Quando faltam os originais:** exportações "For Translation" do Premiere (UHD H.264 8 bits, ~5 Mbps, ainda S-Log3) dos clipes inteiros têm o quadro exato. Mesma duração do XML, mesmo tempo, então trocar pelos originais depois mantém a edição.
     - Meça como a exportação mapeou os níveis numa pessoa que tem os dois arquivos: regressão da luma da exportação contra a do original numa região parada.
     - Mapeamento medido: code8 = 16 + 219·code10/1023 (full → tv), croma igual dentro do ruído, cerca de −0,1 stop.
     - Então o Resolve (Data Level Auto, faixa de vídeo) lê a exportação com o mesmo P = code10/1023 do original, e o mesmo cubo `RESOLVE_FULL` serve.
     - Para os stills, extraia com `in_range=tv` e depois P_receita = (1023·P − 64)/876.
     - A 100% depois de +1,8 stop e do grão, a exportação 8 bits aguenta: sem blocos nem banding no rosto ou na parede branca.
2. **project.json** (não há modelo pronto: use as chaves abaixo e o `proj.py`, que as lê). Preencha:
   - client, agent, client_people, root;
   - tomadas `T01..` em ordem cronológica por pessoa, cada uma com who, A, lista B, master e front;
   - colors;
   - grade_drx: null por enquanto.
   - `master` é o WAV do gravador separado (Zoom "…Audio Extracted.wav") quando existe. Senão, a câmera com melhor relação sinal-ruído, que o `prepare_audio.py` imprime (ex.: Cam B ~37 dB contra 28 dB).
   - Tomadas de Cam A e B se pareiam por ordem e duração. Qualquer câmera pode partir uma tomada em vários arquivos: `A` e `B` aceitam lista (há câmeras que cortam a cada ~6 min).
   - Dois gravadores costumam repetir nomes de arquivo (ZOOM0001_TrLR.WAV por pessoa); o build acha o mestre pelo caminho inteiro, então tudo bem.
   - Câmera pode parar antes do fim da tomada: o plano de ângulos cai para a outra câmera, então confira `same_angle` no audit e reordene beats se surgir jump cut.
   - CAM A/CAM B direto na raiz (sem pasta Footage): `"footage": ""`.
   - **Câmeras de duas pessoas com os mesmos nomes de arquivo** (`Don_Cam A/C0001.MP4` e `Outra_Cam A/C0001.MP4`): `"clip_ids": "folder"`. O id do clipe vira `<PastaMãe>_<nome>` no cam8k, no sync.json e nas buscas do DaVinci (por File Path).
   - **Arquivos partidos em 4 GB (cartão FAT32):** a tomada continua num arquivo curto seguinte, com relógio contínuo (`creation_time` + duração). Liste os dois em `A`.
     - A correlação cruzada não sincroniza um arquivo de 2 s. Ponha o offset à mão: offset do principal + duração exata do principal (`nb_frames` × 1001/24000).
     - A cobertura é por arquivo, então um trecho que cruza a emenda cai para a outra câmera. Tudo bem.
   - Arquivos Zoom `…Audio Extracted.wav` ao lado do `ZOOMxxxx_TrLR.WAV` original são extrações do Premiere. Use o WAV original.
   - Confira onde cada pessoa foi gravada. Pessoa filmada noutro dia ou lugar é outro conjunto de tomadas, com seu gravador.
   - **Pessoa com UMA câmera só** (falta CAM B): liste o mesmo arquivo em `"A"` e `"B": [mesmo]` e ponha `"punch": {"<quem>": {"zoom": 1.5, "pan": px, "tilt": px}}`.
     - Plano de ângulos e sincronia funcionam iguais, com offset de B = offset de A.
     - O `davinci_build.py` põe ZoomX = desqueeze·zoom, ZoomY = zoom, Pan e Tilt nos itens "Cam B" dessa pessoa (achados pelo id da mídia) e informa `punched`.
     - No Resolve, +Pan move a imagem para a direita e +Tilt para cima, em pixels da timeline.
     - Fórmula: para pôr o ponto (u, v) da fonte em (fx, fy) do quadro, Pan = fx·1920 − (960 + (u·1920 − 960)·ZX) e Tilt = (540 + (v·1080 − 540)·ZY) − fy·1080.
     - Exemplo: rosto em (0,325, 0,295), zoom 1,5 → Pan 480, Tilt −148,5, rosto em (0,40, 0,33).
     - O punch de 1,5x numa fonte UHD descomprimida ainda fica 1:1 na horizontal a 1080p.
     - Confira um `ExportCurrentFrameAsStill` de um plano com punch. O LUT é o cubo A da pessoa para os dois "ângulos".
   - **Lapela que cai no meio da tomada** (o áudio da CAM A vai a silêncio digital e volta 26 dB mais baixo). Ache no perfil de nível a cada 30 s de cada câmera (percentis 10 e 90), não na relação sinal-ruído total, que um trecho mudo infla.
     - Monte um mestre híbrido: lapela até uma pausa real, depois o áudio da outra câmera, alinhado pelo offset de sincronia, nível casado na sobreposição (ex.: −3,1 dB), com crossfade de 20 ms.
     - Aponte `master` para ele (ex.: `"_EDIT/audio_master/T04_lavA.wav"`) e rode de novo prepare_audio, sync e transcrição dessa tomada.
     - Ponha a troca na pausa ANTES da resposta, nunca numa pausa no meio da frase: a mudança de timbre se ouve.
   - Chaves opcionais:
     - `"video_use"`: caminho do ambiente Python da transcrição e do verify (o que tem a chave do Scribe; padrão `~/video-use` ou a variável `VIDEO_USE`);
     - `"desqueeze": 1.3333` (anamórfico; ZoomX em todo item de vídeo, preenchendo 16:9);
     - `"grade_lut"`: um caminho, ou `{"A": caminho, "B": caminho}` por câmera. Os LUTs ficam na pasta de LUTs do Resolve, ex.: `.../LUT/SEP/` (`RESOLVE_LUT_DIR` e `LUT_SUBDIR` sobrepõem).
3. `python $S/prepare_audio.py` extrai audio16k/, zoom8k/ e cam8k/.
4. `python $S/sync.py` → sync.json. Confira que as três checagens de deriva ficam a menos de um quadro (< 0,04 s) do offset principal.
   - **Áudio de câmera quase mudo** (microfone quase desligado) dá offsets errados e checagens espalhadas.
     - Sincronize de novo com correlação cruzada em banda (300 a 3000 Hz), normalizada a cada meio segundo.
     - Limite o atraso a ±4 s em volta de uma previsão pelo `creation_time` (calibre o offset do relógio nas tomadas que sincronizaram bem).
     - Depois tire a mediana de janelas de 60 s a cada 30 s. Uma correlação na duração inteira trava em picos falsos.
   - Guarde o resultado cru como `sync_orig.json`.
5. `<python do ambiente> $S/run_transcribe.py` → transcripts/T*.json (roda ~5 em paralelo; tomadas longas não têm problema). Depois `python $S/readable.py` → transcript_all.txt.
   - O idioma vem de `"language"` no project.json (padrão `"en"`). **Confira antes:** detecção automática do Scribe numa amostra de 60 s por tomada (`call_scribe(wav, key, None, None)` → `language_code`). Forçar `en` numa entrevista em português devolve uma tradução em inglês.
   - **Entrevista só em português:** `"language": "por"` (transcrição e verify), `"fillers": ["ha", "hum", "hm", "hmm", "mm", "eee", "ee", "aaa"]` (substitui a lista em inglês: **"um" é artigo em português** e nunca sai) e `"keep_repeats": ["que", "nao"]` ("o que que é", "não, não" são idiomáticos, não gagueira). A regra de gagueira também ignora repetição que atravessa fim de frase ("pra eles. Eles dizem", "Recomendo. Recomendo.").
   - **Tomadas bilíngues: o Scribe traduz e some com trechos sem avisar.**
     - Com `language="en"` (padrão do run_transcribe), alguns blocos em português saem como tradução fluente em inglês e outros somem (um vão de 21 s com energia de fala).
     - Mesmo `language="por"` no arquivo inteiro já traduziu um bloco de 100 s para o inglês.
     - O que funciona:
       1. Transcreva a tomada inteira com `"por"`. O áudio em inglês continua em inglês.
       2. Confira cada vão da transcrição contra a energia do áudio.
       3. Retranscreva cada região suspeita sozinha (corte o wav, `call_scribe(..., "por")`, some o offset aos tempos).
       4. Encaixe em `transcripts/T*.json`.
     - Uma transcrição só passa a servir aos dois idiomas. Guarde a passada forçada em inglês em `transcripts_en/` só para consulta.
     - Reconheça um bloco traduzido pelo contexto: a direção diz "primeiro em português" ou "isso não é inglês", e vem uma retomada em inglês.
   - `wordtools.norm` e `verify.py` dobram acentos, então "é"/"à" continuam tokens (sem isso, frases em português não resolvem).
   - `verify.py` retranscreve em português o short cujo nome tem `_PT_`.
   - O Scribe também inventa palavras curtas no início das tomadas ("Ah, ok." antes de "We always…", que o verify mostrou não estar no áudio). Apague da transcrição depois que o verify confirmar.
6. **Leia tudo e escreva a edição.** Rotule os falantes do Scribe (entrevistado, direção, equipe) por tomada, leia a transcrição inteira e anote as exclusões da direção. Depois escreva `_EDIT/shorts_spec.py` (modelo `depoimento-em-9-shorts/templates/shorts_spec.example.py`):
   - Beats são pedaços `P(tomada, frase_inicial, ~inicio_s, frase_final, ~fim_s)`, com os tempos do Scribe para a primeira palavra de cada frase.
   - Mire em 100 a 115 s de fala crua por short, porque o encolhimento de pausas e as pontes mudam um pouco a duração.
   - Ganchos: a revelação vem primeiro ("I get a call one day… he said 'I've had a heart attack'", "after putting $17,500… they offered me $559,000").
   - Prefira as retomadas corrigidas pela direção. Pule conversa fiada.
7. `python $S/resolve_spec.py`: toda frase tem de resolver (corrija a frase ou o tempo no ERR).
8. `python $S/check_bounds.py` aponta bordas de pedaço sem silêncio limpo. Usa o mesmo limiar adaptado ao ruído de sala do motor.
   - **Ruído de sala constante** (ar-condicionado; relação sinal-ruído de banda cheia ~18 dB): ponha `"analysis_band": [300, 4000]` no project.json. A análise de energia e silêncio roda na banda da fala (~25 dB); o áudio da edição não muda. Sem isso, quase toda borda é apontada.
   - Para cada borda apontada, rode `python $S/trace.py T04 908.8 909.8` (faixa de energia a 10 ms por caractere, em que espaço = < 10% do nível da fala) e corrija de um destes jeitos:
     - leve o início ou o fim para uma frase vizinha com silêncio real;
     - estenda até o fim da frase;
     - se existe um vão real ≥ 40 ms que o Scribe marcou errado, ponha em `overrides.json` (`start`/`end`: `[tomada, tempo_scribe_arredondado_2, corte_real_s, "motivo"]`).
   - Um espectrograma do `spec.py` (com as palavras desenhadas) resolve os duvidosos: oclusão de plosiva contra pausa real, onde termina um falso começo.
   - Para tirar um falso começo dentro da frase ("at age 30 th- 32"), parta o pedaço em dois em volta dele e ponha overrides `start`/`end`. A troca de ângulo esconde o corte.
   - **Retomadas da direção** ("fala essa palavra de novo… a gente encaixa"): mantenha a imagem e troque só o áudio.
     - `overrides.json` `"audio_patch": [[tomada, dst_s, src_s, dur_s, ganho_db, "motivo"]]`: dst é onde começa a palavra embolada, src é a retomada, e a duração é a mesma.
     - build_cuts, verify e o build do DaVinci levam o patch (A1 vira 3 itens, o do meio com AudioVolume = ganho).
     - Confira no verify: a palavra que saía errada ("insurable" no lugar de "uninsurable") tem de sair certa.
9. `python $S/build_cuts.py` → cuts.json (motor de energia mais o plano de ângulos com frontal primeiro).
   - **Ajustes por short** vão no spec: `dict(kind=…, title=…, cfg=dict(bridge_tail=2.6, bridge_max=1.8, min_shot=6.0, max_front=24.0), beats=[…])`. O resolve_spec copia `cfg` para o resolved.json e o build_cuts aplica por cima do GENTLE.
     - `min_shot`/`bridge_max` maiores guardam mais pausas, então há menos cortes e mais tempo de frontal. Use em shorts emotivos, cheios de pausa.
     - `bridge_tail` guarda uma pausa emotiva em vez de deixar um plano final de < 3 s (ex.: "I called Don… and he came right away").
   - **Câmera que para antes do fim da tomada:**
     - o plano de ângulos segue a câmera que está gravando de fato;
     - troca de lateral para frontal só acontece onde o outro ângulo cobre os 4 s seguintes;
     - um corte dentro de um pedaço que cairia na mesma câmera guarda a pausa (nada de jump cut).
     - Espere menos frontal ali (ex.: 55%) e diga o porquê no LEIA-ME.
   - O removedor de vício e gagueira nunca corta palavra mantida (um "Um, it would tell you" colado perdia "it would" sem a trava). Se um "um, and" colado deve sair, parta o pedaço com um override `start`.
   - Depois rode `python $S/audit.py`:
     - todo corte `noisy` é inspecionado com trace.py e corrigido ou provado seguro (ex.: o corte cai antes do ataque de uma palavra);
     - o plano mais curto fica com ≥ 3 s;
     - emenda no mesmo ângulo só se for invisível.
   - Depois `python $S/clipcheck.py`: toda borda de corte real tem de estar quieta, e não pode haver energia de fala entre um corte de SAÍDA e o ataque da palavra seguinte.
     - **Armadilha da oclusão:** a busca da saída aceita um silêncio que começa até 0,25 s antes do fim da palavra no Scribe. Uma oclusão de 50 a 80 ms dentro da ÚLTIMA palavra passa, e o corte come a sílaba final ("crítica" perdeu o "ca": oclusão 191,88 a 191,95, "ca" 191,96 a 192,07; "restabelecimento" perdeu o "o" fraco final). O audit.py sozinho não pega todas.
     - Corrija com um override `end` dentro do silêncio real depois da palavra, confirmado no trace.py.
     - Alertas de ENTRADA cuja energia é a cauda da palavra anterior são falsos positivos.
     - **Armadilha da palavra arrastada:** no trace, `' '` é < 10% do nível da fala e `'.'` é 10 a 20%. Uma fricativa (o /ss/ de "pessoas") lê como `'.'`, igual a silêncio.
       - Vogal final arrastada pode passar 0,35 s do fim marcado pelo Scribe.
       - Uma queda interna de 0,2 s antes de um "-ma" nasal ("linfoma") não é murmúrio: cortar ali deixa "linf".
       - Decida esses finais no espectrograma (`spec.py`): harmônicos = ainda é a palavra.
     - **O tempo do Scribe mente:**
       - Ele pode emitir uma cópia de um trecho com palavras de duração zero (todas no mesmo tempo, ex.: 910,00, quando a fala real começou em 908,98).
       - Ele pode começar uma palavra 0,3 s atrasado (um estalo de lábio antes de "eu quis").
       - Confie no espectrograma e na energia, e ponha o corte antes do ataque real.
       - O verify ouve um estalo de lábio como "te". Mantenha o estalo em vez de cortar dentro da palavra.
     - **Sala barulhenta:** onde o ruído de sala passa de ~10% do nível da fala (ar-condicionado +14 dB), audit e clipcheck apontam toda borda pelo piso de ruído. Trace cada borda e aceite as que são só ruído.
10. `<python do ambiente> $S/verify.py` monta o áudio de cada short, retranscreve e compara com o roteiro.
    - Só pode sobrar variação de transcrição (gonna/going to, vícios). Tudo o que estiver cortado ou vazando numa borda se corrige.
    - Depois zere o `adjust.json` (`{}`); os ajustes automáticos dele não são confiáveis.
      - **O build_cuts.py lê o adjust.json.** Zere ANTES do próximo build_cuts, não só depois do verify: um rebuild com os ajustes do primeiro verify já empurrou um corte 0,31 s para dentro do "É" de uma frase.
    - O Scribe comprime vícios e falsos começos, então é no verify que eles aparecem. Exemplos:
      - um "um" antes de "groceries" e antes de "I know the kids";
      - "Uh, again, our, our, a lot of" transcrito como "Again, a lot of";
      - um "I" em 150,99 que o Scribe pôs em 151,14 (o corte comeu).
      - Leve o tempo do verify para a fonte com o `rec` do segmento, trace, parta o pedaço e ponha overrides `start`/`end`.
      - "insert" de uma palavra que o Scribe marcou atravessando um vão de corte é só artefato de texto. O áudio está certo.
11. **DaVinci** (MCP do DaVinci Resolve, com o aplicativo aberto; os scripts rodam dentro do Resolve pela ferramenta de script do MCP). Monte em lotes, porque uma chamada expira em 60 s (o script continua rodando, mas o relatório se perde):
    ```
    EDIT = r"<root>\_EDIT"; NEW_PROJECT = True; ONLY = [1, 2, 3]
    exec(open(r"<caminho completo de $S>\davinci_build.py", encoding="utf-8").read())
    ```
    Depois rode de novo com `ONLY = [4,5,6]` e `[7,8,9]` (NEW_PROJECT não atrapalha depois que o projeto existe). Todo campo do relatório tem de vir verdadeiro ou completo (all_appended, length_ok, v1_a1_locked, graded, desqueezed).
    - Rode antes `ONLY = [99]` para criar o projeto e importar a mídia sem timelines. Importação grande mais 3 timelines pode passar de 60 s.
    - **Dois gravadores em níveis diferentes:** meça os trechos usados de cada pessoa (ebur128 integrado e true peak). Depois `"audio_gain_db": {"Don": -3.7}`, que vira AudioVolume em todo item A1 dessa pessoa.
      - Case para baixo, nunca para cima: não há limitador, e os picos da voz mais baixa estourariam.
      - Referência: as duas vozes perto de −30,4 LUFS.
      - Leia de volta `GetProperty("AudioVolume")` em alguns itens A1.
    - Timeline refeita vai para o fim da lista, então procure timelines **pelo nome**, nunca com `GetTimelineByIndex`.
    - Confira a saída real com `OpenPage("color")` + `tl.SetCurrentTimecode(tc)` + `p.ExportCurrentFrameAsStill(png)`. Coisa redonda tem de sair redonda e o look tem de bater com os stills aprovados.
    - `GetSourceStartFrame` lê 1 quadro a menos na maioria dos itens (arredondamento de subquadro). Não faz mal: V1 e A1 ficam iguais, e o lipsync confirma.

Continua em `depoimento-em-9-shorts.parte-2.md` (passo 12 em diante).
