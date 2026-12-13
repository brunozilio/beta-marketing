# Filmes com IA: prompt, armadilhas, conferência e acabamento

Continuação de `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia.md` (lá estão também os nomes de ferramenta
do MCP de geração usados aqui).

## 1. Prompt do Seedance 2.5, bloco a bloco

Formato de entrega à pessoa: primeiro a lista de anexos e o modo, depois o prompt num bloco de código só.
```
Anexos (na ordem): 26 (fachada vista da praia), 14 (pai), 17 (filho), 19 (objeto de cena), 25 (fachada da rua)
Modo: multi_reference · 16:9 · 8 s · 1080p rascunho · gerar_audio true · direcao_de_arte false
```
Prompt em inglês, com o NEGATIVE dentro do mesmo bloco. Tags minúsculas sem espaço (`@image1`) na ordem do envio e só
para o que está anexado (ou "Image 1 is …"). Proporção não vai no texto, vai no painel. Limite do campo: 10.000
caracteres no `gerar_video` do Studio; o limite muda entre versões do app e do MCP: conferir antes de colar um prompt
longo.

Ordem dos blocos:
1. **Cabeçalho**: duração, quantos planos, como se ligam, tempo real. Ex.: "An 8-second film scene made of three shots
   joined by clean hard cuts, three different camera angles on the same moment in the same place, real time inside
   every shot, 24 frames per second, 180-degree shutter, no slow motion, no speed ramps, no dissolves." + uma frase de
   sentido.
2. **STYLE LOCK** (padrão da casa): "an intimate art-house feature photographed on a Leica cinema camera with
   vintage 2x anamorphic lenses. High micro-contrast with soft overall contrast, dense midtones, highlights that roll
   off slowly into a creamy white, cool shadows that keep their detail. Out-of-focus highlights become tall vertical
   ovals, straight lines bow gently near the edges, softer darker corners, a thin restrained amber flare only where the
   sun enters the frame. Natural light only. Real skin. Not a real-estate advert, not a render." Variações aprovadas:
   câmera ARRI com anamórfica Leica (aberração sim, flare não); ARRI Mini LF, 35 mm, 2.39:1, pele real, câmera na mão;
   Kodak 500T à noite; drone: "raw, unedited drone video clip… small-sensor drone camera look… no colour grade". Grão,
   halation e aberração fortes ficam para a pós.
3. **NO ON-SCREEN TEXT, CRITICAL.** Letreiro que já existe na arquitetura fica exatamente como está e em nenhum outro lugar.
4. **O LUGAR / GEOGRAPHY / FLOOR PLAN, CRITICAL.** O espaço como mapa (esquerda, direita, frente, atrás, distâncias) e
   que nada muda. Sem isso o modelo fecha a planta.
5. **THE PEOPLE, CRITICAL.** Número exato; de qual imagem vem cada rosto e corpo; idade; roupa no texto fixo;
   comportamento. "In every shot they are the same people. Nobody morphs, swaps faces or changes clothes; nobody else
   exists." Todos em quadro desde o primeiro frame ("never fades in"): quem entra no meio surge como fantasma. No máximo
   cinco pessoas perto da câmera, cada uma com zona fixa e cor de roupa bem diferente. "People belong to the light of
   the place."
6. **Objetos, CRITICAL**: texto fixo da bíblia, de qual imagem vem, o que nunca acontece.
7. **ASSETS**: o que cada imagem controla e o que não controla ("None of the images controls the framing.").
8. **SHOT 1, 0.0 to 2.5 s, NOME**: tamanho, lente, altura, movimento, ação; os tempos somam a duração.
9. **PERFORMANCE**: ninguém atua nem olha para a lente; gesto pequeno e real; toda ação tem consequência visível.
10. **LIGHT AND COLOUR**: hora, de onde vem o sol em relação à câmera, temperatura em K, exposição, "no colour grade, no
    teal-and-orange"; a luz é travada no mesmo instante em todos os planos.
11. **PHYSICS**: peso, pele molhada, tecido que atrasa, pés que afundam, parallax correto.
12. **AUDIO**: "SOUND EFFECTS ONLY, NO MUSIC: no score, no soundtrack, no song, no melody, no pad, no drone tones." SFX
    concretos na ordem dos planos; fala só se combinada, entre aspas e com o segundo.
13. **LOCKS**: o que não pode mudar.
14. **NEGATIVE** (base da casa): "3D render, CGI, archviz, game engine, plastic skin, wax figures, mannequins, cloned
    people, identity swap, face change between shots, clothing change, person appearing, person disappearing, extra
    people, beauty retouching, smoothed skin, composited people, shadowless people, perfect asphalt, warped architecture,
    changing floor count, melting slabs, a different building, changed or misspelled lettering, new text, logos, posing,
    looking at camera, slow motion, speed ramp, zoom, whip pan, static locked-off shots for the whole scene, perfectly
    round bokeh, heavy lens flare, orange and teal, HDR glow, oversaturated sky, subtitles, watermark, music".

A bíblia do estúdio de geração (`acervo/<pasta do estúdio>/zimPromptBible.parte-*.md`) tem a mesma espinha em 16 slots, a escada de FOV, a biblioteca
de cor (GRADE LOCK), a assinatura de movimento multicut, os adaptadores por motor (inclusive a saída em chinês para o
Seedance 2.5), os protocolos de diálogo, lipsync, sujeito estático e aéreo, e um diagnóstico sintoma → correção.

### Receitas por tipo de take
- **Multiplano (padrão)**: 3 a 6 planos em 8 a 15 s numa geração só (picar em takes separados muda objeto e luz).
  Numerar com tempo ("SHOT 1 [0.0-2.5 s] …"). O motor corta ANTES do tempo pedido (2,5 / 5,5 / 8,5 viraram 2,29 / 4,79 /
  7,71): medir os cortes reais e montar pela medida. Até 5 planos por take confirmados em produção.
- **Take contínuo (rolagem)**: "One single unbroken STEADICAM take", "travels forward along one straight line", "its
  height changes slowly and gradually", "still moving forward" em cada batida. Corte escondido: um objeto em primeiro
  plano tapa a lente meio segundo e permite virar 180°.
- **Keyframes como referência**: "Image 1 is the exact opening frame. Image 2 is how the frame looks at about 6
  seconds." Testar a luz em still antes (~24 cr) com `direcao_de_arte: false`: o take herda cor, luz e enquadramento.
- **Primeiro quadro**: `modo: first_n_last_frames` + `primeiro_quadro` + `proporcao: "adaptive"` ("21:9" é recusado),
  sem imagens soltas: o elenco tem de estar no quadro. A partir de um único still em cena de ação fica quase parado, cara
  de foto animada e som baixo: não usar como atalho.
- **Rosto escondido**: "THE WOMAN'S FACE IS NEVER SEEN", "lit only from behind"; conferir quadro a quadro (um flash
  frontal de 1 quadro revelou o rosto).
- **Sol coerente**: cena olhando para a terra de manhã: sol atrás da câmera e "sun over the land, god rays" no negativo;
  edição de vídeo não tira o sol.
- **Fala com lipsync**: faixa `.mp3` já na duração do vídeo, cada fala no seu segundo (silêncio com `anullsrc` e
  `adelay`), e o prompt dizendo de que segundo a que segundo.
- **Restauro de 480p vencido**: `gerar_video` em modo edit 1080p com fichas e prompt "RESTORATION ONLY", um plano só; ou
  upscaler externo.

## 2. Armadilhas do motor e de prompt

Câmera e movimento:
- Câmera travada + ação "calma" = foto congelada (parece frame rate baixo). Escrever verbos de
  movimento com tempo marcado para cada pessoa e MEDIR (diferença média entre quadros: o take parado deu 0,34, os vivos
  1,05 a 1,53, corte de aprovação 0,70; "pixels que mudam": foto parada 0,0%, cidade travada 0,1%, gente viva 3% ou mais).
- Plano reprovado por "longo e parado" não se conserta no prompt do take antigo: encurtar o slot e gerar take de 4 s
  com movimento real, dizendo a distância em metros e "visible travel in every single frame".
- Cada reroll re-sorteia TODOS os planos do bloco: manter o texto vencedor e mudar uma coisa só, ou cortar planos de
  takes diferentes.
- Prompt longo com muita gente faz o motor trocar a câmera de lado; num geral de 8 pessoas qualquer mudança no texto
  reembaralha o elenco. Contar as pessoas contra a lista do elenco antes de aceitar.
- `direcao_de_arte` vem ligada e puxa lente de cinema: desligar para drone bruto ou para luz já escrita.

Referências:
- Toda imagem anexada aparece em cena; objeto-chave sem anexo é inventado (objeto que o recorte da referência não
  mostra vira outra coisa).
- Referência manda mais que texto: prédio com 10 andares na imagem sai com 10 mesmo se o texto diz 30. Só dá para
  filmar o lado que existe em imagem.
- O NEGATIVE nunca nega uma forma que a folha mostra de outro ângulo. Detalhe indesejado que vem das referências não
  sai negando no texto: tirar as fichas que o mostram, mandar o logo antes nas referências e escrever na primeira linha o
  que mudou.
- Quando um elemento de plano de grupo não sai pelo texto, tire do quadro quem o carrega (ficha fora das refs + "OUT OF
  FRAME"). Menos refs deixam o elenco estável.
- Ficha de um personagem pequeno à parte gera gente a mais em cena: tirar a ficha e descrever em texto. Com 4 objetos
  numa ref, o motor troca um pelo outro: refazer com recorte só do objeto certo.
- Proporção da referência: o Seedance falha (e cobra) abaixo de ~0,4 e acima de ~2,5. Folha de referência em 2 colunas
  x 3 linhas (1956x1668) com quadros 16:9 (folha 3x2 é cortada).
- Quadro da cena antiga ou foto larga do lugar domina tudo: recortar só a janela ou a árvore.
- Referência de produto enchendo o quadro dita escala e contagem (3 biscoitos viram 3 enormes): tirar a ref, descrever
  a assadeira como objeto conhecido (40x30 cm, 10 biscoitos) e usar a régua do rosto ("do queixo aos olhos"). Comida na
  mão tem piso de ~0,8 da mão: para encolher, mude a encenação (meio comido, meio escondido, plano americano), não o
  número no texto.
- Placa ou estaca que está na foto de referência aparece no vídeo com ou sem texto contra: recortar a ref SEM ela; para
  "ser o lugar", a ref precisa vir da foto real do cliente, não de uma placa gerada.
- Vídeo de referência de pessoa vaza a roupa: "use @video1 only for expressions, never for clothes". Não descrever o
  suporte da câmera (ele aparece).
- Lote recusado como duplicata ("a equipe já fez isso") não é bloqueio: pedir com um `why` dizendo que é correção (qual
  nota, qual defeito, o que muda) e mandar um de cada vez.

Texto do prompt:
- Linha de TROCA vence linha de LOCK. Céu "pale soft grey-white" só ao meio-dia (virou nublado chapado). Contar objetos
  pequenos. Lado de marco geográfico não é garantido pelo texto. Anel de ondulação perfeito na piscina tem cara de CGI.
- **Nome de marca troca o produto** (o modelo põe o produto famoso no lugar): descrever sem a marca e negar o vizinho
  famoso ("NOT a …"). Nome de atriz e de marca fora do prompt; rosto de pessoa real nunca gerado.
- "about twelve umbrellas" gera uma grade: descrever gente espalhada AO ACASO, espaçamento irregular, poucos guarda-sóis
  desbotados diferentes entre si, "candid documentary", lista de ações variadas.
- "ruffles hair" leva a mão ao rosto: "FACES ALWAYS CLEAR", mãos só no cão e nos ombros.
- Sem cor dita com força, presentes saem vermelhos de bolinha: "only kraft or deep-green paper, not a single red object".
- Porta que pode abrir para fora inventa terraço com mar: "the door does NOT lead outside … never the sea" + negativos.
- "crossed eyes" vira olho revirado: pedir sorriso e "pupils always visible".
- Posição exata funciona escrita assim: "stops EXACTLY IN FRONT OF THE PEEPHOLE … the back of her head hides it"; "the
  father's hand never rises above the uncle's shoulder". "candles burnt to a third" é ignorado; "SHORT STUBS … one
  wax-dripped stub sharp in the foreground" traz a cera.
- Cor de líquido se resolve no texto: "bright, OPAQUE, vivid ORANGE freshly squeezed orange juice, cloudy with a little
  pulp … never red/purple/dark/amber/wine-coloured/clear". O motor põe pé no copo mesmo com "flat-bottomed tumbler, no
  foot": mudar a encenação.
- Marca aplicada em cena vira bolha; marca pronta no 1º quadro passa. Logo em biscoito comprido não sai (vira
  picolé): cortar antes e depois. Esconder o produto não serve: o produto da marca APARECE, igual ao plano herói.
- Produto chato em três quartos sem IA: refotografar a foto zenital com perspectiva e desfoque por código. Logo em
  objeto que se move: compor o vetor oficial na foto de referência e usar como primeiro quadro.

Imagem (Nano Banana, GPT Image, Muse):
- `editar_imagem` mantém a proporção original e recusa 3168x1344: sempre passar `proporcao` explícita (3168x1344 =
  "21:9"; 2752x1536 = "16:9"; 2528x1696 = "3:2"). Nano Banana 2.1 e Muse aceitam 1:1 2:3 3:2 3:4 4:3 4:5 5:4 9:16 16:9
  21:9; 2,33:1 e 1,80 são recusados.
- Nano Banana Pro em edição ignora pedido global de "realismo": só obedece lista numerada de mudanças físicas visíveis,
  objeto por objeto. Grão vem do prompt do vídeo ou do grade, não da edição. O 2.1 mudou a câmera sem pedir; para
  instrução espacial, o Pro.
- Render para foto: "This still looks like a 3D render. Re-photograph it for real. This is an edit, not a redesign." +
  câmera concreta (Sony A7R V 24 mm f/8 ou DJI Mavic 3 Pro), manter posição, "do not zoom, do not crop", texturas reais,
  luz de meio-dia com névoa (golden hour é a luz de todo render), prédio novo sem manchas, sem gente ou só pontinhos, "no
  CG smoothness, no HDR glow, no text, no watermark". Prompt curto em forma de ordem de edição; render nunca como
  primeiro quadro.
- Muse: base pronta, o Muse só acaba; pessoa real: imagem 1 = tela vazia no formato final, imagem 2 = a folha ("use
  Image 2 only as identity reference, do not reproduce the sheet layout"). 9:16 devolve 1152x2048.
- Troca de um elemento numa ilustração aprovada: ilustração como 1ª imagem, foto real como 2ª, "KEEP EXACTLY" e "CHANGE
  ONLY"; o Nano Banana 2.1 (24 cr) sai mais fiel que o GPT Image 2.6 (105).
- Com a parede de vidro quase de frente, o gerador traz a árvore de fora para perto (49% do quadro): "the window wall is
  NOT parallel to the picture" + tamanho medível.

Edição de vídeo (Clone, Ângulos): só plano B, e nunca como conserto de alteração do cliente. Entrada de 4 a 30 s;
até o plano com `executar:false` abre pedido de aprovação e congela a execução; cotação grátis por `estimar_custo`.
O modo padrão em 720p sai MAIS CARO que Premium 480p (4 s: 800 contra 525). `editar_video` escolhe sozinho um preset que mexe na cena inteira:
usar o modo troca direto, sem preset. A edição devolve o take mais escuro e saturado: curva por canal antes da LUT.

Formatos de saída do Seedance 2.5: "1080p" em 21:9 = 2206x946 a 24 fps (5 s = 121 quadros); o 480p é 992x432; o 1080 é
o mesmo quadro achatado 1,5% na altura (escalar para 2206x960).

## 3. Conferência do take e do filme

Antes de mostrar qualquer take:
1. Contar as pessoas em todos os planos contra a lista do elenco.
2. Achar cortes inventados: `ffmpeg -vf "select='gt(scene,0.08)',metadata=print"` (flash dá 12 a 14, corte seco ~25).
   Corte escondido: extrair TODOS os quadros e comparar vizinhos (razão acima de 6 sobre a mediana = corte seco).
3. Primeiro e último quadro de cada plano, nos dois formatos (16:9 e 9:16): o fim do take inventa close.
4. Espectro do áudio: o motor põe pad musical mesmo com "NO MUSIC"; avisar.
5. Geografia e luz: sol do lado certo, planta, hora do dia coerente entre planos.
6. Objetos e continuidade: o motor espelha mãos; nada some entre planos; recortar o detalhe do take ao lado do recorte
   da folha, nunca conferir por categoria.
7. Letreiros e placas: "sem placa" não tira placa que está na foto de referência.
8. Comparar com a peça de referência do job, não só caçar defeito técnico (take tecnicamente limpo ainda pode ser
   mal feito).

QA em três passadas: técnica (mesmo take, formato, corte escondido, nitidez, áudio); continuidade (objetos, roupa, sala,
luz contra os vizinhos); o trecho no filme (ação, respiro de cabeça, bordas, mãos, ligação com os vizinhos). Mesmo take
alta x rascunho: diferença média a 320 px em cinza entre 2 e 8.

Medir antes de opinar: "falso", "estático" e "muito longo" viram número (diferença média em cinza 240x104 via ffmpeg
rawvideo: média, mínimo, percentil 10 e quadros abaixo de 1,0).

Armadilhas de ferramenta na conferência:
- `ffmpeg -ss T` devolve o primeiro quadro com pts maior ou igual a T: num tempo de corte mostra o PRÓXIMO plano; pegar
  1 a 2 quadros antes.
- Arquivo sem tag e arquivo marcado bt709 decodificam diferente (um parece mais quente): extrair os dois com
  `scale=…:in_color_matrix=bt709:in_range=tv,format=rgb24`.
- Curva de "neblina" com ponto preto puxado sobe saturação e calor: conferir croma, não só pretos.
- Folha de 5 quadros não pega fusão dentro do take: usar folha densa; na QA do filme inteiro, detecção de planos com
  limiar baixo (o padrão ignora cortes curtos de trailer).
- Escolher trecho dentro de um push-in: comparar a escala do enquadramento (ORB + transformação afim); o início do
  push-in é o mais aberto.
- O Whisper large-v3 inventa texto onde só há trilha ou pausa: conferir com o medium ou
  com o trecho isolado antes de acusar erro de fala; descartar palavra com probabilidade quase zero.
- PNG de 16 bits convertido com `convert('L')` CLIPA em 255 (letra engorda, traço fino some): dividir por 257.
- Afirmar "novo" ou "inventado" só depois de abrir o mesmo detalhe em zoom em todos os blocos.
- `python3 -c` multilinha pode travar a execução: escrever script e rodar com `timeout`.

## 4. Montagem, cor e som do filme

Montagem:
- Corte na batida: medir BPM e o ataque de cada tempo; planos com número par de batidas; o corte cai no quadro antes do
  ataque.
- Nunca o mesmo enquadramento em planos vizinhos; plano fechado sem nenhum elemento do lugar não passa ("que local é
  esse?").
- Só corte seco ou match cut; nada de fade, dissolve ou dupla exposição; fade final curto (0,4 s, não 0,9).
- Reenquadre 9:16 com pan em rampa suave (smootherstep, subpixel), nunca linear.
- Logo, título e assinatura só na pós, com o vetor oficial. Há cliente que aplica o próprio letreiro: aí o filme sai
  LIMPO e o plano final precisa da área do letreiro calma (sem rosto nem logo de produto). Logo rastreado na pós em
  objeto que se move escorrega e pixela: em produto, vem da geração; em fachada o rastreio foi aceito.
- MP4 para iPhone: fps constante, H.264 high, yuv420p, faststart. Master de 53 Mbps trava no player: entregar também
  `_web` (~11 Mbps, level 4.1). Fonte de 30 fps e câmera lenta interpolada podem prender quadro: conferir a cadência.
- ffmpeg pesado com teto de memória (`systemd-run --user --scope -p MemoryMax=24G -p MemorySwapMax=0 nice -n 10 ffmpeg …
  -threads 8`); nada de xfade sobre muitos trechos 4K (acumula na RAM e morre com código 137): renderizar partes e
  concatenar. Render pesado roda na máquina local pela skill `render-local` (no máximo 8 processos ao mesmo tempo).
- Recodificar só uma janela: os mesmos parâmetros (CRF 14, SAR 1:1) para o cabeçalho do H.264 sair idêntico e emendar
  por cópia.
- Envio de arquivo com teto de 50 MB (chat ou portal): um filme de 40 s 1920x836 cabe em x264 de 2 passadas a
  8.500 kb/s + AAC 192 kb/s (43 MB).

Cor:
- Gradação pesada na pós (LUT por plano, curva, mixer, vinheta, grão) estraga a cor do motor, esmaga pretos e escurece
  azuis: o take cru é a base. **Cada filme tem alvo de cor próprio**: usar o alvo de outro filme empurra a saturação
  (1,35x) e gera laranja saturado. Correção primária por plano continua liberada.

Som:
- **Spotting pela AÇÃO**, nunca pelo deslocamento do corte. Cada item do mix com o quadro da ação, o ataque dentro do
  arquivo e onde o som acaba; arquivos de vários golpes recortados (SFX " x2" inteiro toca o golpe fora do lugar).
  Contar quantos golpes um SFX tem antes de usar. Depois de QUALQUER mudança de montagem, refazer o spotting. Alvo:
  golpes entre 0 e +0,6 quadro da ação; master de filme de campanha (não rede social) em −15,9 LUFS, TP −1,5.
- Não deixar recuo fixo na trilha para voz que ainda não existe (−8 dB por 4 s soa como erro de mix); só o
  duck automático (6 dB sob a voz real). Pico de trilha: −10 dB no tempo forte e no acento com rampas de 50 a 60 ms.
- Transição "shine" da casa: 18 quadros, pico no corte, faixa dourada diagonal + bloom + rastro âmbar + lavagem com
  ombro (nunca branco), corte seco; som = whoosh + shimmer com passa-alta no mesmo quadro.
