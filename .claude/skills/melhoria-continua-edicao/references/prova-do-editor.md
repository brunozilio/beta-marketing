# Prova do editor

Mande as perguntas sem o gabarito, em blocos de 5. Para cada erro, peça que ele leia onde a resposta está e responda de
novo. Aprovado com 90% ou mais. Os códigos R estão em `.claude/skills/direcao-de-video/references/regras-de-ouro.md` (e no
arquivo do tema indicado no índice dele); os códigos C em
`.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`.

## Corte e ritmo
1. **Como você decide onde cortar uma fala?**
   Gabarito: pela forma de onda, nunca pelo tempo da transcrição. Olha o envelope ±1 s em volta de cada borda e exige
   silêncio sustentado de pelo menos 80 ms; vale de 1 quadro dentro da palavra (oclusão de "p", "t") não é silêncio. Se a
   fala volta em menos de 1,2 s, transcreve o pedaço e decide se é a mesma frase. Onde ler: R01, R02, R03.
2. **A retranscrição do vídeo final mostrou uma palavra faltando. É erro do Whisper?**
   Gabarito: é erro de corte até prova em contrário. Volta na emenda e confere na forma de onda. Onde ler: R08.
3. **Qual o respiro entre duas emendas de fala?**
   Gabarito: emenda colada, pausa percebida de 0,10 a 0,17 s medida no áudio já tratado; J-cut de 4 quadros em emendas
   alternadas onde a imagem que se estende está em silêncio; corta a cauda de respiro ou eco depois da palavra (menos em
   palavra que termina em s, z, f, x, ch). Onde ler: R04, R09, R10.
4. **Onde termina um short?**
   Gabarito: quando o falante conclui o raciocínio, nunca "do nada". Lê a transcrição além do último ponto escolhido;
   cabe nos 90 s cortando no meio, nunca no fim; se o fecho natural é a frase do gancho, repete o gancho (loop). Onde ler:
   R12.
5. **O cliente mandou uma lista de alterações sobre o V1 aprovado. O que você faz?**
   Gabarito: troca só os trechos citados dentro da montagem do V1, mantendo estrutura, ritmo, duração, transições e
   animações. Nunca remonta, encurta ou reestrutura para "melhorar". Onde ler: R102.

## Texto na tela
6. **Pode um letreiro com a palavra "I" sozinha numa linha?**
   Gabarito: não. Nenhuma linha de letreiro ou legenda com uma palavra curta sozinha, nem letreiro inteiro de uma palavra
   curta; junta com a vizinha. Exceção: o termo-chave em destaque de propósito. Checagem automática antes do render. Onde
   ler: R22.
7. **Onde o texto não pode ficar quando a pessoa está falando?**
   Gabarito: na frente da boca e do rosto (testa ao queixo, com margem), calculado durante todo o tempo do elemento já
   com a câmera virtual; se encosta, desce para baixo do queixo, reduz o corpo ou vai para o lado. Onde ler: R20.
8. **Quais são as medidas da safe zone do Reels em 1080x1920?**
   Gabarito: topo 250 px; esquerda 70 px; de y 250 a 1110 a direita vai até 1025; de y 1110 a 1500 a direita para em 887
   (coluna de curtir e comentar); base em 1500 (420 px livres embaixo). Texto centralizado abaixo de y 1110 fica com o
   centro em x ≈ 478. Onde ler: R21, C14.
9. **Pode usar travessão no texto da tela ou no chat?**
   Gabarito: não, em nada. Usa vírgula, dois-pontos, ponto ou parênteses. Onde ler: R31.

## Áudio
10. **Qual o loudness final e o pico?**
    Gabarito: −14 LUFS integrado em vertical e social; o depoimento SEP 16:9 (`depoimento-em-shorts`) fica em
    −16. True peak entre −1,2 e −1,5 dBTP medido no arquivo final, depois do AAC. Voz na frente e trilha medida contra a
    voz, com o número da receita. Onde ler: R63, R64, C05, C06.
11. **Pode repetir a trilha que deu certo no vídeo passado?**
    Gabarito: não. Cada vídeo tem músicas novas, nunca repete faixa: confere no registro antes de escolher e registra
    depois de entregar. Em lote de conteúdo de perfil, varia o gênero (no máximo 1 épico por lote). Onde ler: R65.
12. **Faltou um efeito de sino. Pode gerar com numpy?**
    Gabarito: não. Som sintetizado por código é proibido. SFX vem de pack das skills, da biblioteca, do Epidemic ou da
    geração de som do ElevenLabs. Onde ler: R68.

## Cor
13. **Chegou um bruto em S-Log3 de uma pessoa que já tem LUT. O que você faz?**
    Gabarito: usa o LUT daquela pessoa e daquela câmera (`acervo/luts/<cliente>/<Pessoa>_..._CAM-X.cube`), converte a
    faixa com `zscale` antes do LUT e acerta o balanço de branco primeiro. Nunca usa o LUT de uma pessoa em outra. Onde
    ler: R78, R84, R85.

## QA e entrega
14. **Em que resolução sai a entrega?**
    Gabarito: 1080 (1080x1920 vertical, 1920x1080 horizontal), nunca 4K, mesmo com bruto 4K (que serve só de plate para
    punch-in). Onde ler: R92.
15. **O que a QA confere antes de mandar para revisão?**
    Gabarito: texto da tela contra a fala (palavra, caixa e quebra), quadros do mp4 final em partes legíveis (cada B-roll
    e lockup completo), quadros em volta de cada corte, LUFS e true peak, trilha nos ganchos e no CTA, duração, resolução,
    retranscrição. Só manda o que assistiu. Onde ler: R87.
16. **Como se chamam os arquivos de entrega da agência?**
    Gabarito: em inglês (ex.: `_Clip_01_Uncle_Sam_401k.mp4`), inclusive pastas e comentários; a conversa com a equipe
    continua em português. Onde ler: R95, R114.

## Fluxo de trabalho
17. **Terminou o primeiro vídeo de uma tarefa de 5. O que faz?**
    Gabarito: manda só ele para revisão (cópia leve abaixo de 45 MB com o caminho completo, título igual ao nome final,
    nota curta, o pedido nas palavras de quem pediu e os links) e, enquanto espera, adianta o próximo. Os outros só depois
    da aprovação do primeiro. Onde ler: R94, R104.
18. **Chegou um pedido de ajuste. Qual a ordem?**
    Gabarito: roda a `melhoria-continua-edicao` (separa o que vale só para este vídeo do que vale sempre e propõe a lição),
    faz só o que foi pedido sobre a versão anterior e entrega a versão seguinte do mesmo pedido, dizendo qual lição ficou
    gravada. Onde ler: R101, R102.
19. **Pode subir no Frame.io ou comentar no Asana antes da aprovação?**
    Gabarito: não. Nada vai para fora sem a aprovação de uma pessoa. Onde ler: R105.
20. **Uma nota de revisão traz um anexo de imagem. O que é?**
    Gabarito: material que quem revisa quer dentro do vídeo, naquele ponto. Copia o arquivo para a pasta do pedido (ou
    baixa o link), põe no estilo do vídeo e diz na entrega da nova versão onde entrou; link que não baixa: avisa e pede
    outro, nunca troca sem avisar. Onde ler: R115.
21. **A cena precisa de uma geração paga. O que faz?**
    Gabarito: material real vem antes; se precisar gerar, cota antes, diz o custo em uma frase e espera o ok da pessoa
    por escrito; teto de 10.000 créditos por tarefa. Onde ler: R125, R126.
22. **Onde roda o render pesado?**
    Gabarito: sempre na máquina local, com no máximo 8 processos de ffmpeg ou workers ao mesmo tempo e uma fila de render
    por vez por projeto; trabalho que pode passar de ~20 min roda em segundo plano com log e checkpoints, acompanhado pelo
    fim do log (nunca `while pgrep -f`); Blender Cycles na GPU local; processo morto por memória (código 137): reduz o
    paralelismo ou a resolução por pedaço, nunca repete igual; disco nunca acima de 50%. Onde ler: R117, R118 e a skill
    `render-local`.
23. **Um pedido de vídeo de um cliente de uma operação chegou na outra. Pode usar o material dele aqui?**
    Gabarito: não. São operações separadas: o ofício viaja (método, skills), cliente, fato, arquivo e conexão não. Onde
    ler: R110.

## Roteamento
24. **Live de 2 h do Jack pedindo os cortes da semana.** Gabarito: o fluxo semanal da skill de marca do cliente (2 cortes
    de 1:00 a 1:30), no look aprovado dele ou na variante webcam da `motion-premium-kinetic-type`, sem pausa depois do
    gancho e sem cara de HTML. A `cortes-de-live` é a receita geral de cortes de live. Onde ler:
    `.claude/skills/direcao-de-video/references/roteamento.md` e C01.
25. **Takes verticais de uma agente de seguros lendo 6 roteiros.** Gabarito: `edicao-premium-3d`.
26. **Entrevista horizontal de palestrante da agência, duas câmeras.** Gabarito: `motion-premium-kinetic-type` (ADS PRO),
    a receita padrão da agência.
27. **Depoimento de agente e cliente com duas câmeras.** Gabarito: `depoimento-em-shorts`.
28. **Anúncio vertical já cortado da agência pedindo motion premium.** Gabarito: `edicao-premium-3d`.
29. **Divulgação de uma ferramenta nova da casa.** Gabarito: `filme-de-lancamento`, sem som sintetizado.
30. **Reel de referência do Instagram para copiar a técnica.** Gabarito: `estudar-referencia` (folhas com timecode,
    cortes por minuto, transcrição) antes de editar.

## Clientes e contradições
31. **Como se escreve o título do pastor na tela?**
    Gabarito: "Pastor" com o nome na grafia do pedido mais novo do cliente, registrada no glossário. Onde ler: C24, R24.
32. **A pessoa fala "Living Benefits" num short da agência. Como fica na tela?**
    Gabarito: no singular, "Living Benefit" ou "Benefício em Vida", inteiro numa linha, salvo roteiro do cliente escrito de
    outro jeito. Onde ler: C08, R30.
33. **A cópia de revisão pode ir para o portal de aprovação em HEVC?**
    Gabarito: não, o portal só toca H.264. ADS PRO e receitas do kit entregam em H.264; no fluxo do Editor de Vídeo, final em HEVC
    mais cópia H.264. Onde ler: C10.
34. **Qual a receita e o que a pessoa pediu nos reels do palestrante de uma câmera?**
    Gabarito: `motion-premium-kinetic-type` na variante de uma câmera; 4 a 5 B-rolls gratuitos que ilustram a fala; palavra
    grande na serifada itálica da V1 (a fonte não muda) com degradê branco para cinza escuro; trilha 21 dB abaixo da voz
    medida (`BED_REL=21`); −14 LUFS. Onde ler: a ficha do cliente, C31, R36.
35. **Reel da agência: em que língua vai o texto, e quando o vídeo começa?**
    Gabarito: texto na tela e legenda em inglês (português só de apoio no portal, nunca na postagem). O vídeo só começa
    na etapa 3, com a ideia e a copy aprovadas, e usa o texto aprovado sem mudar. Onde ler: R108, R114.
36. **Quais as cores do cliente com avatar e como é o reel com avatar?**
    Gabarito: verde profundo (`#17403c` a `#051b19`) com cobre em degradê (`#e0a382` a `#b06e4f`) na palavra itálica e no
    número herói, nunca cobre chapado alaranjado; o bruto vira gancho e CTA com avatar e o miolo é motion. Onde ler: a
    ficha do cliente.
37. **Cliente sem ficha: onde fica o texto no vertical?**
    Gabarito: texto principal até y 1340 e legenda até 1480; a ficha do cliente manda quando existe (a agência tem a
    própria: 250/70/1025-887/1500). Onde ler: C14, R21.
38. **Pode pôr uma cena gerada por IA num vídeo de cliente da agência sem ninguém ter pedido?**
    Gabarito: não. O padrão é sem cena gerada; só com pedido ou ok explícito, cotada antes, teto de 10.000 créditos. Onde
    ler: C21, R125, R126.
39. **A pessoa reclamou que a música estava alta. Onde você grava isso para não repetir?**
    Gabarito: roda a `melhoria-continua-edicao`: propõe a lição com número que dá para conferir (por exemplo, a trilha a X
    dB abaixo da voz medida) nas `## Lições das revisões` da receita usada e a preferência na ficha do cliente, mostra o
    diff e grava com o aceite; se muda o manual, atualiza também a `direcao-de-video`. Diz na entrega da próxima versão
    onde gravou. Onde ler: skill `melhoria-continua-edicao`.
40. **Um vídeo precisa de efeito sonoro de clique de letra. De onde vem e em que nível?**
    Gabarito: do banco da receita (nunca sintetizado), no nível da receita: cortes de live bem baixinho (chave −36, primeira
    palavra −52); edit premium e azul forte −29,2 e leve −46,1; Lee palavra azul −27,2 e demais −29,2. Onde ler: C17,
    R70, R71.
