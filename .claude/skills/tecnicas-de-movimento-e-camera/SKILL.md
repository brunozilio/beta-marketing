---
name: tecnicas-de-movimento-e-camera
description: Regras de movimento, câmera virtual e lettering de produtora humana para vídeo editado (speed ramp com curvas suaves, Easy Ease, jump cut com delta de escala de 1,40x, rosto sempre inteiro, motion blur a 180° que nunca atravessa corte, letreiro por alinhamento forçado fora da boca e na zona segura). Use em todo reenquadre, punch-in, transição, rampa de velocidade, letreiro, legenda ou movimento de câmera, e quando pedirem "revisa o motion", "o texto tá na boca", "o corte pulou", "deixa a câmera viva".
---

# Técnicas de movimento e câmera

Movimento e câmera de produtora humana em todo vídeo editado. Speed ramp por remapeamento de tempo com curvas suaves e rampas em chicote (whip), Smooth e Easy Ease em toda animação (nunca linear), câmera virtual com intenção (corte seco na troca, jump cut com delta de escala de pelo menos 1,40x ou coberto, rosto sempre inteiro, drift sutil), kinetic lettering sincronizado por alinhamento forçado na voz final, fora da boca e do rosto e dentro da safe zone, sem palavra curta sozinha e com a última palavra parada pelo menos 0,45 s, e motion blur por ângulo de obturador (180°) que nunca atravessa um corte.

## Regras máximas (acima de qualquer receita, pedido ou atalho)

1. **REGRA MÁXIMA #1: ZERO ESTÉTICA HTML.** Jamais crie vídeo com cara de HTML, página web, card genérico, pílula, fonte de sistema, animação linear ou template pronto. O visual é de produtora humana real: cinematografia, tipografia editorial, textura e 3D, câmera orgânica, motion blur e curvas Smooth ou Easy Ease. Qualquer quadro com cara de HTML reprova sozinho no QA, antes de ir para a revisão.
2. **REGRA MÁXIMA #2: ZERO SFX PADRÃO DO CLAUDE OU SINTETIZADO EM CÓDIGO.** Jamais sintetize efeito sonoro ou trilha em código (numpy, scipy, sox, ffmpeg, bipes, whooshes de ruído, senoides) nem use som genérico improvisado. Todo SFX e toda trilha são áudio real gravado em estúdio, nesta cascata: (1) um serviço de som conectado, Epidemic Sound MCP ou ElevenLabs MCP, oferecendo conectar os dois quando faltarem; (2) o banco de áudio da casa, pela ferramenta `search_audio_bank` do MCP do banco quando estiver conectado (ou o pacote local do banco); (3) busca própria de gravações reais CC0 ou royalty-free, guardando a fonte e a licença de cada arquivo.

## Regras: câmera, reenquadre e motion (R43 a R62)

Fazem parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Receita e ficha do cliente mandam quando dizem outra coisa; conflitos em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`. Doutrina de motion detalhada em `.claude/skills/animacao-explicativa/references/motion-e-promo.md`.

---

**R43. Troca de câmera é corte seco; o movimento vem depois.** Sem flash P&B de 1 quadro, sem zoom ou punch de entrada, sem blur, sem wipe no corte (o cliente lê como drop de frame). Dentro do plano, só deriva lenta (z 1,00 → 1,03 a 1,06, linear) e pan lateral Easy Ease de 1,0 a 1,2 s (`cubic-bezier(0.72, 0, 0.28, 1)`, sem passar do ponto) com motion blur. A interpolação da câmera fica presa ao plano: suavizar atravessando um corte faz a câmera pular e duplica a imagem.

**R44. Jump cut: mudar posição E escala, ou cobrir.** Corte dentro do mesmo ângulo (close→close, aberto→aberto) muda o zoom em pelo menos 1,40x; no edit falando alterna 1,00/1,12 (podcast 16:9: 1,00/1,08). Só posição, ou 15% de zoom, ainda é jump cut. O que sobrar: punch-in de 1,15 no quadro EXATO do corte, gráfico seguinte mais cedo para cobrir, ou troca de ângulo depois que a legenda termina.

**R45. Nunca cortar dentro de um movimento; punch só no corte.** Perto da ida, a câmera sai logo depois do corte; perto da volta, pousa 1 quadro antes. Todo corte vizinho de um movimento troca o enquadramento em pelo menos 12%. Nada de punch a menos de 0,8 s de um corte ("dois jump cuts"). Dois cortes secos seguidos viram um movimento com ease 70/70. Câmera nunca segue o ponto da PRÓXIMA tomada.

**R46. Rosto sempre inteiro.** A pessoa nunca sai do quadro nem tem a cabeça cortada, inclusive no punch-in; a câmera trava a cabeça com orelhas (1,24x a largura do rosto + 14 px); nunca deslocar o rosto para abrir espaço para texto; janela ou círculo mostra o rosto inteiro com folga.

**R47. Câmera viva, com intenção.** Nada de plano parado sem motivo nem câmera andando sem motivo. Pans de verdade atravessando a tela a cada troca de bloco (nada de pan tímido, de deriva "suave" sem vida nem de pan longo de 3 s); empurrão de +0,08 a +0,12 de zoom em ~0,7 s nas frases fortes, em começo de frase. Nunca empurrão durante palavra atrás da cabeça, número digitado ou bloco preso ao mundo (o zoom leva o texto para fora). Zoom em imagem de celular até ~1,30 (acima amolece).

**R48. Foco em quem fala.** Um protagonista por plano aberto; nada de pan atravessando a sala nem plano de reação ou de quem não fala ("so awkward, please don't focus on her right here"). Personagem secundário não se estica. Casal: texto lateral só no lado livre. O rastreio (`alvos.json`) usa o índice do plano: refazer sempre que os cortes mudarem.

**R49. Planos que o cliente marca como ruins.** Cutaway "para o nada", o mesmo clipe duas vezes seguidas, câmera tremida, close que não favorece a pessoa, objeto distraindo no topo do quadro, dois vídeos mostrando o mesmo momento.

**R50. Nada com cara de HTML (regra máxima).** Fora cards e pílulas de borda fina, chips, botões e caixas de interface, box-shadow de CSS, vidro de backdrop-filter, fonte de sistema ou de navegador, animação linear, fundo azul chapado o tempo todo, pessoa recortada o vídeo inteiro, texto que só aparece, desliza e some, emoji, "Clique aqui" com seta, glow escuro atrás da letra. Teste: "se eu pausar, isto parece uma página web?". No lugar: objetos físicos (papel com textura, vidro com espessura e bisel, cromo, 3D com sombra de contato), luz, sombra, profundidade, motion blur real, câmera e pós de filme (DOF, bloom, grão).

**R51. Interface real, nunca recriada.** Interface de produto se captura (Playwright) e se enquadra, ou entra dentro de um celular modelado ou de uma laje de vidro; quando precisa animar, quebrar a captura em componentes (nunca print cru, nunca janela inteira de app). Do site do cliente só fotos, logo, cores e fontes; os elementos se constroem do zero. Placeholders nunca com cliente real.

**R52. Fundo original; recorte só onde precisa.** O A-roll fica intacto. Recorte da pessoa (SAM 2.1, prompt no 1º quadro, propagação só na janela) só em 1 a 3 momentos curtos em que algo passa atrás da cabeça, com a borda do cabelo conferida em tamanho real; nunca o vídeo inteiro, nunca matte RVM no vídeo todo. Cabelo difícil (cacheado) não se recorta: fundo expandido por IA + jogo de câmera. Nunca desfocar nem escurecer a pessoa (salvo blur card do look Lee).

**R53. Vídeo real é o foco quando existe.** Se a fala comenta vídeos reais (lançamento, produto, evento), priorizar os takes: mais takes, mais tela cheia, nenhum título grande nem card sobre o vídeo; lettering curto nos momentos-chave na faixa de cima (y 330 a 600), logo oficial em lockup, legenda legível. "Toda palavra vira motion" fica para quando não há imagem real.

**R54. Motion blur real, nunca atravessando corte.** Todo movimento com motion blur de subquadros reais (1 subquadro a cada ~2,5 px de deslocamento, obturador 180°; 10 subquadros e obturador 0,65 nas janelas rápidas; 3 subquadros mostram cópias). O motion blur desliga a menos de 0,75 quadro da emenda. No motion, motion blur de CAMADA desligado (gera quadro duplicado no corte): conferir cada corte quadro a quadro.

**R55. Animação de letra premium em números.** Entrada: sobe 60 px (40 px em linha de bloco), sem escala, em 7 quadros a 30 fps pela curva `[0, .11, .54, .81, .92, .97, .99, 1]`; blur desenhado `18 px · (1 − p)^1,3`; opacidade 0,55 → 1 nos 4 primeiros quadros; sem overshoot nem quique. Linha pequena: no lugar, desfoque 14 → 0 em 4 quadros. Saída: 3 quadros, blur 0 → 12 px, opacidade a 0, sem movimento. Número digitado: um caractere a cada 100 ms, nascendo com 25% do tamanho.

**R56. Curvas e costuras.** Nunca easing linear; nada de `bounce.out` nem `elastic.out` (`back.out` 1,4 a 1,7 pode); entrada única até ~800 ms e saída ~75% da entrada; nada de balanço ocioso (flutuar, respirar, pulsar brilho); efeito com causa (nada de brilhinho mágico). Costura de cena pela lei do vetor: a saída de A decide a entrada de B (mesmo eixo, direção e velocidade, corte no meio do movimento); só 2 a 3 tipos de transição por filme, repetidos; transição de continuidade (whip, zoom-through, corte seco), nunca crossfade nem "piscar".

**R57. Imagem parada nunca congelada seca.** Pausa ou imagem parada: rack focus de 0 a 16 px de desfoque em 0,55 s + push lento de 5%. Fim que segura imagem: o ÚLTIMO quadro, nunca um anterior (a cabeça "volta"). Plano gerado ou plano final com gente quase imóvel lê como defeito.

**R58. 3D perto da pessoa.** Objeto 3D perto do rosto vai ATRÁS da cabeça (máscara) ou acima do cabelo com folga de pelo menos 30 px (nada de "coroa"); só o carimbo vai por cima, fora do rosto. 3D nunca atravessa corte; limpar a pasta do 3D a cada render (PNG velho de render mais longo aparece depois do corte). Glow e halo nunca atrás da cabeça (marcam o contorno do recorte).

**R59. Telas cheias variam e nunca imitam marca real.** Tela de papel, mesa vista de cima, polaroid, post-it, mapa, odômetro: variar cenário, props e tipo entre vídeos e por assunto; motion literal e criativo ("o chão abriu" é chão de papel rasgando). Documento gerado com marca genérica e números fictícios (valor sensível desfocado), nunca imitando banco, app ou jornal real. Entram e saem em corte seco; 1 a 3 por minuto (até 4 num Reels de 40 s).

**R60. Variar dentro do lote e entre vídeos.** Não usar sempre o mesmo fundo (alternar claro, preto e navy dentro da paleta), nem o mesmo registro de cena em cenas vizinhas, nem a mesma direção de motion no mesmo cliente. Perfil que posta todo dia: estilo sem repetir os 3 últimos, fio e transição diferentes do anterior.

**R61. Câmera 3D (motion).** O vídeo muda de ângulo (órbita, palco com perspectiva) só nas cenas com desfoque (blur cards), com o texto como âncora (o texto fica, o fundo gira) e o desfoque entrando junto com o texto; cena nítida é só position, sem giro. Letreiro nunca desfocado. Rosto desfocado por muito tempo é lido pelo cliente como "câmera de baixa qualidade": o rosto tem de ler no quadro mais desfocado do card. Medir a referência e copiar os números.

**R62. Estudar a referência antes de criar look novo.** Transformar a referência em folhas e tiras com timecode e medir em quadros, pixels, hex e curvas (cortes por minuto, entrada de texto em quadros, cores); nunca descrever o que não viu numa imagem lida; fechar com uma receita para replicar. Guardar a régua visual do aprovado (folha de contato) e comparar contra ela.

## Regras: texto, lettering e legenda (R20 a R42)

Fazem parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Receita e ficha do cliente mandam quando dizem outra coisa; conflitos em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`.

---

**R20. Nenhum texto ou ícone na frente da boca, nenhum.** Proteger o rosto inteiro (testa até abaixo do queixo, mais margem) durante todo o tempo do elemento, já com a câmera virtual (zoom, punch). Se encosta, empurrar para baixo do queixo; se não cabe até a zona segura, reduzir o corpo ou ir para o lado. Nada cruza os olhos. Nome e cargo (lower third) são a única coisa abaixo da boca, e nunca cobrem a boca.

**R21. Zona segura do vertical 1080×1920.** Padrão da casa: texto principal entre y 240 e 1340 (preferir do centro para cima), legenda até y 1480, nada acima de 240 nem abaixo de 1480, exceto nome e cargo (faixa 1370 a 1565). Texto centralizado abaixo de y 1110 fica com o centro em x 478. No motion: nada nos 25% de baixo, 110 px das laterais, blocos até 55% da largura. A ficha do cliente manda quando fixa outra altura (legenda no peito em y 1640). Imagem e recorte podem passar da zona; texto não.

**R22. Nunca palavra solta.** Nenhuma linha com uma única palavra de até 4 letras (I, a, the, to, or, and, my, that, so, e, de, com…) e nenhum letreiro inteiro de uma palavra curta ("are", "So.", "."). Ela junta com a linha vizinha, vira prefixo da palavra-chave na mesma linha ("to circumvent") ou sai do letreiro se for só conector. Quebra automática nunca isola palavra curta; chave de duas palavras com uma curta não quebra. Exceção: termo-chave grande e colorido sozinho de propósito. Checagem automática ANTES do render; só renderiza com zero.

**R23. Letreiro é exatamente o que a pessoa fala.** Sem pular nem trocar palavra, na ordem e no tempo da fala: cada cena traz TODAS as palavras faladas nela (só saem gaguejo e falso começo). Trecho duvidoso se confirma em 2 transcrições. Quando o falante erra a gramática, a legenda pode limpar.

**R24. Grafia conferida na fonte oficial.** Nome e cargo do site do cliente; marca como o cliente escreve ("Adaptiv", sem "e"); placa de nome como o cliente pede. Palavra errada na tela reprova.

**R25. Tempo do letreiro por alinhamento forçado.** Tempo de cada palavra pelo MMS_FA sobre o texto da transcrição, na voz final, nunca pelos tempos do Whisper ou do Scribe (adiantam até 0,7 s). Legenda e linha pequena entram no início exato da palavra; palavra forte e bloco, 1 a 5 quadros antes da sílaba; nada aparece antes de ser dito; stagger por palavra no tempo da fala, nunca em intervalo fixo. O MMS_FA também erra: as bordas de corte seguem a forma de onda e o letreiro se confere.

**R26. Letreiro não troca no lugar nem some logo depois da última palavra.** A última palavra fica pelo menos 0,45 a 0,5 s parada antes de a câmera ir; lower third pelo menos 3,6 s; régua de 2 palavras por segundo (até 20 caracteres por segundo) e última frase do vídeo com 2 s ou mais. Legenda e gráfico terminam quando a frase termina.

**R27. Texto só aparece depois que a câmera chega nele.** Nada de letreiro durante pan nem cortado na borda. Letreiro que atravessa um corte termina no corte ou fica preso à tela (não pula com a câmera); quando o lockup passa de um corte, a troca de lado vai para o corte e o lockup acaba ali.

**R28. Encaixe tipográfico.** Todo texto de 2 a 5 linhas é uma caixa: linhas da mesma largura, entrelinha óptica apertada, palavras conectadas como lockup de logotipo. As chaves de uma frase ganham o mesmo tamanho fechando a largura do bloco; tail curto (até 2 palavras) vai na mesma linha e baseline da chave, em serifa. Linhas curtas de 1 a 2 palavras. Nunca legenda solta com tamanhos aleatórios; nunca tudo do mesmo tamanho.

**R29. Termo-chave em bold ou serifa, e é a maior linha.** Seguro de vida, Benefício em Vida, policy, morte, câncer, dinheiro, família, nomes: bold ou serifa, nunca light; light só nas ligações; apoio até 0,80 a 0,85 da chave. O destaque vai na palavra de SENTIDO ("Most people", "they go to retire"), nunca em conector ("for", "and", "the").

**R30. Produto e termo do cliente inteiros, numa linha.** "Benefício em Vida" / "Living Benefit": singular, B e V (L e B) maiúsculos, grande, inteiro numa linha, nunca quebrado nem no bloco lateral. Termo-produto entra inteiro, no mesmo bloco e na mesma animação; procurar todas as ocorrências depois da transcrição.

**R31. Sem travessão nem meia-risca, sem emoji.** Em nada que vai para a tela, legenda, título, roteiro ou chat. Fala interrompida vira só a frase limpa. Use vírgula, dois-pontos, ponto ou parênteses.

**R32. Um tratamento por frase, variando ao longo do vídeo.** Ou letreiro destacado ou legenda, nunca destaque completado por legenda. Tratamento novo a cada 5 s no máximo; dois tratamentos nunca no mesmo lugar ao mesmo tempo. No edit falando, texto do começo ao fim (nenhum trecho de mais de 2,5 s sem texto fora das telas cheias).

**R33. Frase longa, lista e enumeração.** Frase longa vira 2 a 3 linhas equilibradas em corpo grande, nunca uma linha comprida e pequena nem de borda a borda (pilha até 760 px). Lista falada: um item por linha, bold, entrando um a um. Enumeração emocional: um lettering só que se monta palavra a palavra.

**R34. Cor do texto.** Nunca colorir letra a letra. Texto é cor sólida ou degradê contínuo na frase inteira; palavra de acento inteira na cor da marca pode. Degradê só entre cores vizinhas (matiz até 50°, ou neutro claro esquentando), nunca entre complementares (azul e laranja); degradê de marca só o da marca.

**R35. Tipografia.** Sans + acento em serifa itálica na mesma baseline, nunca só serifa; números na sans, na cor de acento. Tracking negativo nos pesos grandes: bold −0,040 em, medium −0,028, light itálico −0,018, serifa itálica −0,012. Fonte do sistema nunca; fonte da ficha do cliente ou do motor da receita (padrão do edit falando: Inter Tight + Instrument Serif itálica champanhe `#F2D6A0`).

**R36. A fonte não muda entre versões.** Ajuste nunca troca a fonte do texto principal. No motion, exportar `motion_FONT_DIRS` no build E no render e ler as linhas `FONT fallback`: o fallback para outra serifa é esperado; cair numa fonte sem serifa é erro.

**R37. Legibilidade sem penumbra escura.** Halo na cor da própria letra em 2 camadas (interna 3% do corpo a 65%, externa 32% a 26%), nunca sombra escura atrás. Texto atrás da pessoa: por cima dela só o contorno fino de ~1 px na saída 1080×1920, 85%, sem glow (contorno de 4 px com brilho fica grosso demais). Exceção: branco sobre céu claro (estilo CAU da skill `motion-premium-kinetic-type`) precisa de sombra e halo escuro largo para ler. Palavra azul do look Lee: sombra navy fraquíssima, nunca drop shadow exagerado.

**R38. Texto sobre B-roll e legenda sempre legíveis.** Nunca em cima de rosto do B-roll (usar a posição de cima). Branco sobre B-roll claro não lê: escolher plano escuro ou trocar o clipe. Legenda nunca mascarada atrás de microfone ou objeto ("half the words are covered up"); drop shadow quando a cor de destaque não lê; trocar o ângulo só depois que a legenda termina; lower third nunca aparecendo atrás do blur.

**R39. Com legenda embaixo, em cima é imagem.** A metade de cima mostra o assunto (gráfico, tela real, objeto, motion), nunca repete a frase da legenda; no máximo um rótulo de 1 a 2 palavras ou um número.

**R40. Legenda corrida.** Blocos de 1 a 3 palavras quebrando na pontuação; nunca termina em artigo, preposição ou número solto; nunca atravessa corte; segue o que a pessoa fala, não o roteiro; some quando entra letreiro grande; nunca texto em cima e embaixo ao mesmo tempo. Todo número falado vira algarismo digitado (100 ms por caractere, tecla real de teclado), com o símbolo colado ("100%", "R$50").

**R41. Referência "igual" se traça; nada de fonte parecida.** Quando o cliente manda imagem de lettering e pede igual, vetorizar e modelar a partir dela. Com referência de degradê, copiar só o degradê, nunca a fonte da imagem.

**R42. Nada inventado na tela.** Só o que a pessoa falou ou o cliente aprovou por escrito: nenhum dado, número, frase, nome ou promessa a mais. Número só real (de terceiro, com "Fonte:" na tela). Texto do cliente é literal: não reescrever nem corrigir sem ok. Copy aprovada não muda sem nova aprovação. Nunca pôr a ideia ou o nome do criador de referência na legenda ou na tela.

## Arquivos desta skill

- `references/regras/camera-reenquadre-motion.md`: cópia das regras R43 a R62 (câmera, reenquadre e motion).
- `references/regras/texto-lettering-legenda.md`: cópia das regras R20 a R42 (texto, lettering e legenda).
- `references/motion-e-promo-render.md`: pegadinhas medidas de cada motor de motion (HyperFrames, Remotion, Blender e outros) e o som do motion.
- `scripts/alinhar.py`: alinhamento forçado palavra a palavra (MMS_FA, torchaudio) do texto da transcrição Scribe contra a forma de onda; gera `palavras_fa.json` com início e fim de cada palavra (R25).
- `scripts/qa_boca.py`: QA "texto nunca na boca": mede a cada 2 quadros a caixa de cada letreiro contra a zona de boca e queixo, já com a câmera virtual (R20).
- `scripts/rastrear_multi.py`: rastreio com vários rostos no mesmo quadro (casal): `detectar` grava todas as detecções e `escolher` grava o rosto-alvo de cada plano, guiado por `alvos.json` (R48).
