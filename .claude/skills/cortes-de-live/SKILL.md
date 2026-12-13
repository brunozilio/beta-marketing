---
name: cortes-de-live
description: "Transforma live, podcast, aula ou entrevista longa em shorts verticais premium (3 campeões por padrão): escolhe os momentos pela transcrição, monta gancho, pausa e conteúdo, crava as emendas na forma de onda e finaliza com lettering, mundos alternados, cenas, trilha e QA, aprovando cada etapa. Use quando pedirem \"tira cortes dessa live\", \"faz shorts desse podcast\", \"os 3 shorts campeões\", \"cola o link e me dá os cortes\", \"corta esse episódio pro Reels\". Não use para edit falando ou podcast multicâmera inteiro (use `edit-falando`) nem para depoimento no DaVinci (use `depoimento-em-shorts`)."
---

# Cortes de live e podcast em shorts premium

## Portões (pare em cada um e mostre)

Quem pediu valida por etapa: na conversa principal, pergunte com AskUserQuestion; rodando como subagente, pare e devolva um bloco `APROVAÇÃO:` com o que precisa de ok, para quem chamou perguntar. Só emende tudo numa rodada quando a pessoa pedir ("vai até o fim").

1. **Momentos**: a tabela dos cortes escolhidos.
2. **Bases**: os trechos cortados, 16:9, sem edição, para assistir.
3. **Primeiro corte editado completo**. Só depois de "aprovado, faz os outros nesse padrão" seguem os demais.
4. **Entrega**: todos com QA completo.

## Modo rápido ("cola o link, recebe os cortes")

Só quando a pessoa pede velocidade ("só quero os cortes", "rápido", "manda tudo de uma vez") ou quando o vídeo é dela
mesma e ela já aprovou cortes seus antes. Os quatro portões viram um só, a entrega, e a qualidade mínima não muda.

1. **Texto com tempo sem transcrever**, quando der: vídeo do YouTube com legenda feita pelo próprio canal (não a
   automática) já é a transcrição. Sem ela, transcreva só o áudio, como na ordem normal.
2. **Nota de 0 a 10 para cada momento candidato**, pela fala: gancho nos primeiros 3 s, raciocínio que fecha, entende
   sozinho sem o resto do vídeo, e emoção (surpresa, opinião forte, número que choca). Corte com nota abaixo de 6 não
   entra, mesmo que falte para o número pedido.
3. **Vertical e legenda no padrão da casa** em todos de uma vez: reenquadre no rosto de quem fala, legenda queimada no
   estilo da marca, som nivelado.
4. **Entrega em lote**: a tabela (nome, gancho, nota, duração) e os arquivos. Antes de entregar, confira em cada um:
   nenhum termina no meio de frase, a legenda bate com a fala, o som não estoura, o rosto não sai do quadro.

Se a pessoa não gostar de um corte, refaça aquele com os portões normais.

## A ordem é fixa

Transcrição com tempo por palavra, depois seleção (só texto), depois corte (só aqui o bruto é aberto), depois vertical e acabamento. Nunca comece analisando o vídeo bruto.

- **Baixar**: só o áudio primeiro (leve), transcreva, escolha pela fala, e só então baixe os trechos escolhidos em 1080p com ~3 s de folga em cada ponta. Live ainda no ar: espere terminar. Serviço de vídeo que bloqueia download automatizado: não procure contorno; peça o arquivo da live no Drive.
- **Não leia a transcrição palavra por palavra inteira no contexto** de uma live longa: ela não cabe e não ajuda a escolher. Leia frases com tempo e as pausas; tempo por palavra é para os scripts, e leitura longa vai para um subagente em contexto próprio.

## Escolher os cortes (portão 1)

- **Estrutura**: GANCHO forte (até ~10 s, a frase mais chocante ou curiosa daquele assunto, pode vir de depois na live), **pausa de ~1,7 s** (o falante calado, ruído de sala real), CONTEÚDO que entrega o gancho. Total ideal de 75 a 90 s, nunca acima de ~100 s.
- **Tem que concluir o raciocínio.** Leia a transcrição além do último trecho escolhido e estenda até o fecho real. O corte termina quando ele fecha a ideia, nunca numa muleta ("certo?", "right?"). Se o fecho natural for o próprio gancho, repita-o no fim (loop).
- Pode reordenar e pular trechos; cada pedaço precisa soar contínuo.
- Melhor gancho, melhor história e melhor construção para viralizar. O número de cortes pedido é teto, não meta.
- Mostre a tabela: nome, gancho (citação), resumo, duração estimada, por que vira.

## Cravar as emendas (portão 2)

Siga a skill `corte-pela-forma-de-onda`: retranscreva as janelas escolhidas sem filtro de voz, proponha as bordas, olhe cada borda de risco em imagem (forma de onda, envelope, espectrograma), corrija com entrada ou saída fixa ou com remoção, monte as bases no quadro e na amostra exatos e retranscreva início e fim de cada base sem dica de vocabulário. Tire "right?", tropeço e palavra comida antes de mandar as bases.

## Vertical e acabamento (portão 3)

- **Reenquadramento**: ache o centro do rosto num quadro de referência; nada de faixa ou logo da live na borda; rosto sempre inteiro com folga em cima. Círculo ou cartão com o falante mostra o rosto inteiro, nunca só os olhos.
- **Lettering por frase**, colado nas palavras: lock-up com a **palavra de SENTIDO** em destaque (não a mais longa), largura fechada, entrelinha justa. Frases curtas entram letra por letra. Nenhuma palavra curta sozinha na linha; cada letreiro legível por pelo menos ~0,6 s.
- **Palavra grande acima da cabeça** nos momentos fortes: inteira, sem passar por trás com semitransparência, com espaço real entre o topo da cabeça e a base das letras (a câmera recua para criar esse espaço), terminando de ser escrita antes de sair. Nenhuma letra passa pela boca ou pelos olhos.
- **Mundos alternados** a cada ~3 a 7 s, trocados com chicote de câmera: claro (mesa off-white com sombra de folhagem), escuro (spot) e a cor principal da marca. Paleta da skill de marca.
- **Cena ligada ao sentido de cada ideia**: papel na mesa com marca-texto na fala, objeto 3D recortado que cai com quique e sombra de contato, odômetro, anel ou gráfico para número, contraste de palavras, capa da pausa (kicker pequeno, linha em serifa, palavra grande em itálico, centralizada, sem foto do falante e nunca congelada seca), nome e cargo nos primeiros segundos do conteúdo.
- **Nada com cara de HTML**: sem caixa, card de interface, pílula, chip, borda fina, fonte de sistema ou animação linear. Elementos são objetos físicos (papel com textura e sombra, objeto 3D, tipografia grande) com motion blur real e easing fino. Objetos sempre recortados; nunca imagem com fundo branco nem PNG com brilho varrendo.
- Corte seco, aproximação lenta, sem chicote no rosto.
- **O que vale para um corte vale para os outros**: corrigiu num, aplique em todos antes de entregar.

## Som

Uma trilha diferente por corte, cinematográfica e casada com a curva emocional do tema (tom sério e envolvente, nunca genérica), instrumental, com uma batida forte alinhada ao fim da pausa (o "drop" quando o conteúdo começa), sem cair no gancho nem antes do fim. Whoosh no chicote, impacto nas palavras grandes, pop no marca-texto, som do material no pouso de cada objeto, cliques de lettering baixos. Níveis de partida e ajuste na skill `som-do-video`. Ajuste de volume não renderiza a imagem de novo.

## Entrega (portão 4)

- 1080x1920, H.264, AAC, -14 LUFS, pico até -1 dBTP.
- QA completo: texto da tela contra a fala, folha de quadros lida, áudio retranscrito no início, nas emendas e no fim, trilha presente desde o começo até o fim, nenhum quadro preto.
- Nomes de arquivo no idioma que a marca pede.
- Revisão e entrega pela skill `versoes-e-entrega`.

## Notas do cliente depois da entrega

Para corrigir uma base que já tem roteiro (tirar muleta, tropeço, palavra comida): guarde o corte usado, ajuste as bordas, refaça a base e remapeie o roteiro antigo para os tempos novos (letreiros, mundos, cenas, sons e o offset da trilha) em vez de reescrever. Versão nova com sufixo, QA das notas uma a uma (espectrograma de cada ponto citado) e resposta ponto a ponto; só diga que tudo está corrigido depois de provar cada ponto.

## Arquivos desta skill

- `receitas/cortes-de-live-premium.md`: a receita completa com o motor próprio: ambiente, os 4 portões, passos 0 a 9 com os comandos, regras do motor, notas do cliente e entrega.
- `receitas/cortes-de-live-premium/references/escolha-dos-cortes.md`: como achar os 3 campeões, estrutura gancho, pausa e conteúdo, fecho obrigatório, tabela para a pessoa.
- `receitas/cortes-de-live-premium/references/corte-no-waveform.md`: algoritmo do `cortar.py`, ferramentas para olhar as bordas e checklist das notas do cliente.
- `receitas/cortes-de-live-premium/references/motor-v4.md`: formato do roteiro do motor, mundos, modos de vídeo, catálogo de cenas, tipografia e assets.
- `receitas/cortes-de-live-premium/references/audio-e-entrega.md`: trilha, SFX, mix, QA completo e entrega com Drive.
- `receitas/cortes-de-live-premium/motor/novo_projeto.py`: cria a pasta do projeto e copia o motor.
- `receitas/cortes-de-live-premium/motor/corte/`: transcrição da live (`transcrever_live.py`), retranscrição das janelas (`retranscrever.py`), corte no waveform (`cortar.py`, `wav.py`), bordas de risco (`risco.py`, `qa_lista.py`, `qa_bordas.py`), bases 16:9 (`render_bases.py`), conferência das emendas (`conferir_emendas.py`), palavras das bases (`palavras_base.py`) e o carregador do Whisper na GPU (`_gpu_whisper.py`).
- `receitas/cortes-de-live-premium/motor/ed/`: motor de edição: `build.py` (roteiro para spec), `engine.parte-1.js` e `engine.parte-2.js` (o desenho em canvas), `render.mjs` (stills e vídeo no Chromium), `extrair_plates.py`, `recortar_assets.py`, `mix.py`, `remap.py` (remapeia o roteiro quando a base muda) e `finalizar.py`.
- `references/regras/corte-e-ritmo.md`: regras R01 a R19 (corte pela forma de onda, respiro, gancho, fecho, ritmo).
