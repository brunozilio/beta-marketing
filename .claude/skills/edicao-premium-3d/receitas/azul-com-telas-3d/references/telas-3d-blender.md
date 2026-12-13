# Telas e ícones 3D no Blender

O 3D vem do Blender, animado com keyframes; não é efeito 2D. É isso que tira a "cara de HTML": motion blur real, sombra real e quique físico.

## Blender headless (`api.blender3d`)

- **Binário:** `$BLENDER` (senão `blender` no PATH, `/Applications/Blender.app/Contents/MacOS/Blender` ou `C:\Blender\5.2\blender.exe`) `-b --factory-startup --python <script> -- params.json` (no porte Linux, o caminho vem de `AZUL_BLENDER`).
- **GPU no script:** `read_factory_settings` ANTES de mexer em `preferences.addons["cycles"].preferences` (senão zera); `gpu_cycles()` tenta OPTIX, CUDA, METAL, HIP e ONEAPI e liga só a primeira família com dispositivo, `scene.cycles.device = "GPU"` (CPU se nenhuma), denoiser OPTIX na NVIDIA e OpenImageDenoise no resto.
- **Cache:** md5 dos parâmetros + código do script e do `lib3d.py`, salvo em `proj/NN/b3d_<nome>_<hash>/0000.png…`.
  - Mudou parâmetro ou script → rerenderiza.
  - Mudar o tamanho de um ícone (`larg`) muda o parâmetro → render novo. Em ajuste de layout, mude só a POSIÇÃO.
- **`SECO=1`** pula o Blender: serve para validar roteiros a seco (`qa.py roteiros`). Still de cena com 3D sai sem `SECO`, usando o cache.

## Tela azul 3D (`D.azul3d(a, b, "LINHA | LINHA", sub="linha pequena")`)

`tela_azul3d.py`:
- **Letras:** brancas pesadas (Inter Display Black) DESPENCAM sobre uma mesa azul royal, letra a letra (1 quadro de defasagem), com gravidade, quique amortecido e tremida de câmera em cada pouso.
- **Luz:** sol através de uma persiana com lâminas invisíveis à câmera → sombra de persiana REAL no azul e nas letras.
- **Render:** motion blur do Cycles, keyframes a cada meio quadro, AgX.
- **Tempo:** cada palavra pousa no tempo em que é falada (o motor acha a palavra na transcrição).
- **Pausa no fim:** a cena fica ≥ 0,5 s com a última letra assentada; estica até a próxima fala.
  - Se ainda faltar, a cascata letra a letra acelera (`defasagem` < 1).
  - Sem essa pausa, a cena corta com a última letra no ar (ex.: o E de "IT'S SIMPLE.").
- **`sub`:** Montserrat Light logo abaixo da última linha 3D (`layout.json` → `y_base_px + 140`).
- **Entrada:** transição persiana (`persiana_trans.py`, lâminas que giram de A para B, 12 quadros) quando `transicao=True`.
- **Som:**
  - swoosh na entrada (−27 dB);
  - impactos nas letras (−20 dB, 5 dB abaixo da receita do edit premium).
- **Frequência:** 1 por short, 2 nos longos. É o "respiro" de tela cheia no meio do vídeo.
- **Texto:** frase curta de impacto (DON'T / WAIT., IT'S / SIMPLE., A PRIVILEGE, ANNUAL / POLICY REVIEW, NOT AN / EXPENSE,).

## Ícone 3D (`D.icone(nome, t0, t1[, cx, cy, larg, cena=c])`)

`icone3d.py`:
- **Modelos:** `casa`, `escudo`, `doc`, `aliancas`, `coracao`, `moeda`, `calendario`, `presente`, `cruz`.
  - Coração paramétrico, escudo com cantos em arco, documento com dobra.
  - As alianças TÊM que estar entrelaçadas (25° para cada lado), senão parecem cortadas.
- **Animação:**
  - entrada: mola de escala com overshoot + giro que assenta;
  - flutuação leve;
  - saída: encolhe girando.
- **Render:** plástico com verniz nas cores da identidade, AgX Punchy, motion blur.
- **Saída:** RGBA quadrada; o ícone ocupa 50% do quadro.
- **Posição:**
  - sobre a pessoa, o ícone vira uma PALAVRA do lock-up (`_encaixar_icone`): na ponta de uma linha, do tamanho das maiúsculas;
  - em cena de B-roll, dê `cx, cy, larg` numa área vazia, nunca em rosto.
- **Som:** só o pop-up `popup_c_Bubbly` a −38 dB, tirando o clique de letra ±0,18 s em volta. Nenhum outro SFX de ícone.

## Telas e mockups de aparelho

Se o B-roll tiver um celular, notebook ou TV com a tela em branco, ou com algo errado, troque a tela NO PRÓPRIO CLIPE com `receitas/azul-com-telas-3d/motor/extras/tela_fone.py`:
- rastreia a tela;
- desenha a interface;
- multiplica pelo branco original.

Ver `receitas/azul-com-telas-3d/references/broll.md`.
