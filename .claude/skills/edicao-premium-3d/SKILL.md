---
name: edicao-premium-3d
description: "Edita vídeo vertical de uma pessoa falando em padrão premium 3D: shorts azuis com fundo expandido por IA, câmera virtual e telas e ícones 3D do Blender, ou showreel em que toda palavra vira visual, com câmera 3D, luz que muda e heróis de vidro e cromo. Use quando pedirem \"edição azul com Blender\", \"telas 3D azuis\", \"fundo expandido com jogo de câmera\", \"showreel\", \"toda palavra visual\", \"objetos de vidro atrás da cabeça\" ou mandarem takes verticais de alguém lendo roteiro para virar shorts premium. Não use para edit falando com recorte e letreiros (use `edit-falando`)."
---

# Edição premium 3D

A paleta, a tipografia, o logo e o símbolo vêm sempre da marca do cliente (logo e símbolo oficiais, nunca recriados). O que esta skill define é a técnica.

## Qual receita

| Pedido | Receita |
|---|---|
| Takes verticais de uma pessoa lendo roteiro, vários shorts; fundo expandido, câmera virtual, telas e ícones 3D azuis (modo estúdio) | `receitas/azul-com-telas-3d.md` |
| Vídeo vertical já polido pedindo motion "cinema", "toda palavra visual", anúncio ADS/FEED ou VSL (modo cinema) | `receitas/showreel-toda-palavra-visual.md` |

Regras de câmera, reenquadre e motion que valem para as duas: `references/regras/camera-reenquadre-motion.md` (parte das
regras de ouro em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`).

## Entrada

Vídeo vertical já polido (cortado, com cor e voz prontas). Se vier bruto, faça antes o estágio de polimento:
- **Decupagem**: melhor take de cada linha, fora falsos começos, tropeços e fala do diretor.
- **Corte só em silêncio real**, medido na forma de onda (skill `corte-pela-forma-de-onda`).
- **Voz**: respirações ~15 dB mais baixas, voz em ~-16 LUFS antes do mix.
- **Cor**: transformação de espaço de cor do log e mistura de LUTs aprovada nos prints, com contraste.
- Transcrição palavra a palavra com alinhamento forçado. Confira nomes próprios e termos da marca: nome errado quebra a legenda.

## Modo estúdio: fundo expandido e câmera virtual

- **Fundo expandido por cenário** (luz, roupa e lugar iguais), feito uma vez antes de qualquer roteiro: quadro com a pessoa numa tela maior com laterais neutras, IA de imagem estende o fundo com o centro idêntico, upscale e alinhamento fino com o vídeo. A câmera pode abrir e andar de lado sem mostrar borda. Uma sala serve vários vídeos gravados no mesmo lugar.
- **Não recorte a pessoa** quando o cabelo é difícil (cacheado, solto): use fundo expandido mais câmera.
- **Câmera virtual** alterna o enquadramento a cada corte (nenhum corte com o mesmo enquadramento dos dois lados: leve punch de ~1,15 no quadro EXATO do corte) e faz o **destaque**: desliza (~0,75 s, curva suave) até deixar metade do rosto na borda, com o bloco de texto do outro lado; nunca atravessa corte (volta um quadro antes).
- **Lettering linha a linha** no tempo da fala: termo-chave em caixa alta é a maior linha do lock-up (apoio até ~0,85 dela), na cor de destaque da marca (branca quando a roupa da pessoa não deixa o destaque ler); linha leve para ligações; alerta na cor de alerta no máximo uma vez por vídeo. Caixa de frase (maiúscula só no começo e no nome do produto). Pilha até ~760 px de largura; linha comprida vira duas equilibradas. Nome do produto nunca partido em duas linhas. Listas: um item por linha, entrando um a um.
- **Telas 3D** (1 ou 2 por vídeo): palavras 3D que caem numa mesa na cor da marca sob sombra de persiana, com linha pequena de apoio.
- **Ícones 3D animados** (casa, escudo, documento, coração, moeda, calendário, presente) encaixados no texto como uma palavra; o termo-chave não encolhe por causa dele.
- **B-roll** em tela cheia com texto em cima (acima se o rosto de alguém do B-roll ficaria coberto), fiel ao público da marca.
- Estrutura típica: gancho com lettering, 1 a 3 B-rolls, 1 tela 3D no meio, 1 destaque perto do fim, chamada final.

## Modo cinema: toda palavra vira visual

- **O fundo é sempre o vídeo original.** A luz do ambiente muda com a história por gradação a partir de placas geradas uma vez (placa limpa sem a pessoa, versão com luz clara fria do alto, versão escura com um ponto de luz na cor da marca), alinhadas por plano. Nunca troque o fundo inteiro por placa ou foto.
- **Câmera 3D virtual** sobre o vídeo: push, órbita, chicote com motion blur, troca de foco.
- **Cada frase ganha um "mundo"** ligado ao significado: tipografia editorial, herói 3D (vidro, cromo), interface do produto com profundidade, imagens reais da marca. Varie a técnica, não repita o mesmo truque em seguida. Toda palavra falada aparece ou é visualizada de outro jeito.
- **Heróis 3D**: até ~6 sequências curtas por vídeo, renderizadas em Blender com alfa; teste um quadro sobre cinza antes da sequência. **O herói nunca encosta no cabelo nem cobre a testa** (folga explícita medida pelo topo do cabelo em cada quadro; reduza o herói se não couber entre a legenda e a cabeça). Só encoste de propósito quando a fala pedir.
- **Recorte só onde precisa** (skill `recorte-de-pessoa`): a pessoa só é recortada nos quadros em que algo passa atrás dela, em resolução média (fica igual no 1080 final), borda seca, sem halo.
- **Legenda nunca sobre o herói** e nunca encostando na próxima.
- **Nada de cara de HTML**: nada de card chapado, chip ou mono pequeno; no máximo 2 momentos de interface por vídeo, sempre com profundidade.
- **Flash** até ~0,16 de intensidade e brilho nunca contornando a cabeça.
- Variantes de chamada final (anúncio com botão e cursor, feed com "comenta X") mudam só o fim; o corpo é o mesmo.
- Plano gerado por IA só em momentos curtos e só com a fala intacta.

## Som

- Voz intacta. Uma trilha diferente por vídeo, nunca repetida (registre), cinematográfica e emocional, com o drop alinhado à virada e o final da música chegando ao fim do vídeo (peça a edição da faixa ~15 s mais longa que o vídeo e corte no fim com fade curto sob o whoosh final). O gancho nunca fica sem música e a trilha não some antes da chamada final.
- Música e efeitos baixos; efeito só onde há evento visual: um clique por linha de texto (alternando três sons, forte nas linhas grandes), pop baixinho nos ícones (sem o clique de letra ao lado), swoosh e impactos nas telas 3D. Sem prato (soa címbalo).
- -14 LUFS em duas passadas (uma passada fica abaixo em vídeo curto), pico até -1,2 dBTP.

## Prints antes de renderizar

Um quadro por letreiro e por cena numa folha. Peça o ok antes do render: na conversa principal, mostre o caminho da folha e
pergunte com AskUserQuestion; rodando como subagente, pare e devolva um bloco `APROVAÇÃO:` com o caminho da folha para quem
te chamou perguntar à pessoa. O lettering quase sempre recebe nota.

## QA antes de mandar

O QA automático do fechamento não basta. Confira: texto da tela contra a fala; folhas do MP4 final em partes legíveis, lendo todas; nada na frente da boca ou do rosto (inclusive o rosto das pessoas do B-roll); nenhum jump cut com o mesmo enquadramento; sincronia da voz; trilha até o fim; -14 LUFS. Corrija, rerenderize só o que mudou e rode o QA de novo.

## Armadilhas

- Duas filas de render ao mesmo tempo corrompem os trechos: uma fila por vez.
- Troca instantânea de câmera é degrau (duração menor que um quadro); uma rampa de 1 ms cai entre quadros e pisca. Motion blur nunca amostra através de corte, punch ou troca seca. Punch de corte precisa do tempo exato do corte.
- Comentário no meio de uma linha de roteiro engole o resto da chamada: comentário sempre em linha própria.
- Mudar o tamanho de um ícone 3D cria um parâmetro novo e o Blender rerenderiza o ícone (cache por parâmetros).

## Arquivos desta skill

Os motores vêm sem os ativos pesados (fontes, SFX, exemplos aprovados, projetos de exemplo) e com dois arquivos partidos em
duas partes. Cada receita diz o que falta e como montar, na seção "O que não vem nesta skill".

### Regras e receitas

- `references/regras/camera-reenquadre-motion.md`: regras R43 a R62 (troca de câmera, jump cut, rosto inteiro, motion blur, animação de letra, 3D perto da pessoa, nada com cara de HTML).
- `receitas/azul-com-telas-3d.md`: receita do modo estúdio, do bruto à entrega (polimento, fundo expandido, roteiro no DSL, prints, render, QA, entrega).
- `receitas/showreel-toda-palavra-visual.md`: receita do modo cinema (preparação, placas de luz, storyboard em código, heróis Blender, recorte, mix, QA).

### Receita azul: referências

- `receitas/azul-com-telas-3d/references/estagio1-polidos.md`: estágio 1 (decupagem, corte por forma de onda, voz, cor S-Log3, render dos POLIDOS).
- `receitas/azul-com-telas-3d/references/camera-e-fundo-expandido.md`: placas de fundo expandido, câmera virtual, destaque, jump cut e rastreio do rosto.
- `receitas/azul-com-telas-3d/references/identidade-e-letreiros.md`: paleta, fontes, sintaxe do texto, tipologias, regras de encaixe, animação e B-roll com texto.
- `receitas/azul-com-telas-3d/references/telas-3d-blender.md`: tela azul 3D, ícones 3D, transição persiana, Blender headless e cache.
- `receitas/azul-com-telas-3d/references/broll.md`: escolha do B-roll para o público, busca no Pexels pelo navegador, troca de tela de aparelho.
- `receitas/azul-com-telas-3d/references/audio.md`: trilha pelo MCP da Epidemic, mix, níveis de cada efeito, master e cadeia de voz.
- `receitas/azul-com-telas-3d/references/qa-e-entrega.md`: os gates de QA com comando e critério, correção e entrega.
- `receitas/azul-com-telas-3d/references/estudo-ex1-ex2.md`: estudo quadro a quadro das duas referências de onde veio o estilo.
- `receitas/azul-com-telas-3d/versao-servidor-linux/SKILL-servidor.md`: como usar os arquivos do porte para Linux sem placa NVIDIA.

### Receita azul: motor (`receitas/azul-com-telas-3d/motor/`)

- `receitas/azul-com-telas-3d/motor/ident.py`: identidade visual (paleta, fontes e rasterização do texto em 1080×1920).
- `receitas/azul-com-telas-3d/motor/eng/base.py`: dados de cada short (vídeo polido, cortes, palavras no tempo do short) e leitor de quadros 4K exato.
- `receitas/azul-com-telas-3d/motor/eng/cam.py`: câmera virtual sobre a fonte 4K (zoom por cenário, aberto/fechado a cada corte, deriva, punches com motion blur).
- `receitas/azul-com-telas-3d/motor/eng/rosto.py`: rastreio do rosto com MediaPipe em todos os quadros, para proteger o rosto e centrar a câmera.
- `receitas/azul-com-telas-3d/motor/eng/dsl.parte-1.py` e `receitas/azul-com-telas-3d/motor/eng/dsl.parte-2.py`: as duas partes do `dsl.py`, a linguagem dos roteiros (`Diretor`: `F`, `broll`, `azul3d`, `icone`, `recorte`, `cta`, `suavizar_corte`).
- `receitas/azul-com-telas-3d/motor/eng/x.py`: letreiros (tipologias bloco, pilha e forte, encaixe e hierarquia), port do lettering da skill `edit-falando`.
- `receitas/azul-com-telas-3d/motor/eng/elems.py`: elementos animados (texto palavra a palavra, lock-ups, pops de ícone).
- `receitas/azul-com-telas-3d/motor/eng/cenas.py`: cenas de tela cheia (tela azul, papel com objeto, B-roll de stock, sequências do Blender).
- `receitas/azul-com-telas-3d/motor/eng/api.py`: atalhos dos roteiros (palavras com tempo, lock-ups, cenas, sons, chamada ao Blender, proteção do rosto).
- `receitas/azul-com-telas-3d/motor/eng/render.py`: render de um short (stills de teste ou `video.mp4` sem áudio).
- `receitas/azul-com-telas-3d/motor/eng/prints.py`: folha de prints antes do render (um quadro por letreiro e por cena; já roda o Blender e deixa o 3D no cache).
- `receitas/azul-com-telas-3d/motor/eng/mix.py`: mix do short (voz polida, trilha com ducking e final no fim do vídeo, efeitos por evento, master −14 LUFS).
- `receitas/azul-com-telas-3d/motor/eng/video_fila.sh`: fila de render do vídeo sem áudio, uma fila por vez.
- `receitas/azul-com-telas-3d/motor/eng/fecha.sh`: fecha cada short (mix, mux com o vídeo, QA de sincronia e piscadas, LUFS) e grava `proj/fecha.log`.
- `receitas/azul-com-telas-3d/motor/eng/fila.sh`: fila de render final antiga (render, QA e loudness por short); o fluxo atual usa `video_fila.sh` + `fecha.sh`.
- `receitas/azul-com-telas-3d/motor/eng/qa.py`: QA do render (sincronia da voz, quadros soltos de 1 a 4 quadros, duração) e validação a seco dos roteiros.
- `receitas/azul-com-telas-3d/motor/eng/textos_qa.py`: lista cada lock-up como o motor desenha e aponta caixa errada, palavra solta, produto partido, lista e área segura.
- `receitas/azul-com-telas-3d/motor/eng/textos_fala.py`: compara todo texto da tela com a transcrição (palavra que não foi falada, palavra pulada).
- `receitas/azul-com-telas-3d/motor/eng/folha_final.py`: folha do MP4 final nos mesmos instantes dos prints, sem renderizar.
- `receitas/azul-com-telas-3d/motor/eng/folha_partes.py`: corta a folha final em partes 3×2 legíveis em resolução cheia.
- `receitas/azul-com-telas-3d/motor/eng/folha_extra.py`: folha com cada lock-up de B-roll completo e cada tela 3D com as letras assentadas.
- `receitas/azul-com-telas-3d/motor/eng/audio_qa.py`: QA de áudio do arquivo final (LUFS, true peak, clipping, clique no início, fade no fim, buraco de trilha, efeitos fora do vídeo).
- `receitas/azul-com-telas-3d/motor/eng/trilha_vs_voz.py`: mede o pico de 3 s da trilha contra a voz e acusa short que passa da régua em mais de 3 dB.
- `receitas/azul-com-telas-3d/motor/eng/jump_cuts.py`: acha cortes com o mesmo enquadramento dos dois lados (jump cut sem punch).
- `receitas/azul-com-telas-3d/motor/eng/entregar.py`: copia a última versão de cada short para `FINAL/<tema>/` e escreve o `LEIA-ME.md`.
- `receitas/azul-com-telas-3d/motor/eng/roto.py`: rotoscopia com SAM 2.1 em modo vídeo numa janela de quadros (não usada no padrão, que não recorta a pessoa).
- `receitas/azul-com-telas-3d/motor/eng/roto2.py`: rotoscopia "combo" RVM + SAM 2.1 para recorte no canto (não usada no padrão).
- `receitas/azul-com-telas-3d/motor/eng/roto3.py`: rotoscopia com foco no cabelo, só RVM na zona da cabeça (não usada no padrão).
- `receitas/azul-com-telas-3d/motor/eng/roto_combo_ref.py`: referência do recorte "combo" RVM + SAM 2.1 da pessoa inteira.
- `receitas/azul-com-telas-3d/motor/blender/lib3d.py`: biblioteca 3D que roda dentro do Blender (plástico com verniz nas cores da identidade, luz, Cycles na GPU: OptiX na NVIDIA, Metal no Mac).
- `receitas/azul-com-telas-3d/motor/blender/tela_azul3d.py`: tela azul 3D (letras que despencam na mesa sob sombra de persiana).
- `receitas/azul-com-telas-3d/motor/blender/icone3d.py`: ícones 3D animados (casa, escudo, documento, alianças, coração, moeda, calendário, presente, cruz).
- `receitas/azul-com-telas-3d/motor/blender/persiana_trans.py`: transição 3D persiana entre duas sequências de quadros.
- `receitas/azul-com-telas-3d/motor/extras/tela_fone.py`: troca a tela de um aparelho no próprio clipe de B-roll (rastreio dos cantos + interface multiplicada pelo branco original).
- `receitas/azul-com-telas-3d/motor/extras/baixar_trilhas_cinema.py`: modelo para baixar as trilhas editadas da Epidemic por short e atualizar o catálogo.
- `receitas/azul-com-telas-3d/motor/roteiros_exemplo/r01.py`, `r04.py`, `r08.py`, `r09.py`, `r13.py`, `r14.py`, `r16.py`: roteiros reais de shorts no DSL, para copiar o jeito.

### Receita azul: estágio 1 (`receitas/azul-com-telas-3d/motor/estagio1/`)

- `receitas/azul-com-telas-3d/motor/estagio1/spec_exemplo.py`: modelo do `spec.py` (temas, cenários, idioma, decupagem de cada short em faixas de palavras).
- `receitas/azul-com-telas-3d/motor/estagio1/transcribe_all.py`: transcreve todos os clipes com o ElevenLabs Scribe.
- `receitas/azul-com-telas-3d/motor/estagio1/wordlist.py`: lista de palavras com índice, início e fim por clipe (base da decupagem).
- `receitas/azul-com-telas-3d/motor/estagio1/readable.py`: transcrição legível, uma linha por frase.
- `receitas/azul-com-telas-3d/motor/estagio1/audio_tools.py`: envelope de energia do áudio usado pelo corte e pelo QA.
- `receitas/azul-com-telas-3d/motor/estagio1/cut.py`: motor de corte; toda borda cai em silêncio real medido na forma de onda e gera o `edl.json`.
- `receitas/azul-com-telas-3d/motor/estagio1/gaps.py`: mede as pausas reais entre palavras por pontuação (para calibrar as pausas do corte).
- `receitas/azul-com-telas-3d/motor/estagio1/build_audio.py`: monta a voz de cada short amostra-exata com o vídeo (fades, respirações −15 dB, −16 LUFS).
- `receitas/azul-com-telas-3d/motor/estagio1/presets_voz.py`: presets de voz de estúdio aplicados sobre a voz limpa (o padrão é `3_Locutor_radio`).
- `receitas/azul-com-telas-3d/motor/estagio1/render.py`: render dos POLIDOS (segmentos quadro-exatos com o look assado, concat e voz).
- `receitas/azul-com-telas-3d/motor/estagio1/finalize.py`: grava as tags de cor BT.709 e confere cada arquivo polido.
- `receitas/azul-com-telas-3d/motor/estagio1/verify.py`: retranscreve cada short e compara com as palavras que deveriam estar.
- `receitas/azul-com-telas-3d/motor/estagio1/qa_cuts.py`: energia em toda borda de corte e espectrogramas dos cortes apertados.
- `receitas/azul-com-telas-3d/motor/estagio1/qa_frames.py`: folha com o último quadro antes e o primeiro depois de cada corte.
- `receitas/azul-com-telas-3d/motor/estagio1/make_docs.py`: escreve o `LEIA-ME.md` e o `CUTLIST.md` da pasta POLIDOS.
- `receitas/azul-com-telas-3d/motor/estagio1/crops.py`: recortes ampliados de um quadro em log para inspeção.
- `receitas/azul-com-telas-3d/motor/estagio1/squeeze_face.py`: mede proporções do rosto (pontos do MediaPipe) para conferir se a imagem está achatada.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/common.py`: base da cor (curva S-Log3, convenção de código, leitura dos quadros).
- `receitas/azul-com-telas-3d/motor/estagio1/grade/look.py`: monta o look (exposição, CST S-Log3 → 709, mistura de LUTs como nós do Resolve).
- `receitas/azul-com-telas-3d/motor/estagio1/grade/measure.py`: nível e cor do rosto depois do CST, quadro a quadro.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/measure2.py`: exposição por cenário para o rosto chegar ao alvo e referências neutras.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/grid.py`: quadro convertido com grade sobreposta, para medir posições.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/prints.py`: prints da conversão (LOG, CST, corrigido) e das opções de look para aprovação.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/prints_c.py`: prints da opção escolhida com contraste de 0 a 30%.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/crops100.py`: recortes do rosto a 100% das opções de cor, por cenário.
- `receitas/azul-com-telas-3d/motor/estagio1/grade/bake.py`: assa o look aprovado num `.cube` por cenário e confere contra o look em Python.

### Receita azul: porte Linux (`receitas/azul-com-telas-3d/versao-servidor-linux/motor/`)

- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/blender/lib3d.py`: Cycles na CPU com denoiser OpenImageDenoise.
- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/api.py`: caminhos portáveis, Blender por `AZUL_BLENDER` e Python do recorte por `AZUL_ROTO_PY`.
- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/cam.py`: zoom base também para o cenário `estudio`.
- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/render.py`: encode em libx264 crf 14 no lugar do NVENC.
- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/mix.py`: mix com o caminho da skill sem barra invertida.
- `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/fecha.sh`, `fila.sh`, `video_fila.sh`: as mesmas filas, com o Python por `AZUL_PY` (padrão `python3`).

### Receita showreel: referências

- `receitas/showreel-toda-palavra-visual/references/instalacao.md`: instalação numa máquina nova (programas, área de trabalho, Python da GPU, chaves).
- `receitas/showreel-toda-palavra-visual/references/placas-e-luz.md`: placas do quarto em 3 luzes, alinhamento, câmera 3D, planos de IA e LOG.
- `receitas/showreel-toda-palavra-visual/references/estilo-e-regras.md`: o que fazer (mundos por frase, composição, tipografia, marca, CTA).
- `receitas/showreel-toda-palavra-visual/references/motor-api.md`: como fazer (comandos, esqueleto do `scenes.js`, camadas, câmera, texto, heróis, armadilhas).
- `receitas/showreel-toda-palavra-visual/references/blender.md`: heróis 3D (orçamento, biblioteca `comum.py`, cenas prontas, encaixe no motor).
- `receitas/showreel-toda-palavra-visual/references/audio.md`: trilha alinhada ao drop, biblioteca de SFX, mix e voz "afinando".
- `receitas/showreel-toda-palavra-visual/references/qa-e-entrega.md`: QA técnico, folhas, zoom nos heróis, entrega e regras da fila.
- `receitas/showreel-toda-palavra-visual/references/brief-agente.md`: modelo de pedido para delegar o storyboard de um vídeo a um subagente.
- `receitas/showreel-toda-palavra-visual/references/marca.md`: o que trocar para usar o estilo com outra marca.

### Receita showreel: motor, Blender e scripts

- `receitas/showreel-toda-palavra-visual/motor/core.parte-1.js` e `receitas/showreel-toda-palavra-visual/motor/core.parte-2.js`: as duas partes do `core.js` (composição three.js em camadas, câmera 3D, recorte, motion blur, bloom, animação das letras).
- `receitas/showreel-toda-palavra-visual/motor/kit.js`: paleta, estilos de texto, `Phrase` (legenda palavra a palavra), vidro 3D e marca.
- `receitas/showreel-toda-palavra-visual/motor/run.mjs`: servidor local + Chromium na GPU + FFmpeg (stills, cues, mapa de recorte, vídeo).
- `receitas/showreel-toda-palavra-visual/blender/comum.py`: base das cenas Blender (setup Cycles, luzes-faixa, cromo, vidro, texto 3D, `simbolo_vidro()`).
- `receitas/showreel-toda-palavra-visual/blender/b3d.sh`: roda uma cena Blender com trava (um render Blender por vez na GPU).
- `receitas/showreel-toda-palavra-visual/blender/simbolo_kit.py`: símbolo oficial em vidro (6 pílulas, núcleo azul) que chega, acende no drop e gira.
- `receitas/showreel-toda-palavra-visual/blender/palavra3d.py`: palavra ou número 3D em cromo ou vidro que entra girando e assenta.
- `receitas/showreel-toda-palavra-visual/blender/cta_botao.py`: botão de vidro em cápsula com seta para o CTA de anúncio.
- `receitas/showreel-toda-palavra-visual/blender/cenas_exemplo/`: cenas escritas para frases específicas (`C001_dez.py`, `C001_regras.py`, `C002_anos.py`, `C004_24h.py`, `C005_pelicula.py`, `C006_ampulheta.py`, `C007_bussola.py`, `C007_teclas.py`, `C017_iris.py`, `C017_odometro.py`) e `filme_tex.py` (textura de película com quadros reais do vídeo).
- `receitas/showreel-toda-palavra-visual/scripts/sr.py`: caminhos e ferramentas da máquina; todos os scripts importam daqui.
- `receitas/showreel-toda-palavra-visual/scripts/instalar.sh`: monta a área de trabalho a partir da skill e instala o motor.
- `receitas/showreel-toda-palavra-visual/scripts/novo_projeto.sh`: cria um projeto a partir de um vídeo já polido (roda o `prep.py` e copia as utilidades do modelo).
- `receitas/showreel-toda-palavra-visual/scripts/prep.py`: preparação por etapas (quadros, áudio, palavras, cortes, rosto, recorte, cabelo, envelope, config).
- `receitas/showreel-toda-palavra-visual/scripts/alinhar_placa.py`: alinha cada plano à placa limpa usando só o fundo e grava o `placa.json`.
- `receitas/showreel-toda-palavra-visual/scripts/bbox_seq.py`: caixa do conteúdo de cada quadro de uma sequência Blender (`bbox.json` para o encaixe automático).
- `receitas/showreel-toda-palavra-visual/scripts/roto_hd.py`: recorte SAM 2.1 + RVM em resolução média só nos quadros que precisam.
- `receitas/showreel-toda-palavra-visual/scripts/roto_person.py`: recorte "combo" RVM + SAM 2.1 da pessoa (usado pelo `roto_hd.py`).
- `receitas/showreel-toda-palavra-visual/scripts/log_sintetico.py`: gera quadros LOG sintéticos com um LUT cor → LOG ajustado nos pares reais.
- `receitas/showreel-toda-palavra-visual/scripts/trilha.py`: alinha um drop da trilha ao `MUSIC.drop` do storyboard.
- `receitas/showreel-toda-palavra-visual/scripts/mix.py`: mix da voz polida, da trilha alinhada com ducking e dos SFX das cues.
- `receitas/showreel-toda-palavra-visual/scripts/fazer.sh`: fechamento de um vídeo (trilha, cues, mix, render, mux, folhas de QA).
- `receitas/showreel-toda-palavra-visual/scripts/fila.sh`: fila de fechamento, um render por vez.
- `receitas/showreel-toda-palavra-visual/scripts/qa_video.sh`: QA de um vídeo pronto (técnico, folha do recorte, zoom nos instantes dados).
- `receitas/showreel-toda-palavra-visual/scripts/folha.py`: folhas 6×2 dos stills com o tempo de cada quadro.
- `receitas/showreel-toda-palavra-visual/scripts/folha_video.py`: folhas do MP4 final, 12 quadros por folha.
- `receitas/showreel-toda-palavra-visual/scripts/baixar_trilhas.py`: baixa trilhas da Epidemic por id (precisa de `EPIDEMIC_API_KEY`).
- `receitas/showreel-toda-palavra-visual/scripts/es_mcp.py`: cliente mínimo do MCP da Epidemic Sound, usado pelo `baixar_trilhas.py`.
