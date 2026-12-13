# ADS PRO: especificação do estilo

Medido no Reel 2 finalizado à mão pelo autor. O padrão atual de letreiro, câmera e som (que ajusta alguns destes
valores) está em `receitas/ads-pro-palestra.md`, seção "Padrão aprovado": quando os dois divergem, vale a receita.
**[auto]** = o builder já faz; **[manual]** = o autor fez à mão.

## Formato
- Comp 1080x1920, **25 fps**, fundo quase preto (0.039, 0.039, 0.043). Renderer Advanced 3D.
- Imagem = UMA placa 4K (3840x2160, com cor, já cortada) como camada 3D, escala 88,889%, posição [540, 960, 0]; uma
  camada por cena (in/out = cena), uma **câmera por cena**. **[auto]**
- Toda camada de placa leva **Motion Tile** (Output Width/Height 121 a 131%, Mirror Edges ON) para a câmera poder
  passar da borda da placa. **[auto]**

## Câmera ("jogo de câmera")
- Câmera de 2 nós, Zoom 1050, Depth of Field ON. Abertura normal 17,7. Enquadramento neutro = posição
  [540, 960, -1050], POI [540, 960, 0].
- Planos médios (rosto com uns 580 a 700 px na placa 4K): enquadramento 1,06 a 1,13 (câmera z -987 a -955), **chaves
  de seguir o rosto a cada 2 quadros** (rosto do SAM 2.1 + pontos à mão, suavizado +/-0,3 s), pans laterais de uns
  300 a 400 px para o lado onde entra o próximo letreiro. **[auto]**
- Rostos muito grandes (> 800 px): enquadramento 1,0 (não dá para descer: a placa tem exatamente 1920 px de altura no
  quadro). **[auto]**
- Inserts abertos (Cam A, rosto de uns 150 a 400 px): enquadramento 2,2 (1,5 num plano lateral longo), 1 a 6 pontos de
  cabeça digitados à mão, sem SAM. **[auto]**
- **Blur cards** (os closes com a palavra herói, umas 4 de 11 cenas; a cena do gancho sempre é um): câmera
  simplificada em 3 a 4 chaves (empurrão lento 1,0 -> 1,11, y -97), **abertura 314 a 577 (o builder usa 400) e
  distância de foco no plano do TEXTO** (distância da câmera menos 40), para o rosto amaciar e o letreiro ficar
  nítido. **[auto]** (`CARDS = [...]` no arquivo de cenas)
- E uma **camada de ajuste** por blur card: **PixDither (Swatch 7) + CC Vignette (Angle of View 34,8)**, opacidade
  0 -> 100 em uns 1,2 s, segura, entre a placa e as câmeras/texto. **[auto]** (PixDither é de terceiro; fallback: só a
  vinheta)

## Letreiros (papéis em `ROLES` do `receitas/ads-pro-palestra/scripts/design3.py`)
- Linha pequena: **Plus Jakarta Sans SemiBold 64** (escala para caber), branca, tracking -40; efeito Fill "COLOR TEXT" +
  Drop Shadow (opacidade 120/255 no AE, distância 0, suavidade 30; no `motion` a escala é 0 a 100: use o valor da
  receita). **[auto]**
- Legenda (frase inteira, troca no lugar): **PP Editorial New Regular 90**, branca, tracking -50, centrada em y ~1130.
  **[auto]**
- **Palavra grande = azul neon**, fontes Awesome Serif Bold ExtraTall (176 a 230) / PP Editorial New Italic (140 a 176)
  / Articulat CF ExtraBold (90 a 190). **[auto]** Pilha de efeitos, nesta ordem:
  1. Drop Shadow: cor (0.10, 0.06, 0.03), opacidade 45%, direção 125, distância 8, suavidade 14
  2. Gradient Ramp: topo #1AB1F0 (0.103, 0.695, 0.941) -> base #0E4EEF (0.055, 0.304, 0.937)
  3. CC Light Sweep: largura 494, intensidade da borda 110
  4. Drop Shadow 2: suavidade 277 (o resto padrão)
  5. Deep Glow 2: raio 666, exposição 0,109, limiar 66 (**pago**; fallback: Glow nativo, limiar 60 / raio 60 /
     intensidade 1,1)
- Palavras entram **na palavra falada** (Expression Selector sobre os tempos alinhados; Position y +90 grande / -70
  pequena, Opacity 0, Blur 30; 0,42 s grande, 0,34 s pequena). **[auto]**
- Texto que termina antes da cena sai com o preset do autor `TXT IN.OUT Position Opacity.ffx` (opcional: pulado quando
  falta o arquivo). **[auto]**
- Posição: blocos laterais ao lado da cabeça (L: rosto em x 690 na tela, R: rosto em 390 nos closes), legendas abaixo
  do queixo, nada nos 25% de baixo, 110 px das laterais, blocos <= 55% da largura. **[auto]**
- O autor **retemporizou e reposicionou a maioria dos textos à mão**, prendeu cada linha pequena na sua palavra grande
  (o bloco anda junto), duplicou palavras grandes ("happy 2", "benefits 2", "of income 2") para passar entre movimentos
  de câmera e escalou palavras herói em profundidade (251%, 216%, 201%). **[manual]**

## Acentos feitos à mão **[manual]**
- **Palavra atrás da cabeça por roto**: uma cópia da placa ACIMA do texto com Object Matte (roto por IA) + Inner/Outer
  Key; a palavra grande ("neck", "powerful") fica atrás.
- **Flash de Tint** na placa numa palavra de ênfase (Map Black 0.006,0,0.055 / Map White 0.078,0.794,1.0, Amount
  0 -> 100 em 0,4 s) com punch por **efeito Transform** numa camada de ajuste (escala 100 -> 126 em 0,83 s, ease out 53
  / in 100).
- **Overlay** "MONEY UP.mov" (pack pago) na palavra "money" com a placa desfocada atrás.
- Uma palavra em modo **Difference** sobre a placa ("those things", escala 251%).
- Marcadores nas batidas (5,64 s, 8,12 s).

## Áudio (stems separados, todos alinhados em 0)
- Voz = faixa do lapela no Zoom (estéreo a partir de mono), -16 LUFS no decupado; fica em A1 no Premiere.
- Cama da trilha no reel medido: -27 LUFS sob a fala, +6 dB nas pausas > 0,9 s, fade de 1,5 s no fim. O padrão atual
  é o da receita (21 dB abaixo da voz medida). Níveis de SFX (dB): digitação -16, whoosh de câmera -19, hit -14,
  riser -18 (o riser e os snaps do padrão atual estão na receita).
- Mix final em ~-14 LUFS, true peak abaixo de -1 dBFS.
