---
name: tela-dividida
description: Edita vídeo vertical 1080x1920 em tela dividida premium, com a pessoa ou o avatar falando embaixo, motion gráfico em cima que mostra o assunto de cada frase, cabeça recortada atravessando a emenda, legenda palavra por palavra e estilo sorteado para cada vídeo sair diferente. Use quando pedirem "faz um vídeo de tela dividida", "vídeo diário do perfil com o avatar", "avatar embaixo e motion em cima", "faz um de 20 segundos do perfil" ou mandarem um vídeo do HeyGen com roteiro. Não use para a capa do react em tela dividida (use `capa-react-tela-dividida`).
---

# Tela dividida premium

Vídeo 1080x1920. Embaixo, a pessoa falando, quadro a quadro, a 1,0x, sem faixa preta do lado. Em cima, motion gráfico que **mostra** o assunto de cada frase. A cabeça recortada atravessa a linha da emenda e tudo de cima passa por trás dela. A legenda entra palavra por palavra, sem caixa, com a palavra falada na cor de destaque da marca. Opcional: moldura de gravação no topo (perfil, tempo com REC, cantoneiras, nome da seção), só se a marca quiser mostrar o perfil.

## Regras que não se negociam

1. **Em cima é gráfico, não a frase.** A legenda já carrega a fala; nunca repita a frase em cima. Em cima só número, rótulo curto de 1 a 3 palavras em mono, interface refeita, ícone, retrato, gráfico, e uma palavra de impacto rara.
2. **Cada vídeo com outra cara.** Perfil que posta todo dia não pode ter a mesma cara todo dia: sorteie (ou escolha conscientemente) estilo, fio condutor e transição sem repetir os últimos três vídeos, variante de cada tipo de cena diferente da última vez, trilha fora das últimas dez. Registre cada vídeo no histórico do sorteio.
3. **Gramática de motion**: troca na batida, cor chapada, física (passa do ponto e volta, amassa e estica), motion blur forte, um fio condutor que nasce de trás da cabeça e costura as cenas, nada aparece do nada, interface refeita em componentes (nunca print cru).
4. **Paleta e tipografia só da skill de marca**, em poucos estilos fechados. Cor sempre por papel (escuro, claro, acento, secundária, tinta) e fonte por função (número, título, interface, mono): é isso que deixa o mesmo código sair em qualquer estilo. Nunca degradê com brilho, vidro nem tipografia "de IA".
5. **Legenda abaixo do queixo**, na faixa entre y ~1340 e ~1480 (abaixo disso a interface do Reels cobre), também na tela cheia; nunca sobre rosto, testa ou cabelo; sem caixa, 1 a 3 palavras por vez. A altura sai do rosto medido em cada plano.
6. **Painel troca a cada ~1,8 s.** Cena de mais de ~3 s leva troca de cor na batida ou um segundo bloco.
7. **A cabeça atravessa a emenda**: só cabeça e pescoço (ombro, encosto e fundo ao lado do rosto nunca sobem), com fade até ~50 px abaixo e sem contorno, salvo pedido.
8. **Recorte limpo**: sobre fundo claro qualquer halo aparece. Microfone de mesa entra no recorte.

## Enquadramento

Regras duras primeiro: a cabeça sobe no máximo ~300 px acima da emenda (alvo ~160) e os olhos ficam pelo menos 80 px abaixo dela. Depois o tamanho do rosto (~360 a 420 px de altura). Por último a altura da legenda dentro da faixa. Gravação em pé colada no rosto: a gravação diminui e as laterais recebem a borda da própria gravação esticada, desfocada e escurecida; avise que o melhor é gravar a um braço de distância. Se nem assim as regras duras cabem, pare e explique.

## Fluxo

1. **Cortar o bruto** (skill `corte-pela-forma-de-onda`): tira pausas acima de ~0,35 s e falso começo (frase que começa igual à seguinte fica só a segunda). Confira o fim (frase cortada, "é isso", tosse).
2. **Projeto**: normaliza fps e áudio, acha o rosto, enquadra a pessoa na metade de baixo, decide a altura da legenda e grava a fala palavra por palavra. Comece o recorte da cabeça logo em seguida, em segundo plano.
3. **Plano de cenas pelo sentido**: quebre a fala em trechos de 3 a 6 s e classifique cada um: `numero`, `comparacao`, `processo`, `ferramenta`, `pessoa`, `abstrato`, `atencao` e `fecho` (chamada para comentar). Cada tipo tem variantes (retrato em meio-tom, equalizador, cartões virando, interface com cursor, grade em onda, esteira, editor de curvas, camadas 3D, implosão). Marque 2 ou 3 cenas fortes como tela cheia (número do gancho, nome, prova). Tempos presos à palavra: entrada 1 a 2 quadros antes da sílaba. Janelas rápidas (trocas de cena, pulos do fio, contadores) ganham mais subquadros de motion blur.
4. **Trilha**: instrumental, nunca entre as últimas usadas, editada para a duração exata; meça a batida, porque o roteiro visual anda nela. Sem trilha o vídeo sai com voz e efeitos.
5. **Recorte**: leve (rápido, borda mais macia) ou o padrão da casa, skill `recorte-de-pessoa` (SAM 2.1 Tiny + MatAnyone 2: fios de cabelo finos, na máquina local pelo `recorte_local.py`, um plano por vez; confira a licença lá antes de trabalho pago). Nos trechos sem rosto o recorte some em rampa e a emenda fica reta só ali.
6. **Revisar por quadros antes do render**, com o recorte pronto (sem ele os stills não mostram a cabeça atravessando): uma folha com um quadro a cada ~0,6 a 1,4 s e as linhas da faixa da legenda desenhadas. Mostre a folha à pessoa e espere o ok (AskUserQuestion na conversa principal; como subagente, bloco `APROVAÇÃO:` com o caminho completo da folha).
7. **Som**: cada bloco anota os seus efeitos (pop, clique, tique do contador, impacto, whoosh na troca de cena, estalo na troca de cor), sempre de arquivo real, nunca sintetizado por código; trilha audível, ~10 dB abaixo da voz (a -20 dB ela some). Final -14 LUFS.
8. **Render** e **conferência**: contagem de quadros, áudio do mesmo tamanho do vídeo, folha do arquivo final, detalhe a 200% da borda do cabelo e da legenda.

## Com avatar

O avatar fica a 1,0x, nunca esticado ou com quadro repetido; 25 fps se a fonte for 25. Avatar e voz do avatar seguem a skill de marca (quem escolhe o avatar é a pessoa responsável). A voz vem gerada antes e é enviada ao avatar: a voz embutida do avatar em outro idioma sai sem o timbre da pessoa.

## Lista de conferência

- Nada em cima repete a fala.
- O fio nasce e mergulha atrás da cabeça a cada troca; nada surge do nada.
- Contraste: nada claro sobre o campo claro, nada escuro sobre o escuro.
- Legenda legível em todo quadro, abaixo do queixo e dentro da faixa.
- Pessoa sem faixa preta; topo do cabelo bem acima da emenda, olhos abaixo dela; nenhuma linha atravessando o rosto, sem brilho vazando na emenda.
- Borda da cabeça sem halo nem pedaço do fundo antigo; sem cadeira ou capuz colado; microfone inteiro.
- Número na tela igual ao número falado.
- Ícones 3D com alfa (PNG), nunca JPG com modo de mesclagem.
- Último quadro: a fala termina antes do fim do vídeo.

## Arquivos desta skill

A receita com os comandos é `receitas/tela-dividida-premium.md`. As pastas `assets/` e `exemplos/` da receita não vêm
com a skill: veja `receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md` antes do primeiro vídeo.

- `receitas/tela-dividida-premium.md`: o fluxo com os comandos de cada etapa e a lista de conferência.
- `receitas/tela-dividida-premium/LEIA-ME.md`: o que tem na pasta da receita e como preparar uma máquina.
- `receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md`: o que não veio (estilos, modelo de cena, SFX, ícones, fontes,
  exemplo) e o que fazer.
- `receitas/tela-dividida-premium/references/padrao-motion.md`: as 5 referências de motion medidas e a gramática.
- `receitas/tela-dividida-premium/references/biblioteca-cenas.md`: tipo de frase, variantes de cena e como desenhar.
- `receitas/tela-dividida-premium/references/recorte.md`: recorte da cabeça com SAM 2, microfone, fundo claro.
- `receitas/tela-dividida-premium/references/audio.md`: trilha pelo MCP da Epidemic, batida, níveis e eventos de SFX.
- `receitas/tela-dividida-premium/references/heygen.md`: gerar o avatar pelo MCP do HeyGen.
- `receitas/tela-dividida-premium/references/armadilhas.md`: sintomas, causas e consertos.
- `receitas/tela-dividida-premium/references/instalacao.md`: dependências no Mac e no Windows.
- `receitas/tela-dividida-premium/scripts/novo_projeto.py`: cria o projeto (quadros, palavras, voz, rosto, modelo de
  cena).
- `receitas/tela-dividida-premium/scripts/sortear_estilo.py`: sorteia estilo, fio, transição e variantes sem repetir e
  registra a trilha.
- `receitas/tela-dividida-premium/scripts/roto.py` e `receitas/tela-dividida-premium/scripts/refinar_recorte.py`: recorte da cabeça com SAM 2.1 e refino da
  borda.
- `receitas/tela-dividida-premium/scripts/render.mjs`: o Playwright fotografa cada subquadro e o FFmpeg junta (também
  stills).
- `receitas/tela-dividida-premium/scripts/renderizar.py`: render final em pedaços paralelos, contagem de quadros, grão e áudio.
- `receitas/tela-dividida-premium/scripts/mix.py`: mixagem de voz, trilha e SFX a partir de `dados/sfx.json`.
- `receitas/tela-dividida-premium/scripts/verificar.py`: confere se a máquina tem tudo.
