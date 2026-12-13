# Corte e ritmo

## Corte por waveform (fala x silêncio)
- Fala e silêncio saem da **energia do áudio** em janelas de 10 ms, não dos tempos do Whisper (que erram 0,1 a 0,3 s e esticam palavra por cima de pausa). Limiar: 8 dB acima do ruído de fundo ou 30 dB abaixo da fala alta, o que for maior.
- **Reels/social:** pausa acima de 0,45 s vira respiro de 0,15 s (0,07 s depois da última palavra, 0,08 s antes da próxima). Começo: 0,12 s antes da primeira palavra. Fim: 0,6 s depois da última.
- **Podcast inteiro:** respira mais. Só encolhe pausa acima de 1,0 s, e deixa 0,45 s.
- **Falso começo e tomada repetida:** fica sempre a **última tomada completa**. Onde o Whisper "engoliu" a repetição, transcrever cada trecho sozinho.
- Vícios ("ééé", "hã", "hum", "tipo" e "né" soltos): opcionais. Só saem se atrapalham o ritmo.
- Emenda de áudio sempre com micro fade de 10 ms (sem estalo).

## Troca de plano
- **Corte seco.** Sem flash P&B de 1 quadro (parece drop de frame), sem blur, sem wipe e sem punch-in de entrada no corte. O movimento vem depois: deriva lenta, pan lateral Easy Ease com motion blur.
- **Jump cut** (mesma câmera dos dois lados da emenda): alterna o zoom 1,00 / 1,12 para disfarçar. No podcast 16:9 é 1,00 / 1,08.
- A interpolação da câmera virtual fica **presa ao plano**: suavizar a posição atravessando um corte faz a câmera pular dentro de um quadro e gera um borrão duplicado antes do corte.

## Gramática da "mesa de provas" (referência medida quadro a quadro)
- A câmera **ataca e congela**: 35% do tempo com 0 px de deriva. Movimento `v(t) = v0·e^(−3,73t)`. Chicote com pico de 27% da altura num quadro para trocar de assunto; deslize de 5% por baixo de uma frase.
- **Corte com puxada de foco**, nunca dissolve: 2 quadros desfocando com aberração cromática de 0,4% da altura, o corte, 3 a 4 quadros focando (~0,4 s).
- **Texto 2 a 5 quadros antes** da palavra falada, corte seco sem fade.
- Ritmo: 9,3 cortes/min nessa referência. Buraco de ~15 dB no som meio segundo antes de cada corte grande.

## Nunca
- **Nunca desacelerar um clipe** para o plano durar mais (fonte 24 fps a 0,3x repete cada quadro 4 vezes e trava). Se precisa durar, corte para outro plano. Conferir com `mpdecimate` (quadros únicos / total).
- Cena não é frame parado: todo plano gerado tem câmera viva e ação.
