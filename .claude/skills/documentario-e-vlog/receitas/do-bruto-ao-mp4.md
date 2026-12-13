# Do bruto ao MP4 (kit edit-falando)

Um kit, várias receitas, um ambiente. Você olha o pedido e o material, escolhe a receita, segue o arquivo dela e entrega o MP4 conferido. Quem usa é a equipe da agência: pode falar em termos técnicos, mas em pt-BR e sem travessão.

Caminhos relativos neste arquivo são a partir da pasta `do-bruto-ao-mp4/`, ao lado dele. Nos comandos, `RAIZ` é o caminho absoluto dessa pasta (o caminho completo de `.claude/skills/<skill>/receitas/do-bruto-ao-mp4`, com a skill que você carregou).

## 0. Ambiente
Tudo roda pelo lançador `KIT` = `"$HOME/.edit-falando/kit"` (Windows/PowerShell: `& "$env:USERPROFILE\.edit-falando\kit.cmd"`), que traz Python, ffmpeg 9, Node, Chromium, PyTorch (GPU do Mac ou NVIDIA), SAM 2.1, Whisper large-v3 e, no Mac, Whisper MLX. Nunca chame `python3`, `pip`, `ffmpeg` ou `node` direto.

Primeiro passo de todo trabalho: `KIT verificar --rapido`. A última linha tem de ser `PRONTO: modo completo`.
- Lançador não existe ou `FALTA ALGO`: instale ou repare com `bash "$RAIZ/instalar.sh"` (Mac). A primeira instalação baixa ~8 GB e leva de 15 a 30 min: avise e espere o ok antes. O `instalar.sh` chama `comum/instalar.sh`, que não está nesta cópia do kit, e o instalador do Windows também não: se faltarem, diga isso à pessoa e peça o kit completo.
- O ambiente fica em `~/.edit-falando`, separado de qualquer outra instalação. Não mexa nele à mão.

Projetos ficam em `KIT pasta-projetos` (Mac: `~/edit-falando-projetos`), uma pasta por vídeo, sem acento no nome. Os comandos rodam de dentro da pasta do projeto.

## 1. Qual receita
Antes de escolher, olhe o material (sem abrir arquivo grande): quantos vídeos, duração, se há arquivos só de áudio, orientação.
```
KIT ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,channels -of compact "ARQUIVO"
```

| Material e pedido | Receita | Arquivo |
|---|---|---|
| Uma pessoa falando, bruto curto (até ~3 min), quer reels premium em tela inteira | **edit falando** | `receitas/edit-falando/RECEITA.md` |
| Uma pessoa falando ou avatar, quer motion em cima e a pessoa embaixo | **tela dividida** | `receitas/tela-dividida/RECEITA.md` |
| Duas ou mais pessoas, várias câmeras e/ou microfones, episódio para o YouTube | **podcast: episódio inteiro** | `receitas/podcast/RECEITA.md` |
| Episódio, live, aula ou entrevista longa e quer **cortes** 9:16 | **podcast: cortes** (serve para uma pessoa só também) | `receitas/podcast/RECEITA.md` |
| "Só corta as pausas/erros" de um vídeo de uma pessoa, sem acabamento | edit falando, passos 1 a 4 (entrega `src/cortado.mp4`, mesmo enquadramento do bruto) | `receitas/edit-falando/RECEITA.md` |
| "Só tira os silêncios" de um vídeo longo ou com várias pessoas | podcast: passos 1 a 4 do episódio + render | `receitas/podcast/RECEITA.md` |
| Corte do podcast com acabamento premium (letreiros, texto atrás da cabeça) | podcast `cortes.py premium` → edit falando no bruto gerado | as duas |
| Depoimento com XML para finalizar no Resolve | skill `depoimento-em-shorts` (fora deste kit) | `.claude/skills/depoimento-em-shorts/SKILL.md` |

Pedido ambíguo ("edita esse vídeo") com uma pessoa só: pergunte se é edit falando (tela inteira) ou tela dividida. Com mais de uma pessoa: pergunte se quer o episódio, os cortes ou os dois. Não pergunte o que o material responde.

Abra **só** o arquivo da receita escolhida e as regras que ela indica. Os motores (`motor/*.py`) são grandes: não leia, rode.

## 2. Regras da casa
`regras/README.md` lista os arquivos (corte e ritmo, texto e legenda, som, técnico, podcast). Leia o que se aplica antes de escrever roteiro, escolher cortes ou entregar. Regras de cliente estão na ficha do cliente (memória do Claude Code ou `CLAUDE.md` do projeto): consulte antes de editar para um cliente e não leve a regra de um cliente para outro.

## 3. Ferramentas que as receitas usam
- **Trilha e SFX:** MCP da Epidemic Sound (`SearchRecordings`, `SearchSoundEffects`, `DownloadRecording`), se estiver conectado. SFX por vaga: `sfx/LEIA-ME.md`.
- **B-roll:** Pexels (chave em `KIT pexels-chave`) ou a ferramenta de geração de vídeo conectada por MCP; se não houver, diga isso à pessoa.
- **Avatar e voz:** MCP do HeyGen e do ElevenLabs, se conectados, para a tela dividida.
- **Estudar uma referência** antes de editar: skill `estudar-referencia`.

## 4. Entrega
1. Rode o `conferir.py` da receita e olhe a folha de contato e os quadros dos cortes. Só entregue com `OK` ou com o aviso explicado.
2. Diga onde está o arquivo, a duração, o que saiu no corte e o que a pessoa deve conferir (grafia de nomes, um plano duvidoso).
3. Registre a entrega na memória do Claude Code com o nome do projeto do cliente (não o da pasta).

## 5. Limites conhecidos
- Quem fala sem microfone por pessoa sai dos lábios: no teste sintético acertou 98 a 99%, mas em podcast real quem escuta ri e concorda. Confira a folha do plano.
- Recorte virtual de plano aberto em 1080p amplia até 2x; acima de 2,5x a receita avisa. Para cortes 9:16 de qualquer podcast, câmera fechada por pessoa ou fonte 4K.
- Transcrição na CPU (sem MLX nem NVIDIA) leva ~1,4x a duração do áudio com o large-v3: para podcast longo, rode no Mac com MLX ou no PC gamer.
- A receita de podcast foi testada com material sintético (dois brutos reais montados como podcast, com gabarito). O primeiro podcast real deve ser conferido com atenção na folha do plano.
