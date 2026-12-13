# Motion e promo: a régua e a doutrina

Tudo que a casa sabe de motion design: o que é premium, as leis de movimento e de costura, a letra animada em números e
como ler crítica vaga. Arquivos irmãos:
- `.claude/skills/filme-de-lancamento/references/motion-e-promo-receitas.md`: cada receita de motion e de promo (quando
  usar, look, números), vídeo de produto com app real, kit-reel do time de Vídeo e o método de motion da agência.
- `.claude/skills/filme-de-lancamento/references/motion-e-promo-render.md`: HyperFrames, Chromium, ffmpeg, motion,
  Blender e render local (pegadinhas medidas) e o som do motion.

## 1. A régua: nada com cara de HTML

Regra máxima: nada com cara de elemento HTML. Teste: **se eu pausar em qualquer quadro, isto parece uma página web?** Se
sim, não sai.

Veto do time de Vídeo (o vídeo não sai): cartão branco com sombra de site; emoji; fonte do sistema; botão em degradê pulsando,
"Clique aqui" com seta; texto que só aparece, desliza e some; pílula com brilho, selo "Novo" com ícone de brilho;
etiqueta mono em caixa alta dentro de caixinha escura; texto chapado sobre fundo liso; glow escuro ou penumbra atrás da
letra; borda de 1 px, box-shadow de CSS, border-radius chapado, vidro de backdrop-filter; fundo de cor chapada o tempo
todo; pessoa recortada o vídeo inteiro; caixa de interface.

No lugar: palavra gigante atrás da cabeça com entrada em blur; serifa itálica com grotesca forte; objeto 3D de verdade
(vidro com espessura e bisel, esmalte, cromo com luz de estúdio, sombra de contato); interface REAL capturada e posta
dentro de um celular modelado ou de uma laje de vidro grossa (nunca UI refeita em HTML/CSS que pareça div); palavra
extrudada letra a letra; palavra em perspectiva com motion blur; pós de filme (profundidade de campo com bokeh, motion
blur, bloom, grão, gradação); fundo natural ou com textura real (pedra, papel, luz), objeto pousado com sombra.

Mais regras da régua:
- **Contenção premium**: uma família de cor sobre neutros; nada cortado na borda; profundidade de campo rasa com câmera
  baixa e foco puxado; letras 3D saindo do plano. Densidade de movimento das referências aprovadas: diferença média ~6,7
  entre quadros e 0 a 3% de quadros parados (3,2 e 19% reprova); uma ideia visual nova a cada ~1,5 s.
- **Efeito com causa**: nada de brilhinho, varinha ou partícula mágica; nenhuma onda decorativa nem HUD competindo com o
  centro; sem números de crédito, preço ou contador "01 / 04" na tela; não repetir cena; final nunca 2D seco (logo com
  espessura, vidro fosco, profundidade, ruído sutil); logo nunca em caixa, selo ou cartão.
- **Motion de marca de cliente**: do site do cliente só entram fotos, logo, cores e fontes; nada da interface do site,
  nenhum print de seção. Elementos construídos do zero (vidro, bento, odômetro, botão 3D, raios de luz). Placeholder
  nunca com cliente real.
- **Cor**: nunca colorir letra a letra; degradê só o da marca, na frase inteira e entre cores vizinhas (nunca azul para
  laranja, nunca azul para rosa); paleta = neutro + 1 acento. Tipografia: sans light com acento em serifa itálica na
  mesma linha de base, nunca só serifa; números na sans.
- **Interface só quando é o assunto**: no máximo 2 momentos de UI por vídeo, sempre com profundidade; interface
  explicativa = gravação real automatizada, cartão pequeno com o botão como protagonista, zoom enquadrando o elemento
  inteiro com respiro, nunca janela inteira de app nem interface cortada.
- **Todo motion iguala ou supera a referência da casa** (demo-motion v6 preto e dourado) em textura, entrada palavra por
  palavra, câmera, profundidade, motion blur e mix; muda só paleta e conteúdo.
- **Nunca palavra solta** (regra universal): nenhuma palavra de até 4 letras sozinha numa linha nem texto inteiro de
  uma palavra curta; checagem automática antes do render. Sem travessão no texto da tela.
- **Copy aprovada por escrito antes de qualquer render**; seguir as referências da agência, não a paleta de marca de
  terceiro que aparece no filme.

## 2. Doutrina de motion (leis de movimento)

Método da skill de terceiro `motion-doctrine` (porta de entrada do HyperFrames), se estiver instalada, somado à gramática
da agência; as leis abaixo bastam para trabalhar sem ela:
- **Lei do vetor**: como a cena A sai decide como a B entra: mesmo eixo, mesma direção, mesma velocidade, corte no meio
  do movimento dos dois lados. No eixo Z a direção é o SINAL da mudança de escala (crescendo = empurrar, encolhendo =
  puxar); saída recuando respondida por entrada crescendo do pequeno é vetor espelhado (o erro mais comum).
- **Corrente do filme**: uma direção dominante (padrão da casa: esquerda). Vetores reservados: para cima = conclusão ou
  revelação; Z para frente = mais fundo na mesma ideia; Z para trás = chegada de algo maior; explosão de escala = sair de
  um mundo. Nunca costuras seguidas em direções opostas; mudança de direção precisa de causa visível.
- **Lei da continuidade**: o olho segue objetos (cursor no meio do caminho, contêiner que encolhe e encaixa, marca que voa para o
  lugar). Nunca crossfade.
- **Movimento causal**: clique, amassa, solta, voa, impacto, recuo, revelação; o efeito começa NO quadro da causa;
  reação proporcional à massa. Clique afunda ~6% e volta.
- **Sem balanço ocioso** (respirar, flutuar, pulsar brilho). Entre a entrada e a saída cada fase tem rota: revelações
  escalonadas, câmera com intenção, interface que vive, cursor que conduz. Teste: pausou em qualquer segundo, algo com
  sentido está em voo.
- **Pausa antes do clímax**: 0,3 a 0,75 s entre a ação e o resultado.
- **Tempos**: entrada única até ~800 ms; saída ≈ 75% da entrada; escalonamento total até 500 ms (itens em cascata a
  ~0,075 s); proibidos `bounce.out` e `elastic.out`; `back.out(1.4 a 1.7)` liberado; mola com ~12% de overshoot que
  assenta em ~0,6 s; elementos parecidos dividem a mesma curva e duração. Só 2 a 3 tipos de transição por filme,
  repetidos. Curva "SaaS" `(.86,0,.07,1)`.
- **Câmera que ataca e assenta** ("mesa de provas", referência elogiada e medida): a câmera ataca e congela (35% do
  tempo com 0 px de deriva), movimento que decai por `v(t) = v0·e^(−3,73t)`, chicote de 27% da altura num quadro para
  trocar de assunto, deslize de 5% sob a frase, corte com puxada de foco (~0,4 s: 2 quadros desfocando com aberração
  cromática de 0,4% da altura, o corte, 3 a 4 quadros focando), texto 2 a 5 quadros antes da palavra, 9,3 cortes por
  minuto, buraco de ~15 dB no som meio segundo antes de cada corte grande.
- **Câmera sempre viva** no motion de camadas (deriva constante e wiggle lento num null pai); UI real refeita em camadas,
  nunca print colado; um "elemento vivo" costura a peça. Pergunta-teste: "humano ou robótico?".
- **Nunca desacelerar um clipe** para ele durar mais (24 fps a 0,3x repete cada quadro 4 vezes e "o frame rate fica
  travado"): precisa durar, corte para outro plano; conferir com `mpdecimate`. Clipe sempre a 1,0x.

## 3. Catálogo de costuras

Método da skill de terceiro `cut-the-curve`, se estiver instalada; a tabela traz os parâmetros para aplicar sem ela.

| Técnica | Uso | Parâmetros |
|---|---|---|
| Zoom-through (para frente) | troca de texto na mesma ideia | saída 1→1,2, blur 0→10 px, opacidade 1→0,15 em 0,2 s `power3.in` (opacidade em tween linear separado); corte com entrada em 0,75; entrada 0,75→1, blur 10→0, 0,5 s `expo.out`; total ~0,4 s; nunca dois textos visíveis |
| Zoom-through inverso | chegada, arremate | saída 1→0,8; entrada 1,25→1; ~0,7 s (30% saída, 70% entrada); entrada chega composta |
| Cut the curve (padrão entre cenas) | toda fronteira, na corrente | viagem parcial de ~12% do quadro (≈230 px em 1920); saída `power4.in` + entrada `power4.out`, mesma distância e duração; opacidade de saída termina a 25 a 30% do trajeto, entrada acende a ~0,35 no meio do caminho; saída 0,2 a 0,4 s, entrada ≥ saída; blur opcional 8 a 10 px; fundo opaco (senão pisca branco) |
| Waterfall cut | costura texto a texto | ±230 px; saída 0,34 s `power4.in`, fade 0,18 s, escalonamento +0,022 s; entrada 0,3 s `power4.out`, opacidade inicial 0,35, intervalos 0,05 s × 0,84 de decaimento |
| Rack-focus blur-cut | o corte que se VÊ | saída opaca até o corte; corte no pico de blur (≥ 6 px; pico 8 a 12, máx. 16 a 18); `power2.in/out`; respiro de lente ~1,06; no máximo 1 a cada ~8 s |
| Waterfall entry | cartela, abertura de bloco | opacidade binária 0→1; de baixo; âncora 60 a 80 px em 0,16 a 0,20 s, palavra 40 a 50 px em 0,13 a 0,16 s, pontuação 30 a 48 px em 0,10 a 0,13 s; sobrepor ±1 a 2 quadros, intervalos encolhendo; `power4.out` |
| Nudge curve | reposicionar grupo sem corte | 3 tweens: `power3.in` ~10% da distância em ~20% do tempo; linear ~65% em ~18%; `power4.out` ~25% em ~62%; cauda ≥ 3× a rampa |

Blur: 10 px em texto; 18 a 20 px só em superfície de tela cheia; mesmo blur dos dois lados no quadro da troca; borrar o
contêiner, nunca os filhos; nunca blur e opacidade no mesmo tween; nunca borrar `<video>` direto.

Transições que funcionam na casa: whip com motion blur (o corte seco no pico do whip some no blur), dolly através do
foco, troca de luz, lens flare (preferido ao swipe lateral), zoom atravessando, subida. Nada de "piscar"; flash no
máximo 0,16 de opacidade em screen (0,5 lava meio quadro). Swipe lento: 1,4 s ou mais (o de 0,4 s quase não se vê).

## 4. Letra animada em números

Padrão da agência para letreiro premium (o mesmo da `edit-falando`):
- Entrada sobe 60 px (40 px em linha de bloco), sem escala, em 7 quadros a 30 fps pela curva
  `[0, 0.11, 0.54, 0.81, 0.92, 0.97, 0.99, 1.0]`; blur desenhado `18 px × (1 − p)^1,3`; opacidade 0,55 → 1 nos 4
  primeiros quadros; sem overshoot (5 a 8 px por 2 quadros só em tom comercial pedido).
- Stagger por palavra, no início da palavra falada; por letra só no número digitado (um caractere a cada 100 ms, com
  tecla real por caractere). Palavra forte começa 1 a 5 quadros antes da sílaba; nada aparece antes de ser dito.
- Saída em 3 quadros: blur 0 → 12 px, opacidade a 0, sem movimento.
- Legibilidade sem penumbra escura: halo na cor da própria letra em 2 camadas (interna sigma max(2 px, 3% do corpo) a
  65%, externa max(18 px, 32% do corpo) a 26%). Exceção: lettering prata sobre céu claro (estilo Ronny1) pede sombra e
  halo escuro largo para ler.
- Tracking negativo: bold −0,040 em, medium −0,028 em, light itálico −0,018 em, serifa itálica −0,012 em; entrelinha
  óptica medida pelo desenho das letras; blocos empilhados começam e terminam no mesmo ponto (encaixe).
- Texto atrás da pessoa: serifa itálica na cor de destaque; plano fechado na altura da testa, num canto, nunca cruzando
  os olhos, nunca centralizado na cabeça; por cima da pessoa só um contorno de ~1 px na saída 1080x1920 (desenhado em 3x
  e reduzido), 85%, sem glow (contorno de 4 px com brilho fica grosso demais).
- Régua de leitura: ~2 palavras por segundo (teto 20 caracteres/s), última frase com 2 s ou mais, nada piscando mais de
  3 vezes por segundo; letreiro com pelo menos ~0,5 s + 0,3 s por palavra.
- Tipo texturizado do demo v6 (a referência da casa): degradê prata com bisel, sombra suave, glow, vinheta e grão sobre
  tudo; tamanhos modestos (kicker 64 a 92 px, títulos 128 a 196, palavra-herói até 200). Detalhes em
  `.claude/skills/filme-de-lancamento/references/motion-e-promo-receitas.md`.
- Fontes com "cara de IA" na tela dividida do perfil: Sora, Manrope, Instrument Serif e degradê com brilho. Isso vale
  para aquele formato: Sora e Manrope são fontes da marca da agência, e Inter Tight com Instrument Serif é o par aprovado do
  edit falando (C11 em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`).

## 5. Como ler crítica vaga

| A pessoa diz | Quase sempre é | Faça |
|---|---|---|
| "Parece apresentação / slide" | câmera parada, cenas trocando no lugar | mundo contínuo, viagens, closes, morph |
| "Está duro / falta fluidez" | curvas e durações diferentes entre morph, câmera e layout | uma curva ease-in-out e a mesma duração para tudo, disparadas no mesmo quadro |
| "Rápido demais" | entradas curtas, animação sai antes de ser vista | entradas de ~30 quadros e pelo menos 1 s parado |
| "Monótono" | texto sempre no mesmo lugar, mesma transição | variar layout e tipo de passagem |
| "Júnior / sem conceito" | efeito pelo efeito | conceito, protagonista e hierarquia antes de animar |
| "Engasgou / tranco" | estado vazando entre cenas | conferir quadro a quadro a troca |

Reprova sempre: pixel-wipe em tudo ("motion de júnior"); entradas de 12 a 18 quadros; swipe de 0,4 s; texto na tela
diferente do que é dito; ícone ou logo redesenhado "parecido" com o oficial; tagline embaixo da logo no fim; inclinação
3D forte; tom de trailer épico num anúncio que pedia comercial divertido (o tom segue o objetivo da peça).

Pedido vago de mais "premium": premium é ritmo, tipografia certa, motion com peso, câmera viva e som no lugar. Antes de
mandar, pergunte "isto parece feito por uma produtora para este cliente, ou parece um template?" e refaça o feio; depois
de 3 voltas sem chegar lá, mande a melhor dizendo o que falta.
