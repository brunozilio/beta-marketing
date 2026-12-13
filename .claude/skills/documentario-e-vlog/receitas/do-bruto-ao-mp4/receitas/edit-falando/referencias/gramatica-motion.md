# Gramática do edit falando (os números por trás do padrão)

Leia quando for escrever ou ajustar um `roteiro.py` e quiser saber o porquê de cada regra. O motor já aplica quase tudo sozinho; aqui estão os números para não brigar com ele.

## 1. Câmera

- **Troca de plano é corte seco.** Nada de zoom de entrada, flash, desfoque ou wipe na emenda. O movimento só começa depois do corte.
- **Dois movimentos, só dois.**
  - Deriva lenta: zoom de 1,00 para 1,03 a 1,06 ao longo do plano, linear (`'lin'`).
  - Pan lateral (vídeo horizontal): Easy Ease de 1,0 a 1,2 s entre blocos de texto, curva `cubic-bezier(0.72, 0, 0.28, 1)` (cerca de 80% de influência), sem passar do ponto. Referência medida: 47% da largura em 32 quadros, acelera em 15 e freia em 17.
- **Vídeo vertical (celular):** não há sobra lateral para pan. A câmera faz só deriva e "empurrões" de zoom (`'io'`, de 1,00 para 1,08 a 1,12 em ~0,7 s) para marcar uma frase forte.
- **Rosto nunca sai do quadro.** A trava considera a cabeça com orelhas: 1,24 vez a largura do rosto detectado + 14 px de margem. Se não cabe, a câmera centraliza o rosto.
- **A câmera não interpola através de um corte**, e o motion blur desliga a menos de 0,75 quadro de uma emenda (senão aparece borrão duplicado antes do corte).
- **Motion blur de verdade:** obturador de 180°, subquadros proporcionais ao deslocamento (1 a cada 2,5 px), até 16 no modo completo e até 4 no leve.
- Fim do vídeo: fade para preto nos 12 últimos quadros.

## 2. Entrada e saída de letra

| Movimento | Números |
|---|---|
| Palavra forte ("sobe") | 60 px de baixo (40 px em linha de bloco), sem escala, 7 quadros na curva `0, 0.11, 0.54, 0.81, 0.92, 0.97, 0.99, 1.0` (dois quadros quase parados, depois o arranque) |
| Desfoque junto | `18 px · (1 − p)^1,3`, some com o movimento |
| Opacidade | 0,55 a 1,0 nos 4 primeiros quadros |
| Linha pequena ("foco") | no lugar, desfoque 14 a 0 e opacidade 0 a 1 em 4 quadros |
| Saída | 3 quadros, desfoque 0 a 12 px, opacidade a 0, sem movimento (não é a entrada ao contrário) |
| Número digitado | 100 ms por caractere; cada um nasce com 25% do tamanho na linha de base e cresce em 0,28 s; o número inteiro cresce 10% em 1,6 s |
| Legenda | troca seca de 1 quadro, presa na tela |
| Quique ou overshoot | não usa |

## 3. Quando o texto entra

| O quê | Quando |
|---|---|
| Legenda e linha pequena | no início exato da palavra falada |
| Palavra forte | 1 a 5 quadros antes da sílaba (nítida quando é dita) |
| Bloco de texto | 2 a 5 quadros antes; nunca atrasado |
| Impacto sonoro | cravado na palavra mais forte |

Stagger por palavra, no tempo da fala. Nunca por letra (só o número digitado) e nunca em intervalo fixo.

## 4. Desenho do texto

- Tracking negativo nos pesos de display: bold −0,040 em, medium −0,028, light itálico −0,018, serifa itálica −0,012.
- Lock-up apertado: linha pequena com 27% a 30% do corpo da grande, 0,66 a 0,68 corpo acima dela.
- Entrelinha óptica: medida no desenho real das letras (base real de cima + 16% do menor corpo + topo real de baixo).
- Itálico recuado 4% do corpo para alinhar com o resto.
- Halo na cor da própria letra (interno 3% do corpo a 65%, externo 32% a 26%). Nunca penumbra escura atrás da letra.
- Corpos em 1080x1920: legenda 60 px; palavra forte 150; serifa ao lado do rosto 250; serifa atrás da cabeça 300; número 190; nome 86; cargo 56.
- Cores: branco `#FAFAF8` e acento champanhe `#F2D6A0`. Inter Tight (bold, medium, light itálico) + serifa itálica de destaque.
- Texto nunca todo do mesmo tamanho; nunca o mesmo tratamento por mais de ~5 s.

## 5. Texto atrás da pessoa

- Abuse: cerca de 4 a 5 palavras por minuto.
- Por cima da pessoa aparece só o contorno fino da letra: ~1 px, sem brilho, 85% de opacidade. Nunca contorno grosso.
- Plano aberto (`L.heroi`): palavra ao lado do rosto, com o fim entrando ~170 px na cabeça.
- Plano fechado (`L.capa`): altura da testa, num canto, terminando logo depois do centro da cabeça. Nunca cruza os olhos, nunca fica centralizada. Alterne os lados.
- Recorte da pessoa: SAM 2.1 no modo completo (borda precisa); MediaPipe no leve (borda mais macia, sem passo extra).

## 6. Zona segura (1080x1920)

| Faixa | Regra |
|---|---|
| y < 240 | nada de texto (interface do app) |
| y 240 a 1340 | texto principal; prefira do centro para cima |
| y 1370 a 1565 | só o nome e o cargo (lower third), abaixo da boca |
| y > 1480 | nada além do nome |

Legenda nunca em cima da boca.

## 7. Telas cheias (mesa vista de cima)

- Papel off-white quadriculado, sombra de persiana, documentos gerados em código (marca fictícia, números fictícios, valor desfocado). Nunca imitar marca, banco, app ou jornal real.
- Entram e saem em corte seco, nos trechos em que a história fica concreta (um recibo, um contrato, uma mensagem). Use pouco: 1 a 3 por minuto no máximo.
- Câmera da mesa: começa aberta, um movimento `'io'` que leva até o detalhe (marca-texto), e segura.

## 8. Som

- Um efeito por coisa que acontece na tela, baixo, com o transiente no quadro exato.
- Três cliques de letra alternando, nunca o mesmo duas vezes seguidas.
- Whoosh com o pico no meio do pan; efeito final com o fim do arquivo no último quadro.
- Níveis por vaga (`motor/vagas.py`), já aprovados. Se for mexer, comece abaixando.
- Trilha: ~16 dB abaixo da voz durante a fala (ducking automático). Final em −14 LUFS, pico até −1,2 dBTP.
- Trilha antes do roteiro: o ápice dela perto do pico emocional da fala.

## 9. O que não fazer

| Nunca | Faça |
|---|---|
| Flash P&B de 1 quadro no corte | corte seco puro |
| Zoom de entrada ou borrão na troca de plano | movimento só depois do corte |
| Câmera suavizada atravessando o corte | interpolação presa ao plano |
| Enquadramento novo 1 quadro antes da imagem | quadro do corte medido com o leitor do render |
| Rosto deslocado para abrir espaço de texto | trava de cabeça; plano fechado centraliza |
| Fonte padrão sem tracking | tracking negativo e lock-up apertado |
| Glow escuro atrás da letra | halo da cor da letra |
| Contorno grosso com brilho sobre a pessoa | ~1 px, sem brilho |
| Efeitos sonoros altos | começar baixo |
| Texto em cima e embaixo ao mesmo tempo | um bloco de cada vez |
