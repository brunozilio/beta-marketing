# Filmes com IA: o método da casa

Como fazer, revisar e corrigir filme, cena, take ou still gerado por IA no nível que a pessoa aprova. É método: o ofício
viaja; cliente, fato, arquivo e conexão de uma empresa ficam na ficha daquele cliente, não aqui.

Continua em `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia-prompts-e-qa.md` (prompt bloco a bloco,
armadilhas do motor, conferência do take, montagem, cor e som). Regras curtas em
`.claude/skills/direcao-de-cena-ia/references/regras/geracao-com-ia.md` (R125 a R135).

Os nomes de ferramenta e parâmetro citados aqui (`gerar_video`, `editar_imagem`, `editar_video`, `consultar_geracao`,
`estimar_custo`, `rascunho`, `gerar_audio`, `direcao_de_arte` e afins) são os do MCP de geração da casa (o estúdio de geração).
Sem esse MCP conectado ao Claude Code, diga isso e peça à pessoa; nunca troque por outro serviço por conta própria.

## 1. Quando gerar e quando não

- **Material real vem antes de gerar**: bruto, fotos do cliente, gravação de tela, B-roll livre (Pexels, Mixkit,
  Wikimedia) e motion feito aqui. Gerado só para o que não existe.
- **O perfil da casa não usa cena gerada por IA nos vídeos.** Há cliente que também pede vídeo sem IA (foto e obra
  reais): conferir a ficha do cliente antes de propor geração.
- **Geração só pelo estúdio de geração da casa** (MCP). Higgsfield proibido: o Studio fica no lugar. Avatar pelo HeyGen, nunca um
  avatar de cliente que esteja na conta.
- **Custo**: cotar antes (`estimar_custo` é grátis; cotar chamando a geração com `apenas_cotar` abre pedido de gasto),
  dizer o valor numa frase, esperar o ok da pessoa por escrito; teto de 10.000 créditos por tarefa, com livro de
  créditos por pedido; créditos nunca na tela. Geração que estourou o tempo não se reenvia (acompanhar pelo id com
  `consultar_geracao`; `chave_de_idempotencia` por tentativa); pedido de vídeo não se cancela, então teste é só o que
  foi pedido; no máximo 2 tentativas por cena.

## 2. Motores e preços (a cotação do dia manda)

A tabela de preços muda; use estes números só para planejar e cote sempre antes de gerar.

| Motor e modo | Custo |
|---|---|
| Veo 3.1, 8 s | 64 cr (aposentado da API do Gemini) |
| Kling 3, 1080p sem áudio, 5 s | 400 cr |
| Seedance 2.5 rascunho 480p, 5 s | 471 cr (20 s com 5 refs: 1.311; 15 s com 8 refs: 1.031) |
| Kling 4.0 (até 30 s, 1080p, áudio nativo, até 10 refs) | 1.075 cr por 5 s, contra 1.900 do Seedance 2.5 1080p |
| Seedance 2.5 alta 1080p | 519 cr/s (o rascunho não é descontado; a estimativa é piso) |
| Seedance 2.5 480p | 109 cr/s |
| take de 6 s 21:9 com áudio (R$ 100 = 10.000 cr) | Seedance 480p 654; Seedance 1080p 2.730; MAGI-2 1080p 636 |
| MAGI-2 (promo de lançamento) | 106 cr/s |
| imagens | Nano Banana 2.1 a 2K ~24 a 29 cr; Nano Banana Pro 2K 47; GPT Image 2.6 105 a 123; Muse Images 1.0 10 (2K) |

O Studio arredonda 2 e 3 s para 4 (3 s dá erro). O custo cobrado do Seedance chega a ~1,4x o mostrado no botão (13 s:
botão 1.021, cobrado 1.469).

Escolha do motor:
- **Seedance 2.5**: elenco fixo, multiplano, água, salto, movimento rápido; 24 fps; rascunho 480p antes da alta.
- **MAGI-2**: mesa, interior, gente parada, promo de lançamento com planos de 4 a 6 s; 25 fps.
- **Kling 3** em 1080p sem áudio: clipe que precisa TERMINAR numa foto aprovada (para no último quadro). O **Veo 3.1
  ignora `ultimo_quadro`** (aceita, cobra e não avisa) e pode vir com som mesmo desligado.
- **Kling 3 "cenas"** (uma imagem de quadro inicial, sem 21:9, sem rascunho, 500 caracteres por cena) não serve para
  elenco fixo. **Kling 4.0**: sem `gerar_audio`, ~2.400 caracteres, referências só JPG ou PNG.
- **Imagem**: render vira foto no Nano Banana 2.1 (edição, mesma proporção); retoque de casting e roupa no Muse Images
  1.0; pessoa sem referência no Vertigo 1.0; design com muito texto no GPT Image 2.5; instrução espacial no Nano Banana
  Pro. Pessoa e ambiente em imagens separadas.
- **Comparar motores** (quando pedirem teste): final contra final (1080p contra 1080p), um quadrante por motor, mesmo
  prompt e mesmos inputs, sem som, legenda com motor, resolução e preço. No teste lado a lado, MAGI-2 ganha em mesa,
  interior e gente parada; Seedance em água, salto e movimento rápido.

## 3. Os sete princípios (o porquê de tudo)

1. **Cena é filme, não frame.** Decupada em planos com corte seco, cada um com lente, altura e movimento próprios, e
   sempre acontece algo. Plano parado de 8 s reprova (falta dinamismo de câmera).
2. **Referência não é foto para animar.** Nenhum plano repete o enquadramento de uma referência ("do not open on the
   exact framing of the reference and do not animate it as a still").
3. **Realismo sempre.** Gente real em fundo com cara de CGI reprova na hora (parece gente real dentro de um render).
   Render nunca entra cru: vira foto antes. Todo prompt leva bloco de realismo e negativos de render.
4. **Fidelidade ao real do cliente.** Arquitetura, produto, geografia e sol não mudam. O render às vezes mente; vale o
   lugar real.
5. **Continuidade travada.** Pessoa, roupa, objeto, comida e luz iguais em todos os planos, com texto fixo e imagem
   de referência.
6. **Pensar junto antes de gastar.** Ideia, batidas e decupagem em texto curto; prompt só quando a cena fecha; geração
   só com custo cotado e um sim.
7. **Erro de take se regenera.** Nunca esconder com zoom, recorte, máscara ou remendo. "Gera de novo" é do zero, mesmo
   prompt e mesmas imagens.

A bíblia de prompts do estúdio de geração (`acervo/<pasta do estúdio>/zimPromptBible.parte-*.md`) acrescenta as cinco leis do DNA
cinematográfico: (0) palavra que não vira pixel ou som se corta, e emoção se escreve em músculo e medida ("ombros
sobem, mandíbula trava", "183 cm", "110 km/h"); (1) nunca posado, sempre um beat capturado no meio da ação; (2) luz só
de práticas que existem na cena, câmera do lado da sombra, luz descrita por direção, qualidade e temperatura, nunca por
equipamento; (3) enquadramento fora do eixo, nunca centralizado publicitário; (4) textura ultra-real sem deixar um rosto
feio; (5) a emoção dirige a câmera (tensão: mão instável; calma: mão suave; choque: parado e um push-in mínimo; tristeza:
mão baixa e lenta; controle: deslize estabilizado). Lente em graus de campo de visão, com o mm entre parênteses (a
escada de FOV está na bíblia: 107° = 14 a 16 mm, 63° = 28 a 35 mm, 47° = 40 a 50 mm, 18° = 100 a 135 mm, 12° = 180 a
200 mm); tele longa precisa de frase de defesa dizendo o que ela NÃO é.

## 4. Do roteiro à entrega, fase a fase

1. **Ler o briefing e os materiais.** Confirmar a versão FINAL do roteiro (o cliente manda ajustes em PDF ou print
   depois; página publicada e brief podem estar velhos). Montar a tabela bloco a bloco da versão final com o storyboard
   aprovado (quem está em quadro, ação, nota de câmera, locução, tempo) e conferir cada bloco gerado contra ela. Para
   cada render: mostra o prédio inteiro? de que lado? tem gente, barco ou carro que vaza para o vídeo? bate com os
   outros? Levantar furos antes de gerar (de que lado nasce e se põe o sol naquele lugar). Um projeto, um apartamento:
   nunca misturar foto de outra unidade.
2. **Organizar os inputs.** Pasta única numerada (`INPUTS-FILME/01.jpg, 02.jpg…`) com `LEGENDA.md` e folha de contato;
   nos prompts e na conversa só o número ("envie a 03 e a 07"); elenco começa num número próprio. Lugar real ganha fotos
   reais.
3. **Decupar como diretor de fotografia.** Cada plano: início e fim, tamanho (close, médio, aberto, insert), lente,
   altura, movimento (steadicam, mão, grua, travelling, push-in, puxada de foco) e ação. 8 s por cena funciona; 12 s
   ficou longo. Publicidade: troca de câmera a cada corte, corte na cabeça da batida, nunca o mesmo enquadramento em
   planos vizinhos, personagem nunca ganha close sem o produto ou a campanha em quadro.
4. **Bíblia de elementos.** Tudo que se repete (roupa, anel, comida, mesa posta, objeto de mão) com texto fixo em
   inglês colado igual em todo prompt; os principais viram imagem numerada. Às vezes a referência atrapalha (a foto de um
   anel transformou o macro em propaganda de joia): aí vai só texto e "never featured".
5. **Imagens-base.** Render vira foto (seção 2), pessoa e ambiente separados, luz testada em still antes de gastar vídeo.
6. **Prompt do vídeo.** Inglês, um bloco só, NEGATIVE dentro, lista de anexos fora e antes do bloco. Qualquer mudança,
   por menor, reescreve o prompt inteiro (ver `references/filmes-com-ia-prompts-e-qa.md`).
7. **Rascunho primeiro.** Seedance 2.5 pelo MCP do Studio (`gerar_video`), `resolucao: "1080p"` + `rascunho: true` sai
   480p; mostrar o rascunho como arquivo à pessoa e só com o sim pedir a alta (`aprovar_rascunho`, cotada antes). O
   rascunho vence em 7 dias: decidir antes que vença. `gerar_audio: true` sempre, com SFX e sem música.
   Pelo MCP, 480p e 1080p dão vídeos diferentes (o par rascunho e alta só existe na tela do app).
8. **Conferir, corrigir, montar** (QA em `references/filmes-com-ia-prompts-e-qa.md`).
9. **Versão de trabalho do filme inteiro**, montada assim que o storyboard fecha e já no tempo final: plano filmado entra
   como está, plano ainda não gerado entra com o quadro do storyboard aprovado e um selo discreto ("07 · EM PRODUÇÃO"),
   plano sem quadro entra como cartão escuro de uma linha; som, música provisória e cartela final já no lugar. O filme não
   muda de duração entre versões salvo corte aprovado. Escolher o trecho de entrada olhando quadros (macro gasta 0,3 a
   0,5 s até a mão entrar). Toda mudança vira versão nova da mesma revisão, com o defeito dito primeiro. De uma geração
   multiplano entra só o plano que passou. Comparativo lado a lado só dos trechos trocados.
10. **Aprovação e entrega.** Logo, título e assinatura na pós com o vetor oficial, nunca gerados. Cartela feita pelo
    design entra como foi entregue (não fazer cartela provisória); conferir o texto da cartela contra o roteiro. Master
    grande não sobe para revisão: cópia H.264 CRF 23 + AAC. Versão aprovada na pasta de entregas do job.

## 5. Refação x edição

- **Alteração pedida pelo cliente = cena REGENERADA do zero**, no Seedance, modo referências, só com material já
  aprovado (fichas, placas aprovadas, fotos do cliente). "Cena" é o take inteiro onde está a mudança.
- **Proibido como conserto**: `editar_video`, Clone, `gerar_angulo`, `gerar_video` em modo edit sobre take
  pronto, `editar_imagem` num quadro do filme, placa nova ou quadro inicial composto para animar. Antes de propor imagem
  intermediária, perguntar. Exceção só com autorização explícita no próprio pedido.
- Regenerar vence o modo edit do Seedance (edit só se trivial e sem gente, rosto, criança nem arquitetura em vários
  pontos). Vale para imagem também: sempre do zero, nunca encadear edições (a textura degrada).
- **Retoque de pós**: há cliente que proíbe (nada de recolorir, apagar objeto ou correção local; "gera novo"). Quando
  proibido, corte, reenquadre, montagem, cor primária por plano, som, narração e letreiro continuam liberados. Nas
  outras peças da casa (capas, design) o retoque e a recolagem por código seguem normais.
- **Pickup** (defeito achado na nossa QA) é geração nova curta só do plano ruim, e sai mais barato que refazer a cena;
  alteração do cliente não é pickup.
- **Travar referência só no que o cliente exige** (prédio, logo, produto, pessoas pedidas); luz, ambiente, composição
  e textura ficam livres para a IA. Assets demais deixam a cena vazia e apática.
- **Antes de pedir um asset ao cliente**, procurar em toda a árvore do job (handoffs, lockups, código da página,
  biblioteca da marca, Drive) por nome e conteúdo, e medir o tamanho em tela para ver se segura. Vetor se pede cedo,
  nunca no fim.
- Filme NOVO pode ter imagens-base novas, cada uma a partir de referência aprovada; "só Seedance" é regra de refação.

## 6. Direção e cinematografia que a pessoa cobra

- **Cobertura por batida**: gerais, médios, closes e inserts (mãos, ingrediente, objeto); reações e microexpressões de
  cada personagem; plano por cima do ombro e ponto de vista; câmera com movimento motivado (dolly, slider, mão, puxada
  de foco); blocking natural, nunca gente enfileirada olhando para um lado; objetos reais em quantidade (uma xícara para
  cada um); emoção que muda dentro da cena; luz quente com pele natural, nunca laranja saturado. Um plano só de 3 s por
  batida fica pobre e não parece filme de verdade.
- **Linguagem de trailer**: geral de estabelecimento com travelling curto
  passando por um elemento em primeiro plano; profundidade filmando ATRAVÉS de coisas (galhos, vidro do forno, batente);
  montagem de macros no tempo da música; câmera lenta em 1 ou 2 momentos, "sem exagero"; push-in lento nos rostos nas
  falas emocionais; crescendo de cortes, respiro, revelação no acento; um "comedy button" com a reação de cada um antes da
  assinatura; plano final calmo para a cartela.
- **Notas de direção que mais derrubam plano**: sem fade dentro do
  take; lógica física ("a pessoa jamais pegaria algo no forno sem luva"); lógica de espaço (ninguém num canto sem
  sentido, distâncias coerentes de plano para plano); plano e contraplano com olhares que cruzam; plano só de mãos sem
  mostrar quem faz "falta contextualizar"; luz branca chapada e brilho fake reprovam; escala de objeto ("muito grande o
  biscoito na boca dele"); plano de assinatura com vida e câmera que anda devagar; sugestão da pessoa vale ao pé da
  letra; quem importa tem de ser legível no 1º plano em que aparece, ainda mais no celular; o produto da marca é
  conferido em TODO plano, até de relance; plano final com gente quase imóvel lê como defeito técnico.
- **Uma ação contínua por take**, a mesma gente do começo ao fim (trocar de mãos no meio do take gera fusão).
- **Luz por filme**: cada filme de uma série tem a sua hora, câmera, luz-chave e som (ex.: manhã dourada com sol baixo
  logo depois de nascer, sombras longas, poeira acesa, nunca pôr do sol rosa; ou noite em Kodak 500T). A luz é travada no
  mesmo instante em todos os planos (proibido tarde virar noite).
- **Geografia contínua entre filmes**: mapa do lugar feito quadro a quadro dos filmes aprovados (um ponto fixo de
  referência, o lado nunca filmado) e rodada de continuidade em laço (revisor, correção, revisor) até o novo bater com os
  anteriores.
- **Aéreos**: câmera travada na geração e movimento na montagem funciona para planos internos (a foto do lugar manda na
  altura da câmera), mas aéreo travado fica falso: aéreo pede drone em movimento, árvores balançando, gente andando.

## 7. Voz e áudio gerado

- Voz de IA pelo ElevenLabs, modelo `eleven_v4` com tags (o v3 sai sem variação); voz aprovada não se
  regenera (corrige no mix); o v4 sai quase sem pausa: abrir 0,25 a 0,4 s entre blocos com ffmpeg, nunca regenerar por
  isso. Texto escrito como se fala ("IA" = "iá", números por extenso, sigla e nome estrangeiro grafados como se pronunciam;
  pronúncia difícil se resolve com dicionário fonético e semente fixa, escolhendo a tomada que dois Whisper transcrevem
  igual). Método de voz em filme também na skill `filme-de-lancamento`.
- **Nunca pitch shift nem formant shift** para "rejuvenescer" voz. Se não há voz boa, dizer isso direto.
- Voz de criança: o Voice Design do ElevenLabs e o HeyGen bloqueiam descrição de criança; não contornar. Existem vozes
  pt-BR de timbre jovem feitas para conteúdo infantil; risada de criança de 10 a
  12 anos passa, de bebê não.
- O gerador de SFX do ElevenLabs às vezes FALA o prompt: nada de frase negativa descritiva; pedir "pure laughter only,
  no words". **Conferir todo áudio gerado por transcrição** (Scribe com eventos de áudio) antes de mostrar: só sobe o que
  transcreve igual ao pedido, ou só `[laughs]`.
- **Nenhum som sintetizado por código**: SFX e trilha vêm de arquivo real (packs das skills, Epidemic) ou
  da geração de som do ElevenLabs. SFX gerados no ElevenLabs saem baixos: normalizar e conferir. Efeito gerado no
  ElevenLabs pode ser usado dentro do vídeo, mas não distribuído solto nem em biblioteca.
- Take do Seedance pedido com "sound effects only" vem com cama musical baixa (picos sustentados em ~516 a 531 Hz e
  ~109 a 125 Hz): usar sem o som do take e avisar; nunca desligar o áudio por conta própria sem dizer.

## 8. Orquestração, conversa e entrega

- **Planejar com o modelo mais forte e executar com outro** (vale também para séries de vídeo): o planejador escreve
  decupagem e prompts e nunca gasta; o executor faz exatamente o plano; o orquestrador (a conversa principal, que
  delega com a ferramenta Agent) escreve os briefings, fala com a pessoa, mantém o arquivo de estado do filme e confere
  CORTE A CORTE a partir da EDL (3 quadros por corte). Portões: imagens-base, rascunhos 480p, 1080p, pós; nada gera sem
  o sim. Nunca aceitar o take que o executor aprovou sem conferir: executor aceita take com defeito claro e repete notas
  antigas.
- **Conversa com a pessoa**: visual e curta (quadro com o estado de cada plano, a imagem do resultado, no máximo uma
  pergunta), detalhe técnico em arquivo; defeitos primeiro; arquivos, não URLs; v1 à esquerda e v2 à direita; legenda em
  cada take; prompt inteiro num bloco copiável com os anexos antes; sem travessão. Antes de pedir a aprovação da 1080p,
  mostrar o rascunho como arquivo e perguntar qual rascunho aprovar (AskUserQuestion na conversa principal; rodando
  como subagente, devolver um bloco `APROVAÇÃO:` para quem chamou perguntar). Depois de aprovada a rodada, resolver
  travas sozinho e só chamar com o filme montado (interromper só por gasto acima do teto ou decisão criativa que mude o
  pedido). "Pode usar a 1ª" = 1ª opção da última pergunta feita; a palavra digitada vale mais que um clique rápido.
- **Guardar o trabalho fora da pasta temporária**: pasta temporária some e o filme tem de ser reconstruído.
- **Revisor independente com nota antes de entregar** em filme de vitrine; a pessoa não aceita entrega abaixo de 9,5.

## 9. Avatar e voz do perfil e de clientes

- **Perfil com avatar, sem gravar**: roteiro a ~2,5 palavras por segundo (20 s ≈ 50
  palavras), frases de 4 a 12 palavras, gancho nos 2 primeiros segundos, prova visual até 5 s, fecho "Comenta <PALAVRA>
  que eu te mando [coisa]"; voz GabeV2 e avatar ZIM01 fixos (IDs na ficha do cliente; nunca outra voz da
  biblioteca nem avatar de cliente); nunca dizer que é avatar, clone ou voz de IA; "você", nunca "tu"; base do avatar
  estendida com faixa escura desfocada para a legenda caber abaixo do queixo; gerar voz e avatar uma vez só.
- **Cliente com avatar** (detalhes na ficha do cliente): avatar homem por padrão; Seedance 2.5 no modo
  Edit (nunca "Multi referências"), 480p, áudio ligado; imagens na ordem frente, local, perfil, folha de identidade;
  pontas (gancho e CTA) com N + 0,1 s porque o Seedance devolve segundos inteiros e corta fala no fim; Seedance devolve
  24 fps (interpolar para 30 antes de extrair); escala de tempo medida em todo vídeo e sincronia labial por janelas, abaixo
  de ±15 ms depois do render; prompt validado vai inteiro e intocado (prompt maior que o limite do campo do MCP, ver
  `references/filmes-com-ia-prompts-e-qa.md` seção 1, só roda no app); números por extenso para a voz.
- **Prompt validado vai verbatim**: inteiro, com as grafias de quem validou; nunca acrescentar cláusula defensiva (ela
  quebra o resultado); única troca aceita: "the man" vira "the person". Guardar com data na ficha do cliente.

## 10. Pacote de terceiro `3-filme-com-ia` (se estiver instalado)

Pacote de skills de terceiro, de origem e licença não verificadas: uso interno, nunca publicar. Se estiver instalado,
ajuda nestes casos; sem ele, o método essencial já está nesta skill:

| Caso | Onde está o método sem o pacote |
|---|---|
| prompt de Seedance 2.0 e 2.5 numa espinha fixa de 16 blocos, com protocolos de diálogo e lipsync (2.0 = 9 referências e 15 s; 2.5 = 50 referências e 30 s) | `references/filmes-com-ia-prompts-e-qa.md`, seção 1 |
| roteiro em shotlist de produção com prompts por plano (ler o roteiro, pedir assets, confirmar o blocking, gerar) | seção 4 deste arquivo |
| storyboard em duas passadas (esboço a lápis para aprovar, quadro-âncora limpo para o modelo) | `.claude/skills/direcao-de-cena-ia/SKILL.md`, seção 1 |
| personagem que lê morto ou exagerado (objetivo da cena, motivo, objetivo, obstáculo, tática) | `.claude/skills/direcao-de-cena-ia/SKILL.md`, seção 3 |
| mapa de posições (quem está onde e olhando para onde; letras só no texto do prompt; 3 camadas contra o vazamento de estilo) | `.claude/skills/direcao-de-cena-ia/SKILL.md`, seção 2 |
| still, quadro-chave ou B-roll no Nano Banana 2 ou Pro (prompts em JSON) | `references/filmes-com-ia-prompts-e-qa.md`, seção 2 (Imagem) |
| imagem com muito texto ou layout denso (GPT Image), mais útil para capa e still | `references/filmes-com-ia-prompts-e-qa.md`, seção 2 (Imagem) |

Junto, quando o acervo estiver disponível, leia a bíblia de prompts do estúdio de geração
(`acervo/<pasta do estúdio>/zimPromptBible.parte-*.md`) e as notas de filme do estúdio (`acervo/<pasta do estúdio>/film/`).
