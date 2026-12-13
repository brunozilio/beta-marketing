# Tela dividida

Receita do kit que transforma a sua gravação falando (celular em pé, câmera deitada ou avatar) num Reels vertical no formato tela dividida: você embaixo, motion design do assunto em cima, legenda palavra por palavra, moldura de gravação com o seu @, efeitos sonoros e trilha opcional. Cada vídeo sai com outra cara: estilo de cor e letra, forma que costura as cenas, transição e cenas são sorteados sem repetir os últimos.

## Como usar

1. Instale o kit (peça ao Claude: "instala o kit"; o passo a passo está em `../../../do-bruto-ao-mp4.md`).
2. Crie uma pasta para os seus vídeos, ponha a gravação nela, abra essa pasta no Claude Code e peça: "faz uma tela dividida com o video.mp4". O vídeo pronto aparece dentro dessa pasta (na subpasta do vídeo, em `out/`).
3. Na primeira vez, o Claude pergunta o seu @ e o nome que vão no vídeo.

Dois modos:
Nos dois modos a sua cabeça passa por cima da linha do meio e o gráfico corre por trás dela, com a legenda abaixo do queixo.
- **Rápido** (padrão): a cabeça é recortada pelo MediaPipe, sem placa de vídeo. Num MacBook Pro M1 Pro de 16 GB, um vídeo de 10 s levou 2 min 32 s de máquina, contando o recorte da cabeça; um de 31 s leva de 7 a 10 minutos. Num Mac mais simples, leva mais.
- **Premium**: o recorte é feito pelo SAM 2.1, com a borda do cabelo mais precisa. Precisa do kit no modo completo (Mac Apple Silicon com 16 GB ou PC com placa NVIDIA). Leva por volta de 20 a 25 minutos de máquina para 20 s no mesmo Mac.

## Dicas de gravação

- Celular em pé, na altura dos olhos, rosto inteiro no quadro com um pouco de espaço acima da cabeça.
- Luz de frente, sem janela atrás. Microfone de lapela, se tiver.
- Fale direto, frases curtas. Pode errar e repetir: o corte tira pausa e falso começo.

## O que vem aqui

- `RECEITA.md`: as instruções que o Claude segue.
- `references/`: gramática de motion, biblioteca de cenas, som, recorte (premium), avatar, armadilhas, instalação e tempos medidos.
- `scripts/`: os comandos. Os lançadores `td` (Mac) e `td.cmd` (Windows) não estão nesta cópia.
- `assets/` (não está nesta cópia): 5 estilos fechados, o modelo de cena com 25 blocos prontos (o Claude só escreve um plano curto com os textos e as batidas de cada cena; o resto sai pronto), fontes Archivo, Geist e Geist Mono (licença SIL OFL, arquivos `OFL-*.txt` ao lado) e ícones 3D feitos pela agência.

## Licenças

- Código, textos e ícones: conforme os termos de uso da agência.
- Efeitos sonoros: arquivo real por vaga, nunca o pack gerado por código; detalhes em `../../sfx/LICENCA-SFX.md`. Sons e trilhas que você baixar da Epidemic ou de outro serviço seguem a licença da sua assinatura.
- Ferramentas instaladas pelo kit: SAM 2.1 (Apache 2.0), faster-whisper (MIT), Playwright (Apache 2.0), FFmpeg (LGPL/GPL), PyTorch (BSD), OpenCV (Apache 2.0), MediaPipe (Apache 2.0).
- Se usar a tela de um site de terceiro no vídeo (bloco da janela de site), a responsabilidade pelo uso é de quem publica.
