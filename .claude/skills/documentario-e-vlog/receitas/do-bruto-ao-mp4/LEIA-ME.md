# edit-falando

Editor de vídeo da agência num kit só, para a equipe. Receitas: edit falando, tela dividida,
podcast inteiro (troca de câmera por quem fala) e cortes 9:16 de podcast ou vídeo longo.

## Instalar
- **Mac** (chip Apple, 16 GB): `bash instalar.sh` dentro desta pasta.
- **PC com NVIDIA** (6 GB ou mais): o instalador do Windows não está nesta cópia do kit; peça o kit completo.

Instala um ambiente próprio em `~/.edit-falando` (Python, ffmpeg, Node, Chromium, PyTorch, SAM 2.1, Whisper;
no Mac também o Whisper MLX) e copia o kit para `~/.claude/skills/edit-falando`. A primeira vez baixa ~8 GB.
Rodar de novo é seguro. O `instalar.sh` depende de `comum/instalar.sh`, que não está nesta cópia: sem ele, a
instalação para com `FALTA ALGO`.

## Usar
No Claude Code, abra a pasta do projeto e peça: "edita esse bruto", "faz o edit falando",
"edita o podcast dessa pasta", "faz 5 cortes do episódio", "tira os silêncios desse vídeo".
O mapa que escolhe a receita é `../do-bruto-ao-mp4.md`. Regras medidas: `regras/`.

## Pastas
- `receitas/edit-falando`, `receitas/tela-dividida`: motores validados.
- `receitas/podcast`: motor de podcast (sincronia, quem fala, transcrição, limpeza, plano de câmeras, render, cortes).
- `sfx`: como o kit acha os efeitos sonoros por vaga. `testes`: podcast sintético com gabarito.
