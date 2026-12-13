# Skills de terceiros que podem ser instaladas

Nenhuma delas vem instalada. Para usar, copie a pasta da skill do link abaixo para `.claude/skills/<nome>/` (o link
aponta para um commit fixo). São documentação de ferramenta: as regras de estilo e de cliente continuam sendo as nossas
(`.claude/skills/direcao-de-video/references/regras-de-ouro.md` e as receitas). Nenhuma receita depende delas: sem a
skill instalada, siga o método descrito na própria receita.

Ao usar qualquer uma: ignore passos que chamam outro serviço para gerar imagem ou vídeo, ou que publicam ou sobem arquivo
para fora. Borda de corte de fala é sempre pela forma de onda (R01), mesmo que a skill corte pela transcrição.

## Composição e motion por código

| skill | para que serve | link | licença |
|---|---|---|---|
| `hyperframes` | composição de vídeo em HTML por quadro (motion, legendas, slideshow) | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/hyperframes | Apache-2.0 |
| `hyperframes-cli` | linha de comando do HyperFrames (render, prévia) | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/hyperframes-cli | Apache-2.0 |
| `hyperframes-registry` | blocos prontos do HyperFrames | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/hyperframes-registry | Apache-2.0 |
| `media-use` | preparo de mídia (vídeo, áudio, imagem) para a composição | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/media-use | Apache-2.0 |
| `reverse-any-video` | decompor um vídeo de referência em composição | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/reverse-any-video | Apache-2.0 |
| `remotion-to-hyperframes` | portar composição de Remotion para HyperFrames | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/remotion-to-hyperframes | Apache-2.0 |
| `style-sampling` | tirar amostra de estilo de uma referência | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/skills/style-sampling | Apache-2.0 |
| `motion-doctrine` | doutrina de motion (tempo, hierarquia, peso) | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/.claude/skills/motion-doctrine | Apache-2.0 |
| `cut-the-curve` | curvas de easing e tempo de movimento | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/.claude/skills/cut-the-curve | Apache-2.0 |
| `seam-craft` | emendas e transições entre cenas | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/.claude/skills/seam-craft | Apache-2.0 |
| `captions-overlay` | legendas sobre vídeo | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/.claude/skills/captions-overlay | Apache-2.0 |
| `oversized-cursor` | cursor grande em gravação de tela | https://github.com/heygen-com/hyperframes/tree/c6e3f30bea553e3a32edd8ae939be69c57346a75/.claude/skills/oversized-cursor | Apache-2.0 |
| `gsap-core` | animação por HTML com GSAP (comece por esta) | https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-core | MIT |
| `gsap-timeline` | timeline do GSAP | https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-timeline | MIT |
| `gsap-plugins` | plugins do GSAP | https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-plugins | MIT |
| `gsap-performance` | desempenho de animação GSAP | https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-performance | MIT |
| `gsap-utils` | utilitários do GSAP | https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-utils | MIT |
| `motion-design` | princípios de animação (curva, tempo, antecipação, hierarquia) | https://github.com/LottieFiles/motion-design-skill/tree/2e1f3c052dd70c60b598413e2fc5d7704d9e9896/skills/motion-design | MIT |

HyperFrames: use a versão 0.9.23 ou mais nova (da 0.9.19 à 0.9.22 o fade-in some).

## Vídeo, áudio e ffmpeg

| skill | para que serve | link | licença |
|---|---|---|---|
| `ffmpeg-skill` | receitas de ffmpeg | https://github.com/kajisho5/ffmpeg-skill/tree/07c84812bb6b8d2b959586d13585ef01769a63d7/ | MIT |
| `video-use` | edição a partir da transcrição (corta pelo tempo da palavra: as bordas se refazem pela R01) | https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552/ | MIT |
| `watch` | assistir um vídeo de link com fala | https://github.com/bradautomates/claude-video/tree/03ceb42f7fa2c4439aca01752118044baabffb8f/skills/watch | MIT |

## DaVinci Resolve

| skill | para que serve | link | licença |
|---|---|---|---|
| `davinci-resolve-setup` | preparar o DaVinci Resolve para automação | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-setup | MIT |
| `davinci-resolve-social-editor` | edição para redes no DaVinci | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-social-editor | MIT |
| `social-video-folder-autocutter` | corte automático de uma pasta de vídeos | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/social-video-folder-autocutter | MIT |
| `davinci-resolve-audio-cleanup-podcast` | limpeza de áudio de podcast | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-audio-cleanup-podcast | MIT |
| `davinci-resolve-color-grade-webcam` | cor de gravação de webcam | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-color-grade-webcam | MIT |
| `davinci-resolve-cut-screen-recording` | corte de gravação de tela | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-cut-screen-recording | MIT |
| `davinci-resolve-titles-and-lower-thirds` | títulos e lower thirds | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-titles-and-lower-thirds | MIT |
| `davinci-resolve-export-multi-platform` | exportação para várias plataformas | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-export-multi-platform | MIT |
| `davinci-resolve-troubleshooting` | problemas comuns do DaVinci | https://github.com/ChaiWithJai/davinci-resolve-claude-skills/tree/cf7e4275f10d6d7b709a5c50155769715c8d14f0/skills/davinci-resolve-troubleshooting | MIT |

## Licença própria (só com o ok do dono)

| skill | para que serve | link | licença |
|---|---|---|---|
| `remotion-best-practices` e subskills (`remotion-create`, `remotion-captions`, `remotion-multimedia`, `remotion-maps`, `remotion-markup`, `remotion-render`, `remotion-studio`, `remotion-docs`, `remotion-interactivity`) | composição em React por quadro com Remotion | https://github.com/remotion-dev/skills | sem arquivo de licença; o Remotion tem licença própria, paga para empresas |
