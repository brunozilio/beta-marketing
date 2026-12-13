---
name: render-local
description: Roda render e processamento pesado de vídeo na máquina local (ffmpeg para encode e filtros, scripts com muitos processos, Blender na GPU local, motion pelo render.sh da receita), com no máximo 8 processos ao mesmo tempo, uma fila por projeto, trabalho longo em segundo plano com log e checkpoint, disco até 50% e conferência do que saiu. Use antes de qualquer render, encode, exportação, Blender, motion por código ou script pesado, e quando disserem "renderiza", "exporta o final", "o processo foi morto", "Killed", "código 137", "acabou o disco", "o render tá lento".
---

# Render local

Todo render e processamento pesado de vídeo roda na máquina local. Esta skill diz como rodar cada trabalho sem derrubar a máquina (no máximo 8 processos, uma fila por projeto, memória, disco), como acompanhar trabalho longo, o que fazer quando um processo morre e como conferir o que saiu.

## Regras locais

- **No máximo 8 processos de ffmpeg ou workers ao mesmo tempo** (`concurrent.futures` com `max_workers<=8`, `xargs -P 8`, `-threads 8` no ffmpeg pesado), lendo e fechando a saída de cada um. Nunca abrir centenas de ffmpeg de uma vez: isso enche o disco e a RAM e derruba a máquina inteira.
- **Uma fila de render por vez por projeto**: uma edição renderizando por vez; a próxima espera a anterior terminar (R98).
- **Trabalho longo em segundo plano**: comando que pode passar de 1 a 2 minutos roda em segundo plano com log próprio; trabalho que pode passar de ~20 min roda em segundo plano com log e checkpoints, acompanhado pelo fim do log (`PRONTO:` ou `ERRO:`), e continua do último checkpoint se cair. Esperar com `wait <pid>` ou `job wait`, nunca `while pgrep -f` (R120).
- **Memória**: processo morto por memória ("Killed", código 137) não se repete igual. Reduza o paralelismo (menos workers, menos threads) ou a resolução por pedaço (renderizar em partes menores e concatenar) e rode de novo (R118).
- **Disco nunca acima de 50% de uso**: antes de baixar um lote grande de material bruto, confira o espaço (`df -h`) e some o tamanho dos brutos ao usado; depois da entrega aprovada, só os finais ficam (R119).
- **No chat**, diga o resultado (o que saiu, duração, onde está), não o comando nem o código de erro.

## Trabalho e comando

| Trabalho | Como rodar na máquina local |
|---|---|
| Encode, corte, concat, filtro de ffmpeg | `ffmpeg <argumentos>`; vídeo longo ou pesado em segundo plano com log (`ffmpeg ... > render.log 2>&1 &`), `-threads 8` |
| Script que abre muitos ffmpeg ou OpenCV (`make_plate.py` e parecidos) | `python3 make_plate.py` com no máximo 8 workers; em segundo plano com log se passar de 1 a 2 minutos |
| Cycles (Blender), sequência de quadros | `blender -b cena.blend -o saida/q_#### -a -- --cycles-device METAL` no Mac (Apple Silicon); `-- --cycles-device OPTIX` (ou `CUDA`) no PC com placa NVIDIA; em segundo plano com log |
| Motion (`motion-premium-kinetic-type`) | `engine/render.sh <part_dir> <MAIN_COMP> [fps]` da receita (no Linux, `versao-servidor-linux/engine/render.sh`); uma parte por vez quando a memória for curta |
| Recorte de pessoa (SAM 2.1 + MatAnyone) | `python scripts/recorte_local.py --video ... --cliques ... --saida ...` da skill `recorte-de-pessoa`, na GPU local |
| Prévia, folha de conferência, 1 quadro solto | `blender -b ... -f N`, `motion-cli render-frame`, `ffmpeg -ss T -i ... -frames:v 1` |

- **Blender** usa sempre a GPU local: Metal no Mac, CUDA ou OptiX no PC. Confira no log a linha do dispositivo; se cair na CPU sem querer, pare e acerte o dispositivo antes de seguir.
- **ffmpeg pesado com teto de memória** (Linux): `systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 nice -n 10 ffmpeg ... -threads 8`. Nada de xfade sobre muitos trechos 4K: renderizar partes e concatenar.
- **O render tá lento**: confira se o Blender está na GPU, se não há outra fila do mesmo projeto rodando, se o paralelismo passou de 8 (mais processos que núcleos só disputa) e se o disco tem folga. Velocidade vem de paralelismo dentro do limite e de adiantar a próxima parte enquanto renderiza, nunca de pular conferência.

## Conferir o que saiu

Toda saída passa por `ffprobe` (codec, resolução, número de quadros, duração) antes de seguir; segmento a segmento antes do concat (R122). Sequência de imagens: conte os arquivos. Blender: abra um quadro e confira a imagem. Motion: o `render.sh` imprime o `ffprobe` da parte; confira a duração contra a composição.

## Regras de infra e render (R117 a R124)

O texto completo está em `references/regras/infra-e-render.md`:

- R117. Render roda na máquina local, dentro dos limites.
- R118. Respeitar os limites da máquina (memória, núcleos, código 137).
- R119. Disco nunca passa de 50%.
- R120. Trabalho longo em segundo plano, com checkpoint.
- R121. Trabalho em pasta durável.
- R122. ffmpeg e montagem sem perder quadro.
- R123. Baixar sem contornar bloqueio.
- R124. Subir arquivo grande com conferência.

## Arquivos desta skill

- `references/regras/infra-e-render.md`: as regras R117 a R124 por inteiro (render local, limites da máquina, disco, trabalho longo, pasta durável, ffmpeg sem perder quadro, download e upload).
- `references/ferramentas-e-ambiente.md`: onde o trabalho roda, o acervo de mídia, programas instalados, troca de receitas do Windows para Linux, o que cada receita precisa, conectores e nomes das chaves.
