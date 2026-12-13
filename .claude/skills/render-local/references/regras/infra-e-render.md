# Regras: infra e render (R117 a R124)

Fazem parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Comando de cada trabalho
no `SKILL.md` desta skill (`.claude/skills/render-local/SKILL.md`); programas e instalação em
`references/ferramentas-e-ambiente.md`.

---

**R117. Render roda na máquina local, dentro dos limites.**
Todo render, encode e exportação, filtro pesado, LUT, escala, junção, Blender (Cycles), motion, recorte de pessoa e script
que roda muitos ffmpeg roda na máquina local: `ffmpeg` direto, o script com no máximo 8 workers, Blender na GPU local
(Metal no Mac, CUDA ou OptiX no PC), motion pelo `render.sh` da receita e recorte de pessoa pelo `recorte_local.py` da skill
`recorte-de-pessoa`. No máximo 8 ffmpeg ou workers ao mesmo tempo, lendo e fechando a saída de cada um; uma fila de render
por vez por projeto. No chat, nunca citar o comando ou o código de erro: só o resultado.

**R118. Respeitar os limites da máquina.**
Passou da memória da máquina, o sistema mata o processo (código 137, "Killed"): não repetir igual; reduzir o paralelismo
(menos workers, `-threads` menor) ou a resolução por pedaço (renderizar em partes menores e concatenar). Em script, usar
como número de processos o mínimo entre 8 e os núcleos livres, nunca `os.cpu_count()` cru. O motion com placa 4K + B-roll
4K pesa muito: render num processo só, um reel por vez. ffmpeg pesado com teto de memória e `-threads 8`; nada de xfade
sobre muitos trechos 4K (renderizar partes e concatenar).

**R119. Disco nunca passa de 50%.**
Teto de 50% do disco da máquina local (ler o "Used" do `df -h /` contra o tamanho total, não só a porcentagem). Antes de baixar brutos, somar o tamanho
deles ao usado; passando do teto, baixar só o que o vídeo usa ou avisar a pessoa. Bruto 4K de câmera vira intermediário
H.264 `-crf 14` na mesma resolução e o original sai do disco quando o intermediário estiver conferido (o original continua
no Frame.io). Trabalhar na pasta da tarefa; depois da entrega aprovada, apagar brutos e intermediários e
guardar só os finais.

**R120. Trabalho longo em segundo plano, com checkpoint.**
Comando que pode passar de 1 a 2 minutos roda em segundo plano com log próprio e é acompanhado pelo fim do log (`PRONTO:`
ou `ERRO:`); trabalho que pode passar de ~20 min roda em segundo plano com log e checkpoints idempotentes (pelo `job`, onde houver), e continua do último checkpoint se
cair, nunca do zero. Esperar com `wait <pid>` ou `job wait`, nunca `while pgrep -f "<texto>"` (casa com o próprio shell e
não termina). Enquanto roda, adiantar a próxima parte: velocidade vem de paralelismo, nunca de pular conferência.

**R121. Trabalho em pasta durável.**
Projeto, versões e finais ficam numa pasta de trabalho durável (a do cliente e da tarefa), nunca só em pasta temporária de
sessão; temporário só dentro da pasta do pedido (`$P/tmp/`). Apagar só dentro das pastas de trabalho do pedido; brutos,
finais e entregas nunca se apagam no meio.

**R122. ffmpeg e montagem sem perder quadro.**
Validar cada item com `ffprobe` antes do concat (ffmpeg morto no meio deixa `.mov` truncado) e contar os quadros de cada
segmento. `image2pipe` + `tmix` perde quadros calado: `-reinit_filter 0` e `format=rgb24` no começo do `-vf`. Áudio 0,1 s
mais curto + `-shortest` perde 3 quadros: `apad` e `-t` explícito. `overlay` com `enable=between(n,a,b)` encerra 1 quadro
antes. Grão sem estourar o arquivo: `noise=c0s=5` + crf 18 + `-maxrate 30M -bufsize 60M`. Chromium para render:
`--force-color-profile=srgb --disable-lcd-text --font-render-hinting=none`, `font-display:block` e `document.fonts.load`
antes do primeiro quadro.

**R123. Baixar sem contornar bloqueio.**
YouTube no servidor só pelo `yt-baixar` (sai por outra rede); áudio primeiro para escolher os
cortes; código 3 = parar, avisar em uma linha e pedir o arquivo no Drive. Pexels que pede verificação humana e qualquer
serviço que bloqueia download a partir do servidor: pedir o arquivo, nunca contornar. Link do Google Drive nunca pelo
navegador: acesso direto da conta da agência ou pedir que compartilhem a pasta.

**R124. Subir arquivo grande com conferência.**
Drive pelo `rclone` com `--drive-root-folder-id`; arquivo grande com `--drive-chunk-size 512M` e `--transfers 3` (chunks
pequenos travaram em 0 B/s); sempre `rclone check` (MD5) depois; nunca `rclone link` (deixa público). Frame.io: versão nova
na MESMA pasta do original, empilhada como versão (conferir o selo V2 e os comentários na V1); o conector de API do
Frame.io recusa a conta, então usar o navegador logado da conta de edição.
