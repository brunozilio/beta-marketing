# Ferramentas e ambiente do editor

O que cada receita precisa instalado, onde ficam as coisas no computador, como renderizar na máquina local, os limites da máquina e
as chaves (só os nomes: valor de chave nunca vai para arquivo, chat ou log). Regras de infra em
`references/regras/infra-e-render.md` (R117 a R124).

## 1. Onde o trabalho roda
- **Máquina Linux sem placa de vídeo:** serve para montar, cortar e renderizar ffmpeg; Blender e recorte de pessoa ficam
  lentos (prefira uma máquina com GPU).
- **PC Windows do editor:** RTX 4070 SUPER. A maioria das receitas usa o que ele tem (NVENC, OptiX, CUDA, DaVinci
  Resolve); no Linux, use a tabela da seção 4. **Mac M1 Pro:** onde a `edit-falando` e a tela dividida foram medidas.
- **Render:** todo render e processamento pesado roda na máquina local, pela skill `render-local` (seção 5).

## 2. O acervo de mídia no computador
- O acervo fica em `acervo/` na raiz do projeto (ou aponte a variável `ACERVO_EDITOR` para onde ele estiver; se faltar,
  pergunte à pessoa). Conteúdo: `luts/` (LUTs aprovados por pessoa e câmera), `cor-base/` (conversão S-Log3 → 709 e referências de
  cor), `sfx-biblioteca/` (165 SFX com `sfx_index.json`), `trilhas-registro/` (`registrar.py` e `trilhas_usadas.json`),
  `scripts-comuns/` (alinhamento forçado, corte pela forma de onda, QA, SAM, receita Fireside), `assets-das-skills/`,
  `referencias-qg-video/`, `<pasta do kit do editor>/`.
- **Assets grandes fora das skills:** nas receitas com `ASSETS-NO-ACERVO.md`, rodar `bash restaurar_assets.sh` de dentro
  da pasta da receita antes de renderizar: `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/`
  (sequência de vidro `assets/3d/glass`) e `.claude/skills/edit-falando/receitas/falando-premium-emocional/` (props de
  papel `assets/props` e a trilha de exemplo `exemplos/<exemplo>/musica/trilha.wav`). O script copia sem sobrescrever.
- **Arquivos que faltam:** `.claude/skills/tela-dividida/receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md` lista 13 SFX que não puderam ser lidos na origem
  (ativa, boom, certo, clique, estalo, fim, holo, impacto, pop, pop2, reverso, snap, whoosh). Até alguém copiá-los, use
  arquivos reais do Epidemic ou da `sfx-biblioteca` nas mesmas vagas e acerte o nível pelo índice; nunca sintetize (R68).

## 3. Programas no servidor
| Para | Use |
|---|---|
| ffmpeg / ffprobe | build estática com libx264, libx265, zscale, lut3d, loudnorm, libass |
| Python de mídia | venv de mídia (librosa, torch CPU, torchaudio, faster-whisper, opencv, pyloudnorm, elevenlabs, playwright, soundfile, scipy); modelos baixados localmente, com `HF_HUB_OFFLINE=1`; ler o WAV 16 kHz mono com soundfile e passar o array ao faster-whisper (o caminho direto quebra no PyAV) |
| Blender | 5.2.2; Cycles na GPU local (Metal no Mac, CUDA ou OptiX no PC); no servidor sem placa, só na CPU |
| motion | `motion-cli` 0.24.1 |
| Node | `/usr/local/bin/node` |
| yt-dlp | YouTube a partir do servidor só pelo `yt-baixar` (R123) |
| Drive | `rclone` (remotos `zimdrive:` e `gdrive:`, com `--drive-root-folder-id`) |
| Trabalho longo | `job start <nome> --notify -- …`, `job wait <nome> --timeout 600`, `job status`, `job resume` (R120) |
| Exportação final do fluxo do Editor de Vídeo | `final-export <in.mp4> [base] [--h264]` (HEVC hvc1 30 fps + AAC; `--h264` grava a cópia para portal e Metricool) |

## 4. Tabela de troca (receitas escritas no Windows com RTX 4070 → servidor Linux)
| Na skill | No servidor |
|---|---|
| `h264_nvenc`, `-hwaccel cuda` | `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p` (entrega é 1080; a CPU dá conta) |
| Chromium com `--use-angle=d3d11 --enable-gpu…` | tirar essas flags; headless padrão; renderizar quadros em vários processos |
| faster-whisper em CUDA | `device="cpu", compute_type="int8"` (ou ElevenLabs Scribe); a borda continua sendo a forma de onda |
| MMS_FA "na GPU" | o mesmo `alinhar.py` com torchaudio na CPU |
| SAM 2.1 ou RVM (recorte de pessoa) | `recorte_local.py` da skill `recorte-de-pessoa` (no servidor sem placa roda na CPU, lento; preferir máquina com GPU) |
| Blender OptiX | Cycles na CPU no servidor sem placa; sequência longa numa máquina com GPU (Metal no Mac, CUDA ou OptiX no PC) |
| DaVinci Resolve: montagem e render | ffmpeg com trim exato por quadro + concat |
| DaVinci Resolve: cor (still ou LUT da pessoa) | `lut3d=file=<LUT da pessoa>.cube` (FX3 S-Log3: `zscale` do range antes do LUT) |
| Voice Isolation + Dialogue Leveler | ElevenLabs `isolate_audio` (ou demucs) + `acompressor`/`dynaudnorm` + `loudnorm=I=-14:TP=-1:LRA=11` |
| Fontes `C:\Windows\Fonts\segoe*` | Inter (vem nas skills) |
| `C:\Edits\...` | a pasta da tarefa e o acervo |
| `.bat` / `.ps1` | bash |

As receitas `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/` e
`.claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/` já trazem o porte pronto em `versao-servidor-linux/`
(`.claude/skills/direcao-de-video/references/roteamento.md`, seção 4).

## 5. Render local
Manual completo: `.claude/skills/render-local/SKILL.md`; regras R117 a R124 em `references/regras/infra-e-render.md`.

| Trabalho | Como rodar |
|---|---|
| encode, corte, concat, filtro de ffmpeg | `ffmpeg <argumentos>` (`-threads 8`; vídeo longo em segundo plano com log) |
| script com muitos ffmpeg ou OpenCV | o próprio script com no máximo 8 workers (`max_workers<=8`, `xargs -P 8`) |
| Blender (Cycles), sequência | `blender -b cena.blend -o saida/q_#### -a -- --cycles-device METAL` (Mac) ou `OPTIX`/`CUDA` (PC com NVIDIA), em segundo plano com log |
| motion | `engine/render.sh <part_dir> <MAIN_COMP> [fps]` da receita (no Linux, o de `versao-servidor-linux/`) |
| recorte de pessoa | `python scripts/recorte_local.py --video ... --cliques ... --saida ...` da skill `recorte-de-pessoa` |
| prévia, folha, 1 quadro | `blender -b … -f N`, `motion-cli render-frame` |

- Toda saída passa por `ffprobe` (codec, resolução, quadros, duração) antes de seguir; sequência de imagens: contar os
  arquivos; Blender: abrir um quadro e conferir (R122).
- `motion-premium-kinetic-type`: `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/versao-servidor-linux/engine/render.sh`
  divide a parte em pedaços renderizados ao mesmo tempo (até 4 renders na máquina, travas em `/tmp/motion-slots`) e junta
  sem reencode; pode ser chamado para várias partes de uma vez.

## 6. Limites e disco
- 32 GB de RAM e 16 núcleos por caixa de agente; código 137 = reduzir o paralelismo ou a resolução por pedaço, não repetir
  igual. No máximo 8
  ffmpeg ou workers ao mesmo tempo (`concurrent.futures` com `max_workers<=8`, `xargs -P 8`), lendo e fechando a saída de cada
  um. ffmpeg pesado com teto de memória: `systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 nice -n 10 ffmpeg
  … -threads 8`.
- Disco nunca acima de 50% (no servidor, teto de 439 GB usados; ler o "Used" do `df -h /`). Bruto 4K vira intermediário H.264
  `-crf 14` e o original sai quando conferido. Depois da aprovação, só os finais ficam (R119).
- Uma fila de render por vez por projeto; uma edição renderizando por vez na máquina local (R98).
- Trabalho que pode passar de ~20 min: segundo plano com log e checkpoints, acompanhado pelo fim do log (R120).

## 7. O que cada receita precisa
| Skill | Instalado ou acessível |
|---|---|
| `cortes-de-live` | Python com librosa, soundfile, scipy, matplotlib, rembg (BiRefNet); faster-whisper; Node 22 + Playwright Chromium (motor canvas); FFmpeg; yt-dlp; rclone; MCP do Epidemic; MCP do estúdio de geração (`gerar_imagem` com Muse); `registrar.py` das trilhas; fontes Inter, Gambetta, Geist Mono e a fonte de marca do motor (vêm no motor) |
| `edicao-premium-3d` | Python do motor (OpenCV, PIL, numpy, torch); Blender 5.2 headless; FFmpeg com lut3d; estúdio de geração `editar_imagem` (placas de fundo expandido); Epidemic (`EditRecording` e cia.); navegador para o Pexels; ElevenLabs Scribe; DaVinci (voz Locutor rádio) ou a troca do Linux; fontes Inter, Inter Display e Montserrat (OFL, na skill) |
| `edit-falando` | Python 3.11 + PyTorch (CUDA 12.4 no PC), SAM 2.1 (pesos de ~1,2 GB), faster-whisper large-v3 (~3 GB), MediaPipe 0.10.14, OpenCV, hydra-core; FFmpeg; Epidemic; Muse (recortes de papel sobre verde); `alinhar.py`, `qa_texto_fala.py`, `pod_util.py`, `pod/bordas.py` e `onda.py` (no acervo); fontes Inter Tight, Instrument Serif e Libre Baskerville (OFL, na skill) |
| `motion-premium-kinetic-type` | `motion-cli` 0.24.1 (render pelo `render.sh` da receita); FFmpeg; Python com numpy, OpenCV (YuNet; o modelo vem na skill), Pillow, faster-whisper int8 na CPU; fontes gratuitas instaladas + `fc-cache` + `motion_FONT_DIRS`; os scripts do editor parceiro (`design_v3.py`, `orbit3d.py`, `mix_lee.py`, `qa_*`…) descritos na skill. Plugins e fontes pagos do After Effects (Deep Glow 2, PixDither, CF, Awesome Serif, PP Editorial New) não vêm: avisar e oferecer o build seguro |
| `depoimento-em-shorts` | DaVinci Resolve Studio aberto com o MCP `DaVinci_Resolve` (chamada expira em 60 s); ElevenLabs Scribe; FFmpeg (lut3d, maskedmerge, loudnorm); LUTs Leica e CST S-Log3→709 (na skill e no acervo) e Kodak 2383 do Resolve; acesso ao Frame.io pelo navegador |
| `edicao-premium-3d` | Node 20+ (three, Playwright, Chromium com GPU; sem GPU fica ~10x mais lento); FFmpeg 7+ com rubberband; Python 3.11 com torch + torchaudio (MMS_FA), SAM 2.1, onnxruntime, OpenCV, MediaPipe; modelo RVM; Blender 5.x (trava `b3d.sh`); `ELEVENLABS_API_KEY` e `EPIDEMIC_API_KEY` em variável de ambiente; MCP do estúdio de geração e do Epidemic; `local.json` + `sr.py` por máquina |
| `motion-premium-kinetic-type` | `motion-cli`; Python 3 + Pillow; FFmpeg com libx265; fontes Host Grotesk, Newsreader, Inter Tight, Inter e Geist Mono (Google, OFL) instaladas; sequências Blender (vidro no acervo); `job`; render pelo `engine/render.sh` da receita (no Linux, `versao-servidor-linux/engine/render.sh`) |
| `filme-de-lancamento` | Python com cv2, librosa, faster-whisper, soundfile, requests; ElevenLabs (TTS `eleven_v4`, música, SFX); estúdio de geração `gerar_video` (MAGI-2) e `consultar_geracao`; FFmpeg; fontes Satoshi e a caligráfica da receita (na skill) |
| `edit-falando` | o kit próprio da skill (Python 3.11, ffmpeg 9, Node + Playwright, Chromium, PyTorch, SAM 2.1, Whisper large-v3 ou medium), instalado por `instalar.sh` (Mac) ou `INSTALAR-NO-WINDOWS.cmd`; primeira instalação baixa ~8 GB. Nunca chamar `python3`, `ffmpeg` ou `node` soltos: tudo por `KIT`. O kit NÃO está instalado no servidor Linux: lá precisa de adaptação ou de uma máquina da equipe. Conectores: Epidemic (ou Artlist), Pexels (chave grátis pelo `KIT pexels-chave`) |
| `tela-dividida` | Python com SAM 2 (pesos baixados localmente), Node + Playwright, FFmpeg; HeyGen (MCP remoto, OAuth); Epidemic |
| `motion-premium-kinetic-type` | venv próprio (numpy, Pillow, OpenCV headless, faster-whisper, av < 14; refazer com `uv`); Helvetica Neue se houver (senão a Helvetica da casa); Epidemic |
| avatar do perfil (ficha do cliente) | ElevenLabs (voz GabeV2, `eleven_v4`), HeyGen (avatar ZIM01-48), recorte pelo `recorte_local.py` (`recorte-de-pessoa`), receita de tela dividida, `final-export` |
| avatar de cliente (ficha do cliente) | estúdio de geração (avatar e takes), ElevenLabs v4 com `/with-timestamps`, FFmpeg; a marca do cliente está na ficha |
| `filme-de-lancamento` | Node + Playwright + FFmpeg (interface real capturada), estúdio de geração (imagens), Epidemic; `filme-de-lancamento` traz o template com o logo da casa e as fontes Sora, Manrope e Geist Mono |
| `estudar-referencia` | yt-dlp, FFmpeg com `drawtext`, `tile` e `scdet`, faster-whisper; demucs opcional para separar voz e música |
| `direcao-de-video`, `versoes-e-entrega`, `render-local` | ffmpeg, Blender e o `render.sh` do motion na máquina local, o portal de aprovação, o navegador para o Frame.io e as ferramentas do time de Vídeo descritas nelas |
| `direcao-de-cena-ia` (e o pacote de terceiro `3-filme-com-ia`, se estiver instalado) | só texto; a geração é pelo MCP do estúdio de geração |
| `melhoria-continua-edicao` | nenhuma: grava editando o arquivo da skill com Edit, depois do aceite da pessoa |

## 8. Conectores
- **Epidemic Sound (MCP):** `SearchRecordings`, `SearchSimilarToRecording`, `DownloadRecording` (MP3/WAV, stems),
  `EditRecording` + `PollEditRecordingJob` + `DownloadRecordingEdit` (duração exata, `requiredRegionsAtOffsets`,
  `preferenceRegions AVOID`; link expira), `SearchSoundEffects`, `DownloadSoundEffect`. MCP adicionado no meio da sessão só
  aparece na seguinte. Trilhas e SFX são da licença da conta da agência.
- **Estúdio de geração (MCP):** `gerar_imagem` (Muse `muse-image-1`), `editar_imagem` (proporção sempre explícita), `gerar_video`
  (MAGI-2, Seedance, Kling; `rascunho`, `apenas_cotar`, `chave_de_idempotencia`), `consultar_geracao`, `listar_geracoes`,
  `estimar_custo`. Higgsfield nunca (R126).
- **ElevenLabs:** TTS `eleven_v4`, Scribe (transcrição com eventos de áudio), `isolate_audio`, música e SFX (uma requisição por
  vez: em paralelo volta 429). Efeito gerado não pode ser distribuído solto nem em biblioteca.
- **HeyGen:** MCP remoto com OAuth, créditos do plano (a API cobra à parte); confirmar duração e créditos antes de gerar.
- **DaVinci Resolve:** MCP `DaVinci_Resolve` com o app aberto; `LoadProject` troca o projeto aberto da pessoa: voltar para o
  dele no fim.
- **Frame.io:** o conector de API recusa a conta da agência ("not linked to an Adobe ID"); usar o navegador logado na conta de
  edição, sem outro trabalho no mesmo navegador; versão nova empilhada na mesma pasta (`versoes-e-entrega`).
- **Asana:** tarefas da agência; comentário de entrega com a URL completa do Frame.io.
- **Portal de aprovação da agência:** pela ponte, nunca pelo navegador; reel sobe com o editor marcado e só o vídeo como mídia.
- **Pexels e Mixkit:** B-roll livre; o Pexels pode pedir verificação humana a partir do servidor (pedir o arquivo).

## 9. Chaves (só os nomes)
- `ELEVENLABS_API_KEY` (cofre do projeto `global`), `EPIDEMIC_API_KEY` (variável de ambiente da showreel), chave do Pexels
  (`KIT pexels-chave`), HeyGen (OAuth), login do Frame.io (item do cofre da conta de edição).
- No servidor, a chave entra só dentro do comando (`K=$(vault get global ELEVENLABS_API_KEY)` ou `vault exec <projeto> --
  <comando>`), nunca com `echo`, `cat` ou impressa. No Claude Code, a chave fica em variável de ambiente ou na
  configuração do MCP. Nunca gravar chave em memória, skill, arquivo de projeto ou chat.

## 10. Armadilhas de infra
- `ffmpeg -ss T -i` às vezes cai um quadro antes; contar quadros de cada segmento; `image2pipe` + `tmix` perde quadros;
  `-shortest` corta quadros; validar cada item com `ffprobe` antes do concat (R16, R122).
- `-filter_complex_script` saiu do ffmpeg novo: usar `-/filter_complex arquivo`.
- No Windows, `lut3d` precisa de caminho relativo; OpenCV e MediaPipe não abrem caminho com acento; `taskkill /PID <bash> /T /F`
  para matar uma fila (o TaskStop não mata).
- O Resolve já renderizou um master sem vídeo depois de um teste só de áudio: `ffprobe` em todo master.
- motion: `app.fonts` não existe e a fonte faltando cai em fallback sem aviso (`fc-list` e as linhas `FONT fallback`).
- HyperFrames: nunca 0.9.19 a 0.9.22 (o fade-in some); transform 3D não gera desfoque de movimento (usar x, y, scale e rotation
  2D); `<video>` com `data-start` não pode ficar dentro de wrapper com `data-start`.
- Esperar processo com `wait <pid>` ou `job wait`; `while pgrep -f "<texto>"` casa com o próprio shell e não termina.
- Remote Control não entrega arquivo acima de 30 MB e o upload do chat aceita até 50 MB: recodificar a cópia ou usar o Drive.
