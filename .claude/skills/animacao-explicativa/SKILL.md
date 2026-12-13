---
name: animacao-explicativa
description: Faz animação explicativa narrada com personagem 3D que gesticula e interage com a cena (toca o botão, pega a prancheta, carimba), da narração e decupagem por frase ao render distribuído, foley no gesto e mix a -14 LUFS. Use quando pedirem "vídeo explicativo animado", "explainer com mascote", "animação com personagem 3D", "anima o personagem explicando o produto", "vídeo explicando como funciona". Não use para filme de lançamento com prova em cena (use `filme-de-lancamento`) nem para tipografia cinética (use `motion-premium-kinetic-type`).
---
# Animação explicativa com personagem 3D

## Roteiro

Molde: **gancho comparativo, o jeito comum, a virada, o mecanismo em 3 ou 4 telas, uma metáfora, pergunta final.** Frases curtas. Nada inventado: número, dado e promessa só se vieram no pedido ou na marca. Amostra de demonstração fecha em ~10 s, com assinatura e logo no fim.

## Fluxo

1. **Narração uma vez só** (voz da marca, gerada ou gravada), com o tempo de cada palavra.
2. **Decupe cada frase**: a tela, o gesto do personagem e **onde ele interage com a cena** (toca o botão, pega a prancheta, carimba, é empurrado, bate palma). Personagem parado ao lado da tela é o erro mais reprovado.
3. **Cenas**: cada elemento entra na palavra em que é dito, transição de marca a cada 3 a 6 s, câmera viva.
4. **Agenda do personagem**: uma faixa de gestos (parado, acena, pensa, aponta, comemora, pulo, correndo, prancheta, espanto, pulo para tocar) com ajustes finos de olhar, giro, mão e pulo. O personagem é 3D ao vivo, na mesma luz e sombra dos objetos da cena (celular, crachá); nada de sprite.
5. **Marca**: troque só a paleta e a tipografia pela skill de marca; personagem, movimentos e luz ficam iguais.
6. **Quadros soltos de cada cena** e corrija o feio: volume, sombra no chão, contato real entre mão e objeto. Página por servidor local (o navegador não abre arquivo local direto) e espere a página assentar antes do primeiro quadro: o navegador frio entrega o primeiro quadro vazio ou atrasado.
7. **Render** distribuído em pedaços na máquina local (skill `render-local`: no máximo 8 processos ao mesmo tempo, quadros de cada pedaço contados antes de juntar). Depois o acabamento: motion blur de ~4 quadros a 30 qps, vinheta, grão, codificação em duas passadas.
8. **Som**: voz, trilha leve (~20 dB abaixo) e foley no tempo de cada gesto (whoosh, carimbo e palmas com o pico alinhado no gesto). Efeitos de biblioteca premium, nunca de pacote genérico. Final -14 LUFS, pico -1.
9. **Conferir** quadros e volume no arquivo final e entregar com o caminho completo, pedindo a revisão da pessoa. Ajuste só de som: remixe e junte ao vídeo pronto copiando a imagem, sem render.

## Armadilhas

- Esconda a legenda no fim de cada janela de fala; senão as palavras se acumulam e o fecho vira um bloco ilegível.
- Camadas da cena anterior podem continuar visíveis por baixo do fecho: desligue e confira o fecho quadro a quadro.
- Logo claro sobre luz forte fica lavado: leve o logo para fundo escuro e suavize a luz.
- Antes de refazer o render por um objeto estranho, olhe o quadro em resolução cheia: muitas vezes é uma letra da legenda ou sobra de outra camada.
- Marca ditada com grafia fonética para a voz (a sigla soletrada letra por letra) sai na legenda com o nome certo.

## Tempo

A maior parte do tempo vai na decupagem e na montagem das cenas, não no render. Para encurtar, mantenha um kit de cenas prontas.

## Verificação

Nos últimos 2 s: legenda sem acúmulo, nenhuma camada da cena anterior, logo nítido, assinatura no tempo da fala final; -14 LUFS com pico -1.

## Arquivos desta skill

- `references/motion-e-promo.md`: a régua de motion da casa (nada com cara de HTML), leis de movimento, catálogo de costuras, letra animada em números e como ler crítica vaga.
- `references/motion-e-promo-receitas.md`: resumo de cada receita aprovada de motion e de promo, para escolher a receita certa e não repetir erro.
- Render e som do motion (HyperFrames, Chromium, ffmpeg, Blender, render local, níveis): `.claude/skills/filme-de-lancamento/references/motion-e-promo-render.md`.
- `receitas/promo-de-produto.md`: filme de lançamento em que o produto é o enredo (modelo: filme do GPT Image 2.6), com motor WebGL2 próprio, peças de marca, QA e entrega.
- `receitas/promo-de-produto/references/cenas.md`: mapa de cada cena do filme-modelo, o que trocar, peças por nome e linguagem aprovada.
- `receitas/promo-de-produto/references/motor.md`: comandos, API e erros conhecidos do motor.
- `receitas/promo-de-produto/references/marca-e-foto.md`: como criar a marca e dirigir as fotos, com prompts que funcionaram.
- `receitas/promo-de-produto/references/gpt-image-26.md`: limites e parâmetros medidos do GPT Image 2.6 (SVG, GIF, marcação, máscara).
- `receitas/promo-de-produto/references/audio.md`: trilha, grade de batidas, efeitos, mapa de som e conferência por medição.
- `receitas/promo-de-produto/references/produto-video.md`: quando o produto não gera imagem (modelo de vídeo, voz, ferramenta): quem faz cada peça e troca de cenas.
- `receitas/promo-de-produto/references/qa.md`: rubrica de reprovação e como rodar a revisão independente.
- `receitas/promo-de-produto/motor/`: `motor.js` (motor WebGL2 com motion blur real), `cenas.js` (storyboard do filme-modelo), `marca.js` (geometria do logo), `run.mjs` (servidor local + Chromium na GPU + FFmpeg), `palavra.mjs` (checagem de palavra solta).
- `receitas/promo-de-produto/audio/mix.py`: mixagem do filme-modelo em numpy; troque os blocos `sec` pela trilha nova.
- `receitas/promo-de-produto/scripts/novo_projeto.py`: cria a pasta de um filme novo a partir do modelo.
- `receitas/promo-de-produto/scripts/openai_imagem.mjs`: chamada direta à API de imagens da OpenAI (SVG, GIF, marcação), com custo anotado em `testes/resultados.jsonl`.
- `receitas/promo-de-produto/scripts/capturar_ui.mjs`: captura real da interface em 6×, cada estado clicado de verdade.
- `receitas/promo-de-produto/scripts/marcacao.mjs`: riscos à mão sobre a foto, para a API e para o filme.
- `receitas/promo-de-produto/scripts/contorno_letras.py`: contorno das letras do logo, para o risco manter o peso da letra.
- `receitas/promo-de-produto/scripts/cola_area.py`: traz da imagem editada só uma área para a foto original.
- `receitas/promo-de-produto/scripts/mede_logo.py`: acha a palavra da marca nas peças para travar o logo no mesmo ponto.
- `receitas/promo-de-produto/scripts/svg2png.mjs`: renderiza SVG em PNG para olhar as opções de logo.
- `receitas/promo-de-produto/scripts/batidas.py`: mapa de batidas de uma trilha (`--bpm`, `--ini`, `--fim`).
- `receitas/promo-de-produto/scripts/medir_audio.py`: confere por medição que cada batida sobe na hora da imagem.
- `receitas/promo-de-produto/scripts/folha.py`: folha de contato de uma pasta de PNGs.
- `receitas/promo-de-produto/scripts/quadros.py`: tira quadros do arquivo final e monta a folha.
