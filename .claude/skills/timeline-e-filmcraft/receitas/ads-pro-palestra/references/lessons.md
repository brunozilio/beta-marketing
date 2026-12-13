# Armadilhas do ADS PRO

## Edição
- Corte dentro de palavra é a reclamação número 1. O fim da palavra no Whisper vem cedo, e prender o corte só nos
  20 ms mais quietos ainda pode cair num vale DENTRO da palavra (fade dentro de palavra se ouve). Para o ponto de saída,
  olhe a tabela de energia e dê +0,1 a 0,2 s depois da palavra; deixe 1 s de sobra pronto para entregar.
- Trechos sobrepostos (fim de um > início do seguinte) repetem 80 ms de fala: junte os trechos contíguos numa faixa só
  de áudio.
- Ganho fixo, não `loudnorm` dinâmico, depois de juntar os cortes (o dinâmico bombeia). Voz a -16 LUFS; o mix final
  fica perto de -14.
- Faça o **decupado primeiro** e espere a aprovação antes de qualquer design se a pessoa pedir ("primeiro separe os
  reels").
- Seja honesto sobre a cobertura: se perguntarem "esses são os melhores reels?", diga que só os trechos com vídeo e
  transcrição foram comparados e o que ficou de fora.

## Ferramentas
- x264 `malloc failed` em 4K com pouca RAM: veryfast + `rc-lookahead=8:threads=4`; fechar programas pesados (pergunte
  antes).
- faster-whisper com o `av` instalado falha com caminho de arquivo: decodifique com ffmpeg para f32 16 kHz e passe um
  array do numpy.
- OpenCV 5 não traz os dados Haar e o mediapipe sem `solutions`: use SAM 2.1 com pontos à mão para seguir a cabeça (ou
  o YuNet do `receitas/ads-pro-palestra/scripts/track_face_cpu.py` no `motion`).
- O SAM pula para o objeto errado em cabeça pequena e no começo do plano: não use nele nos planos abertos.
- After Effects pela linha de comando (`AfterFX.exe -s "..."`) só roda com o AE aberto; se nenhuma linha aparece no
  log, o script não rodou. `aerender` precisa de nomes de template que existam na instalação (liste com
  `renderQueue.items.add(comp).templates`); não enfileire render se a pessoa disse que não, e tire da fila todo item que
  você criou.
- ExtendScript: a camada de ferramentas pode comer barras invertidas. Nunca escreva regex ou caminho com barra
  invertida no comando; use `String.fromCharCode(92)`.
- Abrir o projeto para inspecionar abre o arquivo no AE da pessoa: nunca feche o AE dela para ele responder.
- O `app.project` do Premiere segue o projeto ativo: confira nome e ID antes de cada escrita, faça backup antes e mexa
  só na sua própria bin.

## Com a pessoa
- "Não renderize nada" quer dizer nenhum render do AE e nenhum quadro de QC: confira pelo log e pela estrutura.
- Não mexa no projeto de referência da pessoa: monte num `.aep` novo ou no projeto que ela indicar, nas suas pastas.
- Diga sempre o que você NÃO fez (sem roto, sem ajuste fino de texto à mão, nada ouvido).
