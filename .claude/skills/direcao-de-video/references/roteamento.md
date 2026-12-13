# Roteamento: qual skill para cada pedido

Decida por três perguntas: o que chegou (material), o que pediram (formato, estilo, referência) e para quem (cliente e a
ficha dele: skill de marca, memória do Claude Code ou `CLAUDE.md` do projeto). Em TODO pedido de vídeo valem também o
método (`direcao-de-video` + `versoes-e-entrega`), o render na máquina local (`render-local`) e o aprendizado depois de cada
revisão (`melhoria-continua-edicao`). A ficha do cliente vence esta tabela quando fixa formato ou receita.

## 1. Tabela principal

| Pedido (frases-gatilho) | Skill | Entrada | Saída | Clientes típicos |
|---|---|---|---|---|
| "cortes da live", "tira shorts desse podcast", "3 shorts campeões", "igual aos cortes da agência", link de live pedindo shorts | `cortes-de-live` | live ou podcast 16:9 (YouTube ou mp4) | 3 shorts 9:16 1080×1920, 30 fps, 75 a 90 s, −14 LUFS, nomes em inglês | clientes de live e podcast. Jack: sem pausa depois do gancho (C01) |
| "cortes do Jack", cortes da live do Jack no padrão aprovado | `cortes-de-live` + skill de marca do cliente | live do Jack | cortes 9:16 com palavra inteira acima da cabeça e 3D do Blender, −14, pico −1 | Jack |
| live semanal do Jack (o link chega na sexta) | `cortes-de-live` + skill de marca do cliente | link da live | 2 cortes de 1:00 a 1:30 na pasta do mês, link de volta à pessoa | Jack |
| "edição azul com Blender", "mesmo padrão da agência", "telas 3D azuis", "fundo expandido com jogo de câmera"; takes verticais de UMA pessoa lendo roteiro | `edicao-premium-3d` (receita `azul-com-telas-3d`) | takes verticais 4K (vários takes + fala do diretor) | N shorts 9:16 23,976 fps, H.264, −14 (estágio 1 "polidos" 2160×3840 HEVC a −16) | agentes de seguro, porta-vozes |
| "edit premium", "Benefício em Vida", bruto de entrevista para finalizar em vertical | `edit-falando` (receita `falando-premium-emocional`) | bruto 16:9 de pessoa falando, JÁ cortado | 1 vídeo 9:16 1080×1920, fps da fonte, −14, pico −1,2 | cliente SEP (9:16), português ou inglês |
| "ADS PRO", "palavra azul neon com jogo de câmera"; palestra ou entrevista com 1 ou mais câmeras | `motion-premium-kinetic-type` (receita `ads-pro-palestra`) | horizontal, câmeras + gravador Zoom opcional | reels 1080×1920, 25 fps, −14, TP < −1, `QA OK` | palestrantes (padrão V7, single-cam); Jack (variante webcam) |
| "9 reels desse depoimento", "igual ao depoimento aprovado", notas sobre esses shorts | `depoimento-em-shorts` | depoimento agente + cliente, 2 câmeras sincronizadas, gravador opcional | 9 timelines do DaVinci + 9 MP4 16:9 23,976, 90 a 120 s (3 agente, 3 cliente, 3 mix), −16 LUFS, LEIA-ME + CUTLIST | cliente SEP |
| "showreel", "toda palavra visual", "objetos de vidro atrás da cabeça", "VSL desse jeito" | `edicao-premium-3d` (receita `showreel-toda-palavra-visual`) | vídeo vertical JÁ polido (cortado, cor e voz prontos) | 9:16 24 fps, −14, TP ≤ −1,2; variantes ADS, FEED e VSL | anunciantes (anúncios C001 a C017, HERO VSL) |
| "motion como o demo / v6", explainer de tipografia cinética, motion por cima de talking head nesse estilo | `motion-premium-kinetic-type` (receita `kinetic-preto-e-dourado`) | roteiro ou VO com tempos por palavra (+ footage opcional) | 16:9 1920×1080 30 fps, HEVC hvc1 + AAC | demos de produto |
| "filme de lançamento", "promo clean", "igual ao lançamento do MAGI-2", "anúncio estilo manifesto" | `filme-de-lancamento` (receita `promo-clean-cinema`) | brief + manifesto de ~12 falas; imagens geradas; voz TTS | filme de 45 a 55 s, 1:1 1080×1080 25 fps (ou 9:16), −14 / −1 dBTP, master + `_web` | lançamento de modelo ou recurso |
| filme de lançamento de produto (~45 s) em que cada diferencial é provado em cena | `filme-de-lancamento` (receitas `promo-de-produto` e `promo-de-ferramenta`) | produto + testes reais de cada diferencial | 16:9 1920×1080 30 fps, ~45 s, −14, pico −1; peças de marca | produtos da casa |
| edit falando de bruto do celular ou da câmera, "corta as pausas", tela dividida, podcast multicâmera, "faz os cortes do episódio" | `edit-falando` (receita `do-bruto-ao-mp4`) | bruto de 1 pessoa, ou pasta de câmeras e microfones | 9:16 ou 16:9, −14, pico −1,5 (+ `.srt` no podcast) | clientes da agência sem receita própria; podcasts |
| vídeo diário do perfil com avatar (avatar ou gravação em tela dividida), "faz um de 20 segundos do perfil" | `tela-dividida` + skill de marca do cliente | roteiro ou tema + avatar HeyGen ou gravação | 1080×1920, −14, legenda no peito; estilo sorteado | perfil da casa |
| "Ronny1", "estilo Ronny1", "igual o da casa", "lettering prata", "ícone com fundo borrado", "stems", "alfa" | `motion-premium-kinetic-type` (receita `lettering-prata-em-cascata`) | vídeo vertical JÁ cortado (talking head + B-roll) | MP4 + stems WAV + letterings e ícones em .mov com alfa | imóveis e finanças |
| vídeo do cliente com avatar (avatar a partir do bruto, pergunta ao ChatGPT, institucional com dados) | skill de marca do cliente | bruto, roteiro ou links de anúncio | Reels 9:16 ou 16:9 | cliente com avatar |
| "estuda esse vídeo", "analisa essa referência", "quadro a quadro" | `estudar-referencia` | link ou arquivo | folhas, tiras, `ANALISE.md` com uma receita | todos |
| todo pedido de vídeo (abrir, decidir, testar, render, QC, entregar) | `direcao-de-video` + `versoes-e-entrega` | o pedido | o vídeo aprovado | todos |
| qualquer render, encode, Blender ou motion pesado | `render-local` | o comando | o arquivo, renderizado na máquina local | todos |
| subir versão corrigida ao Frame.io sem perder comentários | `versoes-e-entrega` | versão nova | versão empilhada (V2) | clientes da agência |
| aprovação, pedido de ajuste ou correção de uma pessoa | `melhoria-continua-edicao` | as notas | lição proposta e gravada na skill com o aceite | todos |
| cena gerada por IA (só com pedido e ok, R125) | `direcao-de-cena-ia` | roteiro, referências | prompts, storyboard, stills; geração pela ferramenta conectada por MCP | filmes e insertos gerados |
| reels de imóvel a partir de renders de arquitetura | `reels-de-imovel-por-renders` | renders do imóvel | reels 9:16 de ~60 s | imóveis |
| explicativo sem ninguém gravar, personagem 3D que atua a fala | `animacao-explicativa` | roteiro ou VO | vídeo explicativo | todos |
| trilha, efeitos, mixagem | `som-do-video` | o vídeo montado | mix aprovado | todos |

Método de filme com cena gerada (prompt de vídeo, shotlist, storyboard em duas passadas, mapa de quem está onde, direção
de atuação, prompt de still): `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia.md`.

Pedidos sem receita própria:
- **Capa de reels e thumbnail:** design é do agente `criacao-diretor-de-arte`; o editor entrega o quadro do vídeo aprovado (R100) e segue
  `.claude/skills/versoes-e-entrega/references/capas-e-thumbnails.md`.
- **Podcast "em pilhas" (Fireside, Adaptiv):** receita aprovada em `acervo/receita-fireside/LEIA-ME.md` e os scripts em
  `acervo/scripts-comuns/receita_fireside`.
- **Vlog e documentário horizontal:** skill `documentario-e-vlog`, com a cor de vlog (R86) e trilha comercial com letra
  (R67).
- **Motion editorial de papel (estilo Vox):** skill `motion-editorial-papel`; telas de mesa da `edit-falando`.

## 2. Quando o pedido é vago
- Uma pessoa, bruto curto, cliente sem receita própria: `edit-falando` (edit falando). Pediu "motion em cima e eu embaixo":
  tela dividida. Só pergunte se o material e o pedido não respondem.
- Cliente SEP, entrevista 16:9 já cortada, tom emocional: `edit-falando`.
- Palestra ou entrevista de palestrante com mais de uma câmera: `motion-premium-kinetic-type` (V7).
- Agente de seguros ou porta-voz, takes verticais de uma pessoa lendo roteiro: `edicao-premium-3d`.
- Depoimento agente + cliente com entrega no DaVinci: `depoimento-em-shorts`.
- Live ou podcast longo pedindo os melhores cortes: `cortes-de-live` (Jack: sem pausa depois do gancho). Podcast
  multicâmera inteiro: `edit-falando` (receita de podcast).
- Vertical já polido pedindo motion "cinema": `edicao-premium-3d`. Já cortado pedindo lettering prata, ícones, stems e alfa:
  `motion-premium-kinetic-type`. Se vier bruto, cortar, corrigir cor e voz antes com outra receita.
- Sem pessoa filmada: explainer tipográfico `motion-premium-kinetic-type`; lançamento manifesto, produto com prova em cena
  ou ferramenta da casa: `filme-de-lancamento`.
- Perfil da casa: `tela-dividida` + skill de marca do cliente.
- Pedido repetido: edição nova do zero na mesma receita (R103).

## 3. Quando nenhuma serve
1. Escolher a receita que chega mais perto pelo formato e pelo cliente e dizer, em uma linha, qual é e o que vai adaptar.
2. Estilo não óbvio: 2 ou 3 testes de 10 s em estilos diferentes, um envio por teste (R104).
3. Estudar a referência com `estudar-referencia` e montar com as ferramentas certas (motor do edit falando, HTML por tempo +
   Playwright, HyperFrames, Remotion, Blender, motion), sempre dentro das regras de ouro. Skills de terceiros que ajudam:
   `references/ferramentas-de-terceiros.md`.
4. Aprovado, propor virar receita (R111) e, com o aceite, gravar como skill nova com a régua visual e as lições.

## 4. As pastas `versao-servidor-linux/`
Duas receitas têm uma pasta que porta o motor para um servidor Linux sem placa de vídeo:
- `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/versao-servidor-linux/`: `engine/` com
  caminhos do servidor e `engine/render.sh` (render local de cada parte); mais `RULES.md` e `SKILL-servidor.md`.
- `.claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/versao-servidor-linux/`: `motor/` (libx264 crf 14 no lugar
  do NVENC, Blender local por `AZUL_BLENDER`, recorte por `AZUL_ROTO_PY`); mais `SKILL-servidor.md`.

Quando usar: no servidor Linux (ou em qualquer máquina sem NVIDIA), numa CÓPIA de trabalho da receita, sobrepor os arquivos
de `versao-servidor-linux/` nos mesmos caminhos e seguir as regras da receita principal; render local pela skill `render-local` (R117). No PC
com placa NVIDIA, a versão principal como está. O `SKILL-servidor.md` é leitura (caminhos e comandos do servidor), não uma
segunda skill.

## 5. Dependências por receita (resumo)
| Skill (receita) | Precisa | Onde roda melhor |
|---|---|---|
| `cortes-de-live` | Python (librosa, rembg), faster-whisper, Node 22 + Playwright Chromium, FFmpeg, yt-dlp, MCP do Epidemic e da ferramenta de geração | servidor; PC com GPU |
| `edicao-premium-3d` (`azul-com-telas-3d`) | Python do motor, Blender 5.2, FFmpeg com lut3d, Muse (placas), Epidemic, Scribe, cadeia de voz | PC com GPU; servidor com `versao-servidor-linux` e Blender local |
| `edicao-premium-3d` (`showreel-toda-palavra-visual`) | Node 20 + three + Playwright, FFmpeg com rubberband, PyTorch (MMS_FA, SAM 2.1), RVM, Blender | PC com GPU |
| `edit-falando` (`falando-premium-emocional`) | Python 3.11 + PyTorch, SAM 2.1, faster-whisper large-v3, MediaPipe, FFmpeg, Epidemic, Muse | PC com GPU; no servidor, recorte pelo `recorte_local.py` da skill `recorte-de-pessoa` |
| `edit-falando` (`do-bruto-ao-mp4`) | o kit próprio (Python, ffmpeg, Node, Chromium, PyTorch, SAM 2.1, Whisper) | Mac Apple Silicon ou PC NVIDIA; no servidor precisa de adaptação |
| `motion-premium-kinetic-type` (`ads-pro-palestra`) | `motion-cli` 0.24, FFmpeg, Python (OpenCV YuNet, faster-whisper CPU), fontes da receita | servidor, com render local |
| `motion-premium-kinetic-type` (`kinetic-preto-e-dourado`) | `motion-cli`, FFmpeg com libx265, fontes Google (OFL), sequências Blender | servidor; PC |
| `motion-premium-kinetic-type` (`lettering-prata-em-cascata`) | venv próprio (numpy, Pillow, OpenCV, faster-whisper), Epidemic | qualquer máquina (render ~10 min por 40 s com GPU) |
| `depoimento-em-shorts` | DaVinci Resolve Studio aberto (MCP), Scribe, FFmpeg, LUTs | PC com DaVinci |
| `filme-de-lancamento` (`promo-clean-cinema`) | Python (cv2, librosa, faster-whisper), ElevenLabs, ferramenta de geração de vídeo por MCP, FFmpeg | servidor |
| `filme-de-lancamento` (`promo-de-produto`, `promo-de-ferramenta`) | Node + Playwright + FFmpeg, ferramenta de geração por MCP | servidor |
| `tela-dividida` | Python + SAM 2, Node + Playwright, HeyGen, Epidemic | Mac ou PC com GPU |
| `estudar-referencia` | yt-dlp, FFmpeg com drawtext/tile/scdet, faster-whisper, demucs (opcional) | qualquer máquina |
| `direcao-de-cena-ia` | só texto; a geração é pela ferramenta conectada por MCP | qualquer |

Detalhe, versões, chaves e conectores em `.claude/skills/render-local/references/ferramentas-e-ambiente.md`.
