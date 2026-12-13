# Regras: câmera, reenquadre e motion (R43 a R62)

Parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Receita e ficha do cliente
mandam quando dizem outra coisa; conflitos em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`.
Doutrina de motion detalhada em `.claude/skills/filme-de-lancamento/references/motion-e-promo.md`.

---

**R43. Troca de câmera é corte seco; o movimento vem depois.**
Sem flash P&B de 1 quadro, sem zoom ou punch de entrada, sem blur, sem wipe no corte (o cliente lê como drop de frame).
Dentro do plano, só deriva lenta (z 1,00 → 1,03 a 1,06, linear) e pan lateral Easy Ease de 1,0 a 1,2 s
(`cubic-bezier(0.72, 0, 0.28, 1)`, sem passar do ponto) com motion blur. A interpolação da câmera fica presa ao plano:
suavizar atravessando um corte faz a câmera pular e duplica a imagem.

**R44. Jump cut: mudar posição E escala, ou cobrir.**
Corte dentro do mesmo ângulo (close→close, aberto→aberto) muda o zoom em pelo menos 1,40x no padrão da agência; no edit
falando alterna 1,00/1,12 (podcast 16:9: 1,00/1,08). Só posição, ou 15% de zoom, ainda é jump cut. O que sobrar: punch-in
de 1,15 no quadro EXATO do corte, gráfico seguinte mais cedo para cobrir, ou troca de ângulo depois que a legenda termina.

**R45. Nunca cortar dentro de um movimento; punch só no corte.**
Perto da ida, a câmera sai logo depois do corte; perto da volta, pousa 1 quadro antes. Todo corte vizinho de um movimento
troca o enquadramento em pelo menos 12%. Nada de punch a menos de 0,8 s de um corte ("dois jump cuts"). Dois cortes secos
seguidos viram um movimento com ease 70/70. Câmera nunca segue o ponto da PRÓXIMA tomada.

**R46. Rosto sempre inteiro.**
A pessoa nunca sai do quadro nem tem a cabeça cortada, inclusive no punch-in; a câmera trava a cabeça com orelhas
(1,24x a largura do rosto + 14 px); nunca deslocar o rosto para abrir espaço para texto; janela ou círculo mostra o rosto
inteiro com folga.

**R47. Câmera viva, com intenção.**
Nada de plano parado sem motivo nem câmera andando sem motivo. Pans de verdade atravessando a tela a cada troca de bloco
(nada de pan tímido, de deriva "suave" sem vida nem de pan longo de 3 s); empurrão de +0,08 a +0,12 de zoom em ~0,7 s nas
frases fortes, em começo de frase. Nunca empurrão durante palavra atrás da cabeça, número digitado ou bloco preso ao mundo
(o zoom leva o texto para fora). Zoom em imagem de celular até ~1,30 (acima amolece).

**R48. Foco em quem fala.**
Um protagonista por plano aberto; nada de pan atravessando a sala nem plano de reação ou de quem não fala.
Personagem secundário não se estica. Casal: texto lateral só no lado livre. O rastreio (`alvos.json`) usa o índice do plano: refazer sempre que os cortes mudarem.

**R49. Planos que o cliente marca como ruins.**
Cutaway "para o nada", o mesmo clipe duas vezes seguidas, câmera tremida, close que não favorece a pessoa, objeto
distraindo no topo do quadro, dois vídeos mostrando o mesmo momento. Confira cada um antes de mandar.

**R50. Nada com cara de HTML (regra máxima).**
Fora cards e pílulas de borda fina, chips, botões e caixas de interface, box-shadow de CSS, vidro de backdrop-filter, fonte
de sistema ou de navegador, animação linear, fundo azul chapado o tempo todo, pessoa recortada o vídeo inteiro, texto que só
aparece, desliza e some, emoji, "Clique aqui" com seta, glow escuro atrás da letra. Teste: "se eu pausar, isto parece uma
página web?". No lugar: objetos físicos (papel com textura, vidro com espessura e bisel, cromo, 3D com sombra de contato),
luz, sombra, profundidade, motion blur real, câmera e pós de filme (DOF, bloom, grão).

**R51. Interface real, nunca recriada.**
Interface de produto se captura (Playwright) e se enquadra, ou entra dentro de um celular modelado ou de uma laje de vidro;
quando precisa animar, quebrar a captura em componentes (nunca print cru, nunca janela inteira de app). Do site do cliente
só fotos, logo, cores e fontes; os elementos se constroem do zero. Placeholders nunca com cliente real.

**R52. Fundo original; recorte só onde precisa.**
O A-roll fica intacto. Recorte da pessoa (SAM 2.1, prompt no 1º quadro, propagação só na janela) só em 1 a 3 momentos
curtos em que algo passa atrás da cabeça, com a borda do cabelo conferida em tamanho real; nunca o vídeo inteiro, nunca
matte RVM no vídeo todo. Cabelo difícil (cacheado) não se recorta: fundo expandido por IA + jogo de câmera. Nunca
desfocar nem escurecer a pessoa (salvo blur card do look Lee).

**R53. Vídeo real é o foco quando existe.**
Se a fala comenta vídeos reais (lançamento, produto, evento), priorizar os takes: mais takes, mais tela cheia, nenhum título
grande nem card sobre o vídeo; lettering curto nos momentos-chave na faixa de cima (y 330 a 600), logo oficial em lockup,
legenda legível. "Toda palavra vira motion" fica para quando não há imagem real.

**R54. Motion blur real, nunca atravessando corte.**
Todo movimento com motion blur de subquadros reais (1 subquadro a cada ~2,5 px de deslocamento, obturador 180°; 10
subquadros e obturador 0,65 nas janelas rápidas; 3 subquadros mostram cópias). O motion blur desliga a menos de 0,75 quadro
da emenda. No motion, motion blur de CAMADA desligado (gera quadro duplicado no corte): conferir cada corte quadro a
quadro.

**R55. Animação de letra premium em números.**
Entrada: sobe 60 px (40 px em linha de bloco), sem escala, em 7 quadros a 30 fps pela curva
`[0, .11, .54, .81, .92, .97, .99, 1]`; blur desenhado `18 px · (1 − p)^1,3`; opacidade 0,55 → 1 nos 4 primeiros quadros;
sem overshoot nem quique. Linha pequena: no lugar, desfoque 14 → 0 em 4 quadros. Saída: 3 quadros, blur 0 → 12 px,
opacidade a 0, sem movimento. Número digitado: um caractere a cada 100 ms, nascendo com 25% do tamanho.

**R56. Curvas e costuras.**
Nunca easing linear; nada de `bounce.out` nem `elastic.out` (`back.out` 1,4 a 1,7 pode); entrada única até ~800 ms e
saída ~75% da entrada; nada de balanço ocioso (flutuar, respirar, pulsar brilho); efeito com causa (nada de brilhinho
mágico). Costura de cena pela lei do vetor: a saída de A decide a entrada de B (mesmo eixo, direção e velocidade, corte no
meio do movimento); só 2 a 3 tipos de transição por filme, repetidos; transição de continuidade (whip, zoom-through, corte
seco), nunca crossfade nem "piscar".

**R57. Imagem parada nunca congelada seca.**
Pausa ou imagem parada: rack focus de 0 a 16 px de desfoque em 0,55 s + push lento de 5%. Fim que segura imagem: o ÚLTIMO
quadro, nunca um anterior (a cabeça "volta"). Plano gerado ou plano final com gente quase imóvel lê como defeito.

**R58. 3D perto da pessoa.**
Objeto 3D perto do rosto vai ATRÁS da cabeça (máscara) ou acima do cabelo com folga de pelo menos 30 px (nada de "coroa");
só o carimbo vai por cima, fora do rosto. 3D nunca atravessa corte; limpar a pasta do 3D a cada render (PNG velho de render
mais longo aparece depois do corte). Glow e halo nunca atrás da cabeça (marcam o contorno do recorte).

**R59. Telas cheias variam e nunca imitam marca real.**
Tela de papel, mesa vista de cima, polaroid, post-it, mapa, odômetro: variar cenário, props e tipo entre vídeos e por
assunto; motion literal e criativo ("o chão abriu" é chão de papel rasgando). Documento gerado com marca genérica e números
fictícios (valor sensível desfocado), nunca imitando banco, app ou jornal real. Entram e saem em corte seco; 1 a 3 por
minuto (até 4 num Reels de 40 s).

**R60. Variar dentro do lote e entre vídeos.**
Não usar sempre o mesmo fundo (alternar claro, preto e navy dentro da paleta), nem o mesmo registro de cena em cenas
vizinhas, nem a mesma direção de motion no mesmo cliente. Perfil que posta todo dia: estilo sem repetir os 3 últimos, fio e
transição diferentes do anterior.

**R61. Câmera 3D no look de motion.**
O vídeo muda de ângulo (órbita, palco com perspectiva) só nas cenas com desfoque (blur cards), com o texto como âncora (o
texto fica, o fundo gira) e o desfoque entrando junto com o texto; cena nítida é só position, sem giro. Letreiro nunca
desfocado. Rosto desfocado por muito tempo é lido pelo cliente como "câmera de baixa qualidade": o rosto tem de ler no
quadro mais desfocado do card. Medir a referência e copiar os números.

**R62. Estudar a referência antes de criar look novo.**
Transformar a referência em folhas e tiras com timecode e medir em quadros, pixels, hex e curvas (cortes por minuto, entrada
de texto em quadros, cores); nunca descrever o que não viu numa imagem lida; fechar com uma receita para replicar. Guardar a
régua visual do aprovado (folha de contato) e comparar contra ela.
