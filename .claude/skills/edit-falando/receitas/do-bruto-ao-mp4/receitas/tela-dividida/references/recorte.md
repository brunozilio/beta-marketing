# Recorte da cabeça (os dois modos)

## O que o recorte faz no vídeo

- A gravação inteira fica na metade de baixo, como fundo.
- Por cima, num canvas, só a **cabeça recortada** (`cut/*.webp`) é desenhada até ~50 px abaixo da emenda, com fade. A cabeça atravessa a linha e o motion de cima passa por trás dela.
- Abaixo da emenda vale o vídeo original: nada de recorte por cima do corpo (a borda recolorida apareceria).
- O canvas tem o mesmo filtro de cor do vídeo, para a cabeça casar com o resto.
- A emenda é uma linha fina sem brilho. Brilho na emenda vaza para a testa e vira uma linha passando no rosto.

## Nos dois modos

A cabeça atravessa a emenda no rápido e no premium; muda só quem recorta.

| | Rápido (`recorte_rapido.py`) | Premium (`recorte.py`) |
|---|---|---|
| Máscara | MediaPipe no processador: a do kit (`comum/efeitos/recorte_pessoa.py`: selfie + Pose, estabilizada pelo fluxo óptico, sem rastro) quando o kit tem; senão a própria da skill (selfie + a mesma estabilização) | SAM 2.1 no vídeo inteiro, com caixa e pontos do rosto |
| Borda | filtro guiado só numa faixa de ~5 px em volta da máscara grossa, níveis apertados, 1,5 px para dentro (mais 1,5 px no cabelo), suavização curta do alfa, cor da própria gravação (sem cor trazida de dentro, que deixava um contorno marrom); só cabeça e pescoço: elipse de orelha a orelha do alto do cabelo ao queixo + coluna do pescoço | elipse, borda apertada, cor dos fios trazida de dentro |
| Retângulo gravado | só o que pode subir acima da emenda + 60 px (em qualquer plano) | cabeça e alto do peito |
| Sem rosto | quadros sem rosto (4 ou mais seguidos) ou com máscara fora do normal: a cabeça some com rampa de 6 quadros e a emenda fica reta só ali (`recorte_op` no projeto) | segue o SAM |
| Tempo medido (M1 Pro, máquina ocupada) | 2,1 a 2,6 s por segundo de vídeo (16:9, 25 fps); 4,7 a 5,8 s (vertical 30 fps com rosto grande); processador 4 a 9,5 s | ~2,1 s por quadro |

O cabelo fino (fios soltos) só o premium pega; no rápido a borda segue o contorno do cabelo, firme, sem halo e sem contorno.

## Onde a cabeça e a legenda ficam

O `td novo` (os dois modos) escolhe escala e altura da gravação nesta ordem: regras duras primeiro (a cabeça sobe no máximo 300 px acima da emenda, alvo ~160; os olhos, no ponto mais alto deles, pelo menos 80 px abaixo da emenda; queixo acima da legenda), a escala como variável de ajuste (rosto entre ~360 e 420 px) e, por último, a legenda **abaixo do queixo**, com a caixa entre y 1340 e 1480 (centro ideal ~1434). O ponto dos olhos do MediaPipe fica 20 a 40 px abaixo da pupila: com 80 px, a pupila fica perto de y 1000 ou abaixo. Gravação em pé com o rosto grande: a gravação diminui (no teste, para 65 %) e as laterais recebem a borda da própria gravação esticada, desfocada e escurecida para fora (o espelho repetia a cabeça quando ela encostava na borda). Se nenhuma escala cumpre as regras duras, o `td novo` para e explica (`--forcar-enquadramento` segue avisando). Em cada plano o núcleo mede queixo e olhos nos momentos daquele trecho (`rosto_serie`, ~6 por segundo) e desce a legenda até o fim da faixa; se ainda não couber, ajusta o plano até o `recuo`, mas nunca com os olhos a menos de 80 px da emenda nem com a cabeça subindo mais de 300 px. Quando nem assim cabe (a pessoa chega muito perto), o `td stills` avisa naquele plano.

## Passo a passo

0. Rápido: `TD recorte --projeto "PASTA"` (em segundo plano, minutos). Num projeto premium sem SAM: `--leve`. Se faltar o recorte, o `td render` do rápido faz antes.

1. Premium: `TD recorte --projeto "PASTA"` roda o SAM 2.1 no vídeo inteiro, com caixa e pontos tirados do rosto que o `td novo` mediu (largura do rosto e linha dos olhos), e em seguida o refino. Tudo é proporcional ao rosto: vale para qualquer resolução e para vídeo em pé ou deitado. Rode em segundo plano enquanto escreve as cenas.
2. **Microfone de mesa:** o SAM costuma deixar o microfone (e o peito acima dele) de fora. Abra um quadro de `PASTA/frames/av/`, ache a caixa do microfone em pixels e rode com `--mic "x0,y0,x1,y1"`. O refino soma o microfone e fecha o buraco do peito.
3. **Cadeira ou encosto colado na cabeça:** `--lado-justo direita` (ou `esquerda`) aperta a elipse da cabeça desse lado.
4. Para refazer só o refino (mudou o `--lado-justo`): `--so-refino`.
5. Modelo menor e mais rápido: `--modelo b+` (o kit já baixa os dois pesos).

Tempo medido no M1 Pro (placa do Mac, modelo large, vídeo 1920x1080): SAM 1,7 s por quadro e refino 0,4 s por quadro, ou seja ~16 min para 19 s a 25 fps. Com placa NVIDIA, bem menos. O refino trabalha só no retângulo da cabeça e grava o recorte desse retângulo (a posição fica em `recorte_caixa` no projeto).

## Fundo claro

Cena com campo `claro` mostra qualquer defeito do recorte. Antes do render, gere stills em 4 momentos com cena clara atrás da cabeça e olhe ampliado (depois do render: `td folha --video ... --detalhe`, recortes a 200 %): halo azul ou escuro em volta do cabelo, mancha ao lado da cabeça (cadeira), microfone cortado.

## O que não usar

- **Filtro guiado** na borda inteira: com cabelo e fundo no mesmo tom, espalha um halo escuro. No recorte leve ele só decide numa faixa estreita em volta da máscara grossa, com níveis apertados: aí não espalha.
- **Matting de vídeo genérico:** cria névoa escura em volta e pega a cadeira; com níveis e a elipse fica firme, mas pior que o SAM com refino.
- **SAM só na região da cabeça** (recorte de ~440 px em volta dela): borda ~3x mais fina, segue o topete. Se o cabelo incomodar num fundo claro, é a primeira coisa a tentar.
