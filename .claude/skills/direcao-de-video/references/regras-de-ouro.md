# Regras de ouro do editor de vídeo da agência

A lista das regras universais de edição. Este arquivo traz a ordem de prioridade, as 15 regras que mais derrubam vídeo, o
índice por tema e a lista curta. O detalhe de cada regra (o número que dá para conferir e o porquê) está no arquivo do tema,
indicado no índice. Os códigos R01 a R135 são citados por outras skills: não renumere.

## Ordem de prioridade
1. O que a pessoa responsável pediu por escrito neste pedido.
2. A ficha do cliente (skill de marca, memória do Claude Code ou `CLAUDE.md` do projeto): ela manda quando diz algo
   diferente.
3. A receita (a skill do pedido) e as `## Lições das revisões` dela.
4. Estas regras de ouro.

Quando duas regras ou receitas discordam, o que fazer está em
`.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md` (códigos C01 a C38). Os erros que não podem voltar,
com a checagem de QA de cada um, estão em `.claude/skills/direcao-de-video/references/erros-que-nao-voltam.md`.

## As 15 que mais derrubam vídeo
1. **Palavra comida no corte.** Cortar pela forma de onda (silêncio real ≥ 80 ms, ±1 s de olho), nunca pelo tempo do
   Whisper; fim do trecho depois do silêncio que segue a última palavra; retranscrever: palavra faltando é erro de corte.
   (R01, R03, R04, R08)
2. **Texto na frente da boca ou do rosto.** Nenhum, nunca, em nenhum quadro, já com a câmera virtual. (R20)
3. **Música alta e voz baixa.** A trilha se mede contra a voz e fica bem abaixo dela, com ducking estável; comece mais
   baixo. (R64)
4. **Jump cut.** Corte no mesmo ângulo muda posição e escala (≥ 1,40x) ou se cobre com punch de 1,15 no
   quadro exato. (R44)
5. **Cara de HTML.** Nada de card, pílula, chip, fonte de sistema, animação linear, fundo azul chapado o tempo todo ou
   pessoa recortada o vídeo inteiro. (R50)
6. **Palavra solta.** Nenhuma palavra de até 4 letras sozinha numa linha; checagem automática antes do render. (R22)
7. **Letreiro diferente da fala ou fora do tempo.** Toda palavra falada, na ordem, no tempo do alinhamento forçado. (R23, R25)
8. **Lettering rápido demais.** Última palavra parada pelo menos 0,45 s; nada troca no lugar. (R26)
9. **Ajuste que mexe no que não foi pedido.** Mudar só a nota; fonte, estrutura, ritmo e duração ficam. (R102, R36)
10. **Fim errado.** O short conclui o raciocínio e o reel acaba no vale antes da próxima frase. (R12, R13)
11. **Gancho sem música ou trilha que acaba antes.** Trilha presente do primeiro ao último quadro, sem pausa dramática
    antes do CTA. (R66)
12. **Recorte feio.** Fundo original; recorte só em 1 a 3 momentos, borda conferida; cabelo difícil não se recorta. (R52)
13. **Entregar sem QA completo ou sem aprovação.** QA de texto, quadros e áudio no arquivo final; nada sobe antes da
    aprovação de uma pessoa. (R87, R105)
14. **Cor mexida sem prints.** Prints A|B antes de render; "estourado" se corrige na luma e em ~1 stop. (R80, R83)
15. **Render que derruba a máquina.** Render roda na máquina local pela skill `render-local`, com no máximo 8 processos
    ao mesmo tempo e uma fila de render por vez. (R117)

## Índice por tema
| tema | regras | arquivo |
|---|---|---|
| Corte e ritmo | R01 a R19 | `.claude/skills/corte-pela-forma-de-onda/references/regras/corte-e-ritmo.md` |
| Texto, lettering e legenda | R20 a R42 | `.claude/skills/edit-falando/references/regras/texto-lettering-legenda.md` |
| Câmera, reenquadre e motion | R43 a R62 | `.claude/skills/tecnicas-de-movimento-e-camera/references/regras/camera-reenquadre-motion.md` |
| Áudio | R63 a R77 | `.claude/skills/som-do-video/references/regras/audio.md` |
| Cor | R78 a R86 | `.claude/skills/direcao-de-video/references/regras/cor.md` |
| QA e entrega | R87 a R100 | `.claude/skills/versoes-e-entrega/references/regras/qa-e-entrega.md` |
| Fluxo, aprovação e comunicação | R101 a R116 | `.claude/skills/versoes-e-entrega/references/regras/fluxo-aprovacao-comunicacao.md` |
| Infra e render | R117 a R124 | `.claude/skills/render-local/references/regras/infra-e-render.md` |
| Geração com IA | R125 a R135 | `.claude/skills/direcao-de-cena-ia/references/regras/geracao-com-ia.md` |

## Lista curta (uma linha por regra)

**Corte e ritmo**
- R01. Corte pela forma de onda (envelope 10 ms, ±1 s, silêncio ≥ 80 ms), nunca pelo tempo da transcrição.
- R02. Vale de oclusão (p, t, k, b) de 20 a 40 ms não é silêncio; medir o vale no áudio bruto.
- R03. Fim de trecho só após 250 ms de silêncio real depois da última palavra da frase; conferir 1 s adiante.
- R04. Nunca comer fim de palavra (s, z, f, ch, cauda de vogal): estender e deixar o fade de 10 ms.
- R05. Nada de sobra da frase anterior nos primeiros 0,5 s ("right?").
- R06. Tirar tropeço, recomeço e vício que atrapalha; fica a última tomada completa; "um" em português é artigo.
- R07. Bordão do falante sai inteiro.
- R08. Retranscrever cada trecho sem initial_prompt; palavra faltando é erro de corte; confirmar "reference-only" ouvindo.
- R09. Respiros por formato (reels: pausa > 0,45 s vira 0,15 s; podcast: > 1,0 s vira 0,45 s; SEP até 0,8 s).
- R10. J-cut de 4 quadros em emendas alternadas, onde a imagem que se estende está em silêncio.
- R11. Ler o roteiro montado inteiro; frase corrigida pelo falante logo depois sai.
- R12. O short termina quando o raciocínio fecha; cortar no meio, nunca no fim.
- R13. Fim de reel no vale entre a última palavra e a próxima, afade ~50 ms, sem sílaba da frase seguinte.
- R14. Abrir na fala mais forte; gancho de 4 a 10 s começando na palavra de impacto.
- R15. "Encurta" é tirar tangente, não apertar respiro.
- R16. Corte e montagem no quadro exato (índice de quadro, amostra de áudio, sem -ss antes do -i).
- R17. Nunca desacelerar clipe; sempre 1,0x.
- R18. Render de outro editor só se corta em silêncio real, sem letreiro no ponto e com troca de câmera.
- R19. iPhone: compensar o atraso do áudio do .MOV, HDR para SDR, fps constante.

**Texto, lettering e legenda**
- R20. Nenhum texto ou ícone na frente da boca ou do rosto; nada cruza os olhos.
- R21. Zona segura: texto 240 a 1340, legenda até 1480; agência 250/70/1025-887/1500; ficha manda.
- R22. Nunca palavra solta (até 4 letras sozinha); checagem antes do render.
- R23. Letreiro é exatamente o que a pessoa fala, todas as palavras, na ordem.
- R24. Grafia conferida na fonte oficial do cliente; correção vira glossário.
- R25. Tempo do letreiro por alinhamento forçado na voz final; forte 1 a 5 quadros antes da sílaba.
- R26. Tempo de leitura: última palavra ≥ 0,45 s, lower third ≥ 3,6 s, 2 palavras por segundo.
- R27. Texto só depois que a câmera chega; letreiro termina no corte ou fica preso à tela.
- R28. Encaixe do lettering: linhas da mesma largura, entrelinha óptica, tail na baseline da chave.
- R29. Termo-chave em bold ou serifa e maior linha; destaque na palavra de sentido, nunca conector.
- R30. Produto e termo do cliente inteiros numa linha ("Benefício em Vida" no singular).
- R31. Sem travessão, meia-risca ou emoji em tela, legenda e chat.
- R32. Um tratamento por frase; troca a cada 5 s no máximo; texto do começo ao fim no edit falando.
- R33. Frase longa em 2 a 3 linhas equilibradas; lista um item por linha; enumeração montada palavra a palavra.
- R34. Nunca colorir letra a letra; degradê só entre cores vizinhas e na frase inteira.
- R35. Sans + serifa itálica de acento; tracking negativo nos pesos grandes; nunca fonte do sistema.
- R36. A fonte não muda entre versões (motion_FONT_DIRS no build e no render).
- R37. Halo na cor da letra, nunca penumbra escura; contorno de 1 px sobre a pessoa; exceção do céu claro.
- R38. Texto sobre B-roll fora de rosto e legível; legenda nunca atrás de microfone.
- R39. Com legenda embaixo, em cima é imagem, nunca a mesma frase.
- R40. Legenda de 1 a 3 palavras, nunca atravessa corte; número falado vira algarismo digitado.
- R41. Referência "igual" se traça; com referência de degradê, só o degradê.
- R42. Nada inventado na tela; texto do cliente literal; nunca o nome do criador de referência.

**Câmera, reenquadre e motion**
- R43. Troca de câmera é corte seco; depois só deriva lenta e pan Easy Ease com motion blur.
- R44. Jump cut: mudar posição e escala (≥ 1,40x; 1,00/1,12 edit falando) ou cobrir.
- R45. Nunca cortar dentro de movimento; punch só no corte; dois cortes secos viram um movimento 70/70.
- R46. Rosto sempre inteiro; trava da cabeça 1,24x o rosto; nunca deslocar o rosto para caber texto.
- R47. Câmera viva com intenção; empurrão +0,08 a +0,12 em frases fortes, nunca durante texto preso ao mundo.
- R48. Foco em quem fala; refazer o rastreio quando os cortes mudam.
- R49. Planos ruins: cutaway para o nada, clipe repetido, tremido, close que não favorece.
- R50. Nada com cara de HTML (regra máxima).
- R51. Interface real capturada e quebrada em componentes; do site do cliente só fotos, logo, cores e fontes.
- R52. Fundo original; recorte SAM só em 1 a 3 momentos; cabelo difícil não se recorta.
- R53. Vídeo real é o foco quando existe; "toda palavra vira motion" só sem imagem real.
- R54. Motion blur real em todo movimento, nunca atravessando corte; no motion, de camada desligado.
- R55. Letra premium: sobe 60 px em 7 quadros, blur 18 px, saída 3 quadros, sem overshoot.
- R56. Nunca easing linear nem bounce; lei do vetor nas costuras; 2 a 3 tipos de transição por filme.
- R57. Imagem parada nunca congelada seca; fim segura o último quadro, nunca um anterior.
- R58. 3D atrás da cabeça ou acima do cabelo com 30 px de folga; nunca atravessa corte.
- R59. Telas cheias variam; documento gerado com marca e números fictícios; 1 a 3 por minuto.
- R60. Variar fundos, registros e direção dentro do lote; perfil diário com outra cara.
- R61. Look Lee: órbita só nos blur cards, texto como âncora; rosto sempre legível.
- R62. Estudar a referência medindo quadros, pixels e hex antes de criar look novo.

**Áudio**
- R63. −14 LUFS em 2 passadas, TP ≤ −1 (mirar −1,2 a −1,5); SEP 16:9 −16 LUFS.
- R64. Voz na frente; trilha medida contra a voz (BED_REL 21, ~16, ~13, ~10 dB pela receita).
- R65. Trilha nova a cada vídeo (registrar.py check e add).
- R66. Trilha no gancho e até o último quadro; edição 15 s mais longa; nada de pausa antes do CTA.
- R67. Gênero pelo tom; escolher a trilha antes de montar; dizer que não ouviu.
- R68. Nenhum som sintetizado por código; só banco das receitas, Epidemic ou ElevenLabs.
- R69. Referência nomeada: copiar arquivos e níveis dela.
- R70. Um SFX por evento, transiente no quadro; 3 cliques alternando em todo letreiro.
- R71. SFX baixos desde a v1 (~−46 e ~−29 dB; cortes de live −52 e −36).
- R72. Voz não tratada: cadeia Locutor rádio; receita com cadeia própria segue a receita.
- R73. Voz sintética no eleven_v4, grafia fonética, pausas abertas no ffmpeg, nunca pitch shift.
- R74. Todo áudio gerado se confere por transcrição antes de mostrar.
- R75. Ajuste só de som: refazer mix e mux, sem render.
- R76. Spotting pela ação; refazer depois de toda mudança de montagem.
- R77. Prévia AAC ≥ 192k; pico da cópia limitado a −1,5 dBTP.

**Cor**
- R78. Ordem: técnica, exposição, balanço de branco, look, acabamento.
- R79. Log fica técnico até a pessoa escolher o look; nunca entregar chapado.
- R80. Cor se aprova em prints A|B; nunca re-renderizar sem prints.
- R81. Casar câmeras pela pele (±5% luma, ±4% cor), nunca pelo quadro inteiro.
- R82. Cor nova do log com denoise de croma; pele só no matiz de pele, protegendo lábios.
- R83. Altas comprimidas na luma; "estourado" repetido = ~1 stop.
- R84. Medir o que o metadado não diz (anamórfica, câmera girada, D-Log M, full range, véu de lente).
- R85. LUT é da pessoa e da câmera daquela gravação; nome novo a cada versão.
- R86. Looks aprovados como ponto de partida (SEP V2, Película,- C).

**QA e entrega**
- R87. QA completo no arquivo final antes da revisão (texto, quadros, áudio, retranscrição).
- R88. Ferramentas de QA da receita até dar OK.
- R89. Prints e style frames antes do render quando há mudança visual.
- R90. Nada de "pronto" sem medida; provar ponto a ponto; dizer o que não foi feito.
- R91. Revisor independente; 3 voltas e manda a melhor dizendo o que falta.
- R92. Entrega em 1080, nunca 4K.
- R93. Codec e fps pela receita e pelo fluxo; portal só H.264.
- R94. Cópia de revisão H.264 < 45 MB; final em qualidade no Frame.io.
- R95. Nomes de arquivo: agência em inglês; fluxo do Editor de Vídeo com cliente, peça, versão e formato.
- R96. Pessoa falando termina na última fala; sem freeze; segurar quadro só onde a receita aprovou.
- R97. Corrigiu num, corrige em todos; reel antigo se refaz na receita atual.
- R98. Uma fila de render por vez.
- R99. Licença registrada em cada entrega (B-roll, trilha, SFX).
- R100. Capa do quadro do vídeo aprovado (sha256); uma revisão por vídeo.

**Fluxo, aprovação e comunicação**
- R101. Toda revisão vira lição (`melhoria-continua-edicao`) antes da próxima versão.
- R102. Ajuste pontual sobre a versão anterior, como versão nova do mesmo pedido.
- R103. Pedido repetido é edição nova do zero.
- R104. Um vídeo primeiro; testes de 10 s quando o estilo não é óbvio; até 2 tarefas.
- R105. Nada sai sem a aprovação de uma pessoa; nunca publicar nem mandar a terceiro.
- R106. A pessoa responsável diz se o vídeo fica com o editor do time ou com outro editor; o julgamento criativo é do editor.
- R107. Edição de outro editor não se corrige sozinho.
- R108. Agência e Fontes: 4 etapas; vídeo só com ideia e copy aprovadas.
- R109. Um cliente por vez; nada de um cliente vai para outro.
- R110. O ofício viaja; cliente, fato, arquivo e conexão de uma empresa não saem dela.
- R111. Regra nova só com o aceite da pessoa responsável.
- R112. Chat em português, curto, sem travessão e sem termo técnico; link completo.
- R113. Entrega na mensagem final, com o arquivo e "Aprova ou quer ajuste?".
- R114. Agência sempre em inglês; ao cliente, nunca nome de funcionário ou bot.
- R115. Anexo numa nota de revisão entra no vídeo naquele ponto.
- R116. Dúvida objetiva, sem parar o trabalho; não perguntar o que o material responde.

**Infra e render**
- R117. Render na máquina local (skill `render-local`); no máximo 8 processos de ffmpeg ou workers ao mesmo tempo.
- R118. Caixa de 32 GB e 16 núcleos; 137 = reduzir paralelismo ou resolução por pedaço, nunca repetir igual; motion 4K num processo.
- R119. Disco nunca acima de 50% (439 GB); apagar brutos depois da aprovação.
- R120. Trabalho longo em segundo plano com log e checkpoint; esperar com wait, nunca pgrep.
- R121. Trabalho em pasta durável; temporário só dentro do pedido.
- R122. ffmpeg sem perder quadro (ffprobe antes do concat, reinit_filter, apad + -t).
- R123. Baixar sem contornar bloqueio; YouTube pelo yt-baixar; Drive nunca pelo navegador.
- R124. rclone com chunk 512M e check; nunca rclone link; Frame.io empilha versão na mesma pasta.

**Geração com IA**
- R125. Material real primeiro; cena gerada só com pedido e ok.
- R126. Só a ferramenta de geração conectada, cotado, ok por escrito, teto 10.000 créditos, até 2 tentativas.
- R127. Rascunho barato primeiro; alta só com o sim.
- R128. Alteração em cena gerada é cena regerada do zero, nunca remendo.
- R129. Cena é filme: planos, câmera com intenção, ação contínua, mesma gente.
- R130. Referência manda mais que texto; prompt validado vai verbatim.
- R131. Fiel ao real do cliente; render nunca entra cru; IA nunca redesenha rosto.
- R132. Conferir todo take (pessoas, cortes inventados, áudio, luz, continuidade) antes de mostrar.
- R133. Assets de imagem pelo Muse; GPT Image só com pedido.
- R134. Avatar do perfil: GabeV2 e ZIM01-48; nunca revelar que é IA.
- R135. Filme assinado por uma IA é feito inteiro por ela.
