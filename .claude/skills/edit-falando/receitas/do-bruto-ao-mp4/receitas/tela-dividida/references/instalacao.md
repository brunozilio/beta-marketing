# Instalação e máquina

A receita não instala nada sozinha. Quem instala é o **kit** (`../../../instalar.sh`, que chama `comum/instalar.sh`; a pasta `comum/` não está nesta cópia): um ambiente único com Python 3.11, ffmpeg, Node, Playwright com Chromium, o modelo de transcrição e, no modo completo, PyTorch e o SAM 2.1 com os pesos. Para instalar, a pessoa pede ao Claude: "instala o kit". Peça o ok dela antes de cada download.

Depois de instalado:
1. O instalador copia o kit para `~/.claude/skills/edit-falando/`.
2. Rode `TD verificar` (ver `../RECEITA.md`). Última linha: `PRONTO: modo rápido` ou `PRONTO: modo rápido e premium`.

## Modos do kit e da skill

| Kit instalado em | A skill roda |
|---|---|
| modo leve (qualquer Mac Apple Silicon ou PC com Windows 10/11) | só o modo rápido |
| modo completo (Apple Silicon com 16 GB, ou PC com placa NVIDIA) | rápido e premium |

Nada da skill depende de qual `python3` está no PATH: o lançador `td` usa o Python do kit. Fora do kit, ele procura um Python que tenha numpy e OpenCV e avisa se não achar.

## Onde ficam os dados entre vídeos

Perfil (`perfil.json`), histórico do sorteio (`historico.json`) e sons pessoais (`sfx/`) ficam em `~/.edit-falando/dados/tela-dividida/`. Para trocar a pasta: variável `TELA_DIVIDIDA_CASA`. Quem edita em dois computadores tem dois históricos: o sorteio não sabe o que o outro computador já usou.

## Tempos medidos (MacBook Pro M1 Pro, 8 núcleos, 16 GB, modo rápido)

Vídeo de 30,7 s (bruto de 39 s com pausas e um falso começo), saída 1080x1920, render com 2 processos, máquina dividida com outras tarefas pesadas (carga média de 8 a 23). O mesmo plano de cenas serviu para os dois formatos:

| Etapa | Vertical 1080x1920 30 fps (921 quadros) | Horizontal 1920x1080 25 fps (765 quadros) |
|---|---|---|
| Sugerir corte (transcrição medium) | 32 s | 35 s |
| Aplicar corte | 15 s | 10 s |
| Criar projeto (transcrição large-v3 na CPU) | 36 s | 32 s |
| Esboço, sorteio e conferência do plano | 1 s | 1 s |
| Quadros de revisão (51) com folha | 9 s | 8 s |
| Som (efeitos) | 6 s | 5 s |
| Render (2 processos) + codificação final | 272 s (239 + 29) | 266 s (228 + 33) |
| Folha do vídeo final | 22 s | 25 s |
| **Total de máquina** | **~6 min 30 s** | **~6 min 25 s** |

Na conta por segundo de vídeo: ~13 s de máquina por segundo de vídeo, e o render sozinho ~8 s por segundo. Um teste anterior com 18,8 s deu ~4 min 25 s (vertical) e ~3 min 20 s (horizontal).

O tempo do Claude escrevendo o plano e revisando a folha não está na tabela. O plano deste vídeo tem ~1.200 letras (7 cenas). Render com mais processos ou com a máquina livre ainda não foi medido.

Modo premium (medido em 4 s de vídeo 1920x1080 a 25 fps, 100 quadros, mesma máquina):

| Etapa | Por quadro | Para 19 s a 25 fps (470 quadros) |
|---|---|---|
| SAM 2.1 large (placa do Mac) | 1,7 s | ~13 min |
| Refino do recorte | 0,4 s | ~3 min |
| Render (2 processos, 8 subquadros) | 0,64 s | ~5 min (o rápido: 0,22 s por quadro) |

Total do premium para ~19 s: por volta de 20 a 25 min de máquina. Em PC com placa NVIDIA o recorte cai bastante; sem placa de vídeo, use só o rápido.

Disco por vídeo de ~20 s: quadros ~70 MB, final ~40 MB; no premium, mais ~140 MB de máscaras e recortes. Pode apagar `frames/`, `mascaras/`, `cut/` e `out/seg_*` depois de entregar.
