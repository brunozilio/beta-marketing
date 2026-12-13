# Podcast

## Material
- Cada podcast chega de um jeito. A receita descobre sozinha: arquivo só de áudio = microfone; vídeo = câmera; WAV com canais diferentes = um microfone por canal. Canal de câmera que é microfone de lapela: `--mic "Nome=cam.mp4:0"`.
- **Microfone por pessoa manda.** Com ele, quem fala sai da energia de cada microfone (o vazamento do vizinho fica 15 a 20 dB abaixo) e acertou 100% no teste. Sem ele, sai do movimento dos lábios (98 a 99% no teste sintético; em podcast real, quem escuta ri e concorda, então confira a folha).
- Sincronia pelo áudio (envelope + forma de onda): no teste acertou os três desencontros ao centésimo. Confiança abaixo de 8 = conferir; a culpa costuma ser câmera sem áudio ou áudio de câmera muito ruim (use `--ref`).

## Episódio inteiro (16:9)
- Abre no plano aberto (3 s). Troca para quem fala quando ela fala sozinha por mais de 1 s; interjeição curta não troca.
- Dois falando juntos por 0,8 s ou mais: plano aberto (sem aberto: lado a lado).
- A troca vem 0,1 s antes da voz. Nenhum plano menor que 1,8 s.
- Fala longa (mais de 16 s): entra o aberto ou a reação de quem escuta, alternando.
- Emenda da limpeza no meio do plano: vira troca de câmera se houver uma a até 1 s; senão, zoom de 8% (jump cut disfarçado).
- Câmera com mais de uma pessoa (mesa aberta, mosaico de Zoom) é recortada por pessoa: dentro da área útil (sem tarja) e sem passar do meio do caminho até o rosto vizinho.
- Ampliação acima de 2,5x fica mole: a receita avisa. Prefira câmera fechada ou fonte 4K.
- Entrega com `.srt` ao lado (YouTube). Capítulos: escreva a partir do `conversa.txt` com os tempos do vídeo final (mapeie pelos trechos do `plano.json`).

## Cortes (9:16)
- Bom corte: começa com gancho (pergunta, afirmação forte, número, conflito), fecha a ideia, 20 a 75 s. Não começa no meio de frase, não termina sem ponto. Não repete trecho de outro corte.
- Legenda: 1 a 3 palavras (até 16 caracteres), a palavra falada em destaque, segue uma pessoa só na fala sobreposta.
- Limpeza apertada como o edit falando (0,45 s → 0,15 s).
- Para o acabamento premium (letreiros, texto atrás da cabeça, telas cheias), exporte o bruto 16:9 do corte e rode a receita edit-falando nele.
