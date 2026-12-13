# QA e entrega

Valide todos, confira textos e áudio, e só entregue pronto. Cada vídeo passa por este QA antes de ir para a pessoa. Se
algo falhar, corrija, re-renderize pela fila e confira de novo. Mande cada vídeo assim que passar, sem esperar o lote.

## 1. Técnico
`bash scripts/qa_video.sh <ID> <saida.mp4> [t1,t2,...]`
- 1080×1920, quadros = `nframes` do config, duração certa, decodifica inteiro;
- `final: -14.0 LUFS | TP ≤ -1.2` no `fazer3.log` e no ebur128;
- áudio 48 kHz estéreo.

## 2. Folhas (`<MEDIA>/<ID>/qa3/rev_*.jpg`, 1 quadro por segundo)
Abra TODAS e cheque:
- **Fundo** é o VÍDEO ORIGINAL (não foto/placa), e a luz muda ao longo do vídeo;
- **nada** cobrindo rosto ou boca, da testa ao queixo;
- **legendas:** na faixa de cima, sem cortar na lateral, sem encostar na próxima, palavra certa no tempo da fala;
- **o "mundo"** de cada frase bate com o significado;
- **CTA:** botão com cursor (ADS) ou painel de comentário (FEED);
- **logo oficial** visível no fim.

## 3. Zoom (a folha esconde)
A folha 6×2 é pequena demais para os defeitos que mais voltaram. Passe no `qa_video.sh` os instantes de cada herói perto da cabeça e de cada chegada de herói. Confira:
- **Coroa:** o herói encosta ou se apoia no cabelo? Precisa de ≥ 30 px de folga, salvo intenção ("acopla").
- **Legenda × herói:** a legenda passa por cima do herói na chegada?
- **Recorte:** onde algo passa atrás da cabeça, a borda é seca, sem halo/franja nem pixel? A folha `recorte.jpg` pega 6 quadros do `pessoa_quadros.json`.
- **UI do FEED:** o painel cobre a testa?
- **Quadro a quadro em transições suspeitas:**
  ```bash
  ffmpeg -ss T -i v.mp4 -vf "select='lt(n,8)',crop=...,tile=4x2" -frames:v 1 x.jpg
  ```

## 4. Voz e trilha
- Confira o `PITCH` quando houver: meça o f0 nos trechos ou ouça.
- Trilha sem buraco no começo, drop na virada e fim junto da última palavra.

## 5. Entrega
- **Nomes:** `<Marca>_AD_<ID>_<apelido>_<VERSAO>.mp4` em `.../ADS/` e `<Marca>_FEED_...` em `.../FEED/`. A VSL vai numa pasta `VSL/` separada.
- **Versões novas** substituem as antigas no mesmo nome. As anteriores aprovadas ou reprovadas vão para `_versoes_anteriores/` só quando a pessoa aprovar a nova.
- **Drive:** só com ok explícito da pessoa. `rclone copy <pasta de entrega> <remote>:<ADS|FEED|VSL> --drive-root-folder-id <id da pasta>`. Não apague o que já está lá.
- **Envio:** mande cada vídeo à pessoa (caminho completo do arquivo) com uma legenda curta dizendo o que mudou, e peça a aprovação: AskUserQuestion na conversa principal, bloco `APROVAÇÃO:` se estiver rodando como subagente.
- **Registro:** mantenha um `LEIA-ME.md` na pasta de finais (o que é cada arquivo e pendências) e um HANDOFF com fila, logs e próximos passos, caso a sessão troque.

## Fila de render (regras)
- **Um render por vez.** A `fila.sh` serializa. Encadeie filas esperando o `FILA_FIM` da anterior.
- **Nunca** dispare `fazer.sh` manual de um ID que está numa fila. Os dois escrevem o mesmo `render3.mov` e o arquivo sai corrompido.
- **Edição durante a fila:** o vídeo que já começou usa os arquivos antigos. Edite e re-enfileire.
- **Tempos (RTX 4070 SUPER):**
  - render ≈ 0,5–0,7 s/quadro (40 s de vídeo ≈ 9–12 min);
  - recorte HD ≈ 35–45 min por vídeo a 2160×3840 e ≈ 15 min a 1440×2560;
  - Blender ≈ 30 s–3 min por sequência.
