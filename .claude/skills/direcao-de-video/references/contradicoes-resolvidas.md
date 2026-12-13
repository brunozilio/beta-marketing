# Contradições resolvidas

Onde duas regras ou receitas mandam coisas diferentes, aqui está o que vale e o que o editor faz. Regra geral: a ficha do
cliente vence o manual; a receita vence a regra geral no que é estilo dela. No fim, os pontos que só a pessoa decide. Os
códigos C01 a C38 são citados por outras skills: não renumere.

---

**C01. Pausa depois do gancho e "mundos" nos cortes de live.**
A receita `cortes-de-live` usa GANCHO → pausa de ~1,7 s com capa e rack focus → CONTEÚDO, com mundos navy, claro e preto
trocando a cada 2 a 7 s. Nos cortes do Jack o gancho emenda no corpo sem pausa (um impacto na emenda pode, pausa não);
mundo azul chapado o tempo todo e pessoa recortada o vídeo inteiro são cara de HTML; o motion segue o look do Lee com placa
natural do próprio fundo. Vale: cortes do Jack sem pausa, na variante webcam da `motion-premium-kinetic-type` ou no padrão
aprovado da skill de marca dele; pausa só se a pessoa pedir.

**C02. `video-use` corta no limite de palavra da transcrição.**
A skill de terceiro `video-use` faz "snap no limite de palavra do Scribe". Vale: borda só pela forma de onda (R01); se a
`video-use` for usada, as bordas se refazem pela R01.

**C03. Onde renderizar.**
Vale: todo render roda na máquina local (skill `render-local`), com no máximo 8 processos ao mesmo tempo (R117).

**C04. Quem sobe e quando (Drive, Frame.io, Asana).**
Algumas receitas sobem no Drive sozinhas; outras pedem OK explícito. Vale: nada sobe ao Frame.io, ao Asana ou ao Drive
antes da aprovação de uma pessoa. Depois dela, o editor entrega no lugar combinado (Final Shorts no Frame.io, pasta do mês
no Drive) sem pedir de novo; destino novo, pergunta.

**C05. −16 LUFS ou −14 LUFS.**
Vale por formato: depoimento 16:9 (`depoimento-em-shorts`) a −16 LUFS / TP −1,5; todo vertical e social a −14
LUFS. Nunca −30 LUFS para igualar a uma referência.

**C06. True peak final.**
As receitas usam −1,0 (filme-de-lancamento, motion-premium-kinetic-type), −1,2 (cortes, azul, edit premium, showreel), −1,5
(edit-falando, tela dividida, cópias de revisão), −1,8 (kit-reel), −2 na exportação do time de Vídeo (porque o AAC sobe o pico). Vale:
o que for mais baixo entre a receita e −1,0, medido no arquivo FINAL. O editor mira −1,2 a −1,5 e mede depois do AAC.

**C07. Alinhamento forçado ou forma de onda nas bordas.**
O MMS_FA pode comer palavras e duplicar frases nas bordas. Vale: bordas de corte sempre pela forma de onda; MMS_FA só para o
tempo do letreiro, e conferido (`qa_texto_fala.py`).

**C08. "Living Benefit(s)" no plural ou no singular.**
Vale: sempre "Living Benefit" e "Benefício em Vida" no singular, mesmo quando a pessoa fala no plural, salvo roteiro do
cliente escrito de outro jeito.

**C09. Texto atrás da cabeça.**
Uma receita de cliente pede 8 a 10 textos atrás da cabeça a cada ~2 min (4 a 5 por minuto); com recorte ruim, a cliente pede
nada atrás da cabeça; a regra geral é recorte só em 1 a 3 momentos. Vale: atrás da cabeça só quando o recorte fica limpo
em tamanho real, em poucos momentos, e nunca com cabelo difícil; no edit falando dessa receita a densidade dela vale
se o recorte passar.

**C10. HEVC ou H.264 na entrega.**
Vale por fluxo: ADS PRO e receitas do kit em H.264; fluxo do Editor de Vídeo com final HEVC `hvc1` 30 fps + cópia H.264 (o
`final-export --h264` faz a cópia para o Metricool); portal de aprovação sempre H.264 (não reproduz HEVC).

**C11. Fontes "com cara de IA".**
Instrument Serif é aprovada no edit falando (Inter Tight + Instrument Serif champanhe) e no Benefício em Vida; Sora, Manrope
e Instrument Serif são reprovadas como "cara de IA" na tela dividida do perfil; Sora e Manrope são fontes de marca da casa.
Vale por formato: tela dividida só com os estilos fechados dela; edit falando com a fonte do motor ou da ficha; marca da
casa com a fonte da marca.

**C12. Efeito sonoro gerado, sintetizado ou do banco.**
Vale: nenhum som sintetizado por código (R68). Nos vídeos da agência, só o banco da receita. ElevenLabs só para o que nenhum
banco tem; no promoclean, os SFX de montagem do ElevenLabs fazem parte do look aprovado. No lugar do pack gerado por código
da edit-falando e do `quique`/`tique` sintetizado da tela dividida, usar arquivos reais com o mesmo nome de vaga (ver o
ponto 2 abaixo).

**C13. Shimmer.**
Proibido nas letras da edicao-premium-3d ("parece um címbalo"); usado na edit-falando a −31,9 dB por baixo do snap das
palavras atrás da cabeça e na capa dos cortes de live (−19 a −20 dB). Vale: por receita; nunca shimmer como som de letra
comum.

**C14. Zona segura do vertical.**
Padrão da agência: base 1500 e direita 887 abaixo de y 1110. Edit falando da agência e do time de Vídeo: texto até 1340, nada abaixo de 1480 (nome
1370 a 1565). Tela dividida: legenda entre 1340 e 1480. motion-premium-kinetic-type: 245 a 1495 e coluna de botões x > 950
abaixo de y 1000. Lee: nada nos 25% de baixo. Capa de reels: 250 a 1670. Perfil com avatar: legenda no peito em y 1640. Vale: a ficha
do cliente; sem ficha, a receita; sem nada, texto principal até 1340 e legenda até 1480.

**C15. Halo escuro ou halo da cor da letra.**
A edit-falando proíbe penumbra escura atrás da letra; a motion-premium-kinetic-type usa sombra e halo escuro largo (branco
some no céu nublado). Vale pelo fundo: halo da cor da letra por padrão; sombra escura larga só com texto branco sobre fundo
claro no estilo CAU.

**C16. Volume da trilha: absoluto ou relativo à voz.**
Cada receita tem o seu número aprovado: cortes −15,5 dB com ducking 55%; azul `TRILHA_DB −15` (~13 dB abaixo da voz); edit
premium `TRILHA_DB −10/−11` sobre a faixa normalizada a −15,3 LUFS (~16 dB abaixo); edit-falando −12 dB; tela dividida ~10
dB (a −32 LUFS some); motion-premium-kinetic-type ~11 LU com duck de −6 dB; Lee `BED_REL=21`; demo ~8 dB; promoclean ~−7
dB. Vale: medida relativa à voz medida, com o número da receita usada; nunca copiar o número de uma receita para outra.

**C17. Nível do clique de letra.**
Cortes de live "bem baixinho" (key −36, 1ª palavra −52). Edit premium e azul: forte −29,2, leve −46,1 (azul ainda −3 dB);
−55 na 1ª linha fica inaudível. Lee: palavra azul −27,2, demais −29,2. promoclean: snap em toda palavra que acende, bold +2
dB. demo: pool de snaps a ~−40. Vale: por receita.

**C18. Voz "Locutor rádio" para todos ou cadeia de cada receita.**
Receitas com cadeia própria: edit premium (highpass + 2,5:1), cortes (cadeia própria), showreel (voz já polida, intacta), Lee
(ganho fixo da lapela a −16), depoimento (Voice Isolation + Leveler). Vale: Locutor rádio para voz que ainda não foi tratada;
a receita manda quando já tem cadeia aprovada para aquele cliente.

**C19. Como o vídeo termina.**
Edit falando (gramática da edit-falando): fade para preto nos 12 últimos quadros. Time de Vídeo e demo-motion: pessoa falando termina na
última fala, sem freeze nem cartela, e a música corta com a imagem. EPN: segura o último quadro com o letreiro vivo +
trombone. Edit premium: fade de 1,8 s da trilha sob o whoosh final. promoclean: trilha até o último quadro, só 4 quadros
escurecendo. Vale: por receita; sem receita, terminar na última fala sem freeze (ponto 4 abaixo).

**C20. Pausas e respiros.**
Edit falando: pausa > 0,45 s vira 0,15 s. Depoimento SEP: mantém até 0,8 s e encolhe as maiores para 0,4 s ("let it
breathe"). Cortes de live: saem pausas internas ≥ 0,22 s. Tela dividida: corta pausas > 0,35 s. Podcast inteiro: > 1,0 s
vira 0,45 s. Vale: por receita (R09).

**C21. Cena gerada por IA nos clientes da agência.**
Vale: o padrão é sem cena gerada; gera-se só com pedido ou ok explícito, cotado antes, com teto de 10.000 créditos e
material real antes de gerar (R125, R126).

**C22. Desfoque de fundo.**
Vale: por receita; no padrão da agência em 9:16, nada de fundo escurecido ou desfocado nos picos; no look Lee os blur cards fazem
parte do estilo.

**C23. Caixa da palavra-chave.**
Alexandra: termo-chave em CAPS. Outro cliente: sentence case vindo da transcrição. Vale: por cliente (ficha).

**C24. Grafia do título do pastor.**
Vale: a grafia do pedido mais novo do cliente, registrada no glossário da marca (R24).

**C25. Cor padrão de vlog.**
Vale: balanço de branco primeiro e o padrão de vlog da R86; o look da ficha do cliente quando existir.

**C26. Câmera no corte.**
Edit premium: troca de câmera é corte seco, sem punch de entrada nem flash P&B. Azul: alterna 1,0/1,30 a cada corte e põe
punch 1,15 no jump cut. Lee: punch virtual pode ser MOVE_IN de 0,8 s. Cortes de live: whips com blur entre mundos.
Referência "soletra": todo plano entra apertado e abre. Vale: por receita; flash P&B no corte nunca.

**C27. Motion blur.**
motion-premium-kinetic-type: ligado em tudo (270°, 32 amostras, inclusive precomps). motion/Lee: motion blur de CAMADA
desligado (quadro duplicado no corte). Azul, showreel e edit premium: ligado e preso ao corte pelo motor. Vale: por
ferramenta; em todas, nunca atravessando corte.

**C28. Light sweep, glare e lens flare.**
demo-motion: nada de glare ou light sweep atravessando texto. Lee: CC Light Sweep na palavra azul quando ela pousa.
Showreel: lens flare é a transição preferida. Vale: por receita.

**C29. UI e pílulas de vidro.**
Cortes e demo: nenhum card ou pílula. Showreel: até 2 momentos de UI por vídeo, sempre com profundidade. Pílula visionOS só
se pedir. Vale: por receita, com a R50 acima de todas.

**C30. Recorte da pessoa.**
Azul: proibido (fundo expandido). Edit premium: texto atrás da cabeça com SAM. Showreel: recorte só nos quadros com algo
atrás. motion: sem Object Matte. Pessoa recortada o vídeo inteiro é cara de HTML. Vale: recorte pontual sim, vídeo inteiro
recortado ou borda ruim nunca (R52).

**C31. Palavra grande do look Lee.**
Multi-câmera (V7): azul neon com rampa. Single-cam: serifada branca com degradê branco → cinza escuro. Não é contradição:
duas variantes aprovadas; a do cliente é a da última aprovação dele.

**C32. Legenda: CAPS ou frase.**
`video-use`: `bold-overlay` de 2 palavras em MAIÚSCULAS. Azul: caixa da frase vinda da fala. Depoimento: `.srt` em
sentence case. Cortes de podcast da edit-falando: palavra em destaque com a cor do cliente. Vale: por receita e ficha.

**C33. Transcrição na CPU.**
A `video-use` trata "Whisper local na CPU" como antipadrão (prefere o Scribe); Lee usa faster-whisper int8 na CPU. Vale: os
dois servem para saber QUAL palavra; a borda é sempre da forma de onda.

**C34. Câmera travada na geração ou em movimento.**
Num filme gerado, câmera travada na geração e movimento na montagem; no aéreo, drone em movimento (travado parece falso).
Vale: cada uma no seu tipo de plano.

**C35. Duas cópias da mesma receita.**
`kinetic-preto-e-dourado` (motion-premium-kinetic-type) e `azul-com-telas-3d` (edicao-premium-3d) têm a receita principal
(regras novas) e a pasta `versao-servidor-linux/` (porte para Linux). Vale: as regras da receita principal
+ os scripts do porte; ver `references/roteamento.md`, seção 4.

**C36. Voz "perto de −6 dB" na ficha de cliente.**
Uma ficha de cliente pede "voz perto de −6 dB"; as entregas aprovadas saem a −14 LUFS integrado. Vale por enquanto: −14 LUFS
integrado com a voz bem acima da trilha (o "−6 dB" parece pico de voz, não volume integrado). Aberto: ponto 1 abaixo.

**C37. Ficha de cliente: "sem cortes secos".**
Uma ficha de cliente pede "sem cortes secos" no reel motion; manual e receitas fazem troca de câmera em corte seco. Vale: na
Fontes, reel de motion sem corte seco (transição de continuidade); edit falando desse cliente com corte seco na troca de câmera
até a pessoa dizer outra coisa (ponto 3 abaixo).

**C38. SM Política: uma rodada de QC.**
A ficha pede QC automático com no máximo uma rodada de correção; o manual permite até 3 voltas. Vale: a ficha do cliente.

---

## Pontos que só a pessoa pode decidir
1. **Voz "perto de −6 dB" da ficha de cliente:** é pico ou volume? Hoje se entrega a −14 LUFS integrado (C36).
2. **Pack de SFX da edit-falando, gerado por código:** com a R68 (nada sintetizado), ele ainda pode entrar nos vídeos da
   agência e dos clientes, ou só no produto de origem? Os termos de uso dele também estão "a aprovar".
3. **"Sem cortes secos" da ficha de cliente:** vale só para o reel de motion ou também para o edit falando (C37)?
4. **Fim de vídeo sem receita definida:** fade de 12 quadros, segurar o último quadro ou cortar na última fala (C19)?
5. **Zona segura única:** unificar 1340 / 1480 / 1500 num padrão só para os clientes sem ficha (C14)?
6. **Cena gerada por IA nos clientes da agência:** "sem cena gerada" continua como padrão (C21)?
7. **Receita "Estúdio Escuro" (podcast, estilo 6):** o teste de 10 s vira receita aprovada?
8. **Trilha "piano minimalista ou ambient, sem batida nem vocal"** das preferências de edição da casa: está "a confirmar".
