# Instalação (Mac ou Windows)

Peça o ok da pessoa antes de cada download. Depois de tudo, rode
`python3 .claude/skills/tela-dividida/receitas/tela-dividida-premium/scripts/verificar.py` (no Windows `python`).
Nesta página, `T` = `.claude/skills/tela-dividida/receitas/tela-dividida-premium`.

## 1. FFmpeg e ffprobe no PATH
- Mac: `brew install ffmpeg` ou os binários assinados de ffmpeg.martin-riedl.de (ffmpeg.zip e ffprobe.zip, conferir o
  SHA256).
- Windows: `winget install Gyan.FFmpeg` (ou o build "full") e confira `ffprobe -version`.

## 2. Node e Playwright
Node 20 ou mais novo. Dentro de `$T/scripts/`:
```bash
npm install
npx playwright install chromium
```

## 3. Python 3.11 (ambiente próprio recomendado)
```bash
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install numpy opencv-python faster-whisper
# PyTorch: Mac -> pip install torch torchvision
#          Windows com NVIDIA -> pip install torch torchvision com o --index-url de CUDA indicado em pytorch.org
pip install "git+https://github.com/facebookresearch/sam2.git"          # no Windows: set SAM2_BUILD_CUDA=0 antes
```
Pesos do SAM 2.1 (large, ~900 MB): baixe pelo repositório do SAM 2 (`checkpoints/download_ckpts.sh`) para a pasta que
o `receitas/tela-dividida-premium/scripts/verificar.py` confere (`~/.cache/tela-dividida/sam2`, ou a pasta em `TELA_DIVIDIDA_SAM2`) (opcional, mais rápido: `sam2.1_hiera_base_plus.pt`, use `--modelo b+`).

## 4. MCPs
- Epidemic Sound (trilha) e HeyGen (avatar) conectados no Claude Code; ver `receitas/tela-dividida-premium/references/audio.md` e `receitas/tela-dividida-premium/references/heygen.md`.

## 5. Assets
- `$T/ARQUIVOS-FALTANDO.md`: estilos, modelo de cena, fontes, ícones e SFX que não vêm com a skill.

## Tempos de referência (vídeo de 33 s, 836 quadros)
| Etapa | M1 Pro (8 núcleos, MPS) | PC com RTX 3070 (estimado) |
|---|---|---|
| Transcrição (faster-whisper medium) | 35 s | ~10 s |
| SAM 2 large no vídeo inteiro | ~40 min | ~8 a 12 min |
| Refinar recorte | ~5 min | ~3 min |
| Render com borrão forte (6 pedaços) | ~30 min | ~20 min (CPU manda) |

Uma VPS de 2 núcleos sem placa de vídeo não aguenta este nível em tempo razoável.
