# Instalação numa máquina nova

O motor roda em Windows com GPU NVIDIA (testado na RTX 4070 SUPER 12 GB) e no Mac Apple Silicon. O recorte SAM 2.1
pede ≥ 8 GB de VRAM (ou memória unificada). Os scripts escolhem sozinhos pela plataforma: ANGLE d3d11/metal/vulkan no
`run.mjs`, VideoToolbox no Mac e NVENC com NVIDIA no encode, torch em CUDA, MPS ou CPU, Cycles em OptiX, CUDA ou Metal.
No Mac o recorte roda em MPS/CPU, mais lento; `--engine rvm` é o mais leve.

## 1. Programas

| Programa | Versão | Para quê |
|---|---|---|
| Node.js | 20+ | motor (`run.mjs`) |
| FFmpeg + ffprobe no PATH | 7+ com `rubberband` e `h264_videotoolbox` (Mac) ou `h264_nvenc` (NVIDIA) | quadros, mux, mix (voz afinando usa `rubberband`) |
| Python | 3.11 | scripts |
| Blender | 5.x (testado 5.2 LTS) | heróis 3D (Cycles em OptiX, CUDA ou Metal) |
| Git Bash (Windows) | qualquer | os `.sh` |

## 2. Área de trabalho

```bash
bash .claude/skills/edicao-premium-3d/receitas/showreel-toda-palavra-visual/scripts/instalar.sh C:/Edits/showreel
```

O script também copia `assets/`, `projetos_exemplo/` e `local.json.exemplo`, que não vêm nesta skill (ver "O que não vem
nesta skill" em `receitas/showreel-toda-palavra-visual.md`). Rode numa cópia de trabalho da receita com esses itens da pasta
de ativos ao lado de `motor/`; sem eles, o script para. Monte também o `motor/core.js` a partir das duas partes.

O script:
- copia `motor/`, `scripts/`, `blender/`, `assets/` e `projetos_exemplo/`;
- cria `projects/`;
- roda `npm install` (three 0.186.1 + playwright 1.63.0) e `npx playwright install chromium`;
- cria `local.json` a partir do exemplo.

Edite o `local.json`:

```json
{
  "showreel_media": "D:/SHOWREEL",
  "py_gpu": "<python.exe do venv da GPU>",
  "py_mp":  "<python.exe do venv do MediaPipe>",
  "blender": "<executável do Blender; padrão: blender no PATH ou /Applications/Blender.app/Contents/MacOS/Blender>",
  "rvm_model": "<caminho do rvm_resnet50_fp32.onnx>"
}
```

- **`showreel_media`:** num disco com espaço. Cada vídeo ocupa 2–4 GB: quadros, recortes e `render3.mov` em ProRes.
- **Conferir:** `python C:/Edits/showreel/scripts/sr.py` mostra tudo e avisa se falta chave.

## 3. Python da GPU (`py_gpu`)

Um venv com:
- torch (CUDA cu124/cu128 na NVIDIA; no Mac o build padrão, com MPS) e torchaudio, para o alinhamento forçado MMS_FA (CUDA ou CPU);
- `sam2` (SAM 2.1 hiera-large; baixa os pesos do Hugging Face na 1ª vez);
- `onnxruntime-gpu` e `opencv-python`, `scipy`, `soundfile`, `numpy`, `pillow`, `requests`;
- `mediapipe`, para o rosto. Se não instalar no mesmo venv, crie outro e aponte `py_mp` para ele.

```bash
py -3.11 -m venv <venv>
<venv>\Scripts\pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu124
<venv>\Scripts\pip install onnxruntime-gpu opencv-python scipy soundfile numpy pillow requests mediapipe huggingface_hub
<venv>\Scripts\pip install "git+https://github.com/facebookresearch/sam2.git"
```

**Modelo RVM:** `rvm_resnet50_fp32.onnx`, do release do Robust Video Matting no GitHub (PeterL1n/RobustVideoMatting).
Salve onde o `rvm_model` aponta.

O Python que roda `prep.py`, `trilha.py` e `mix.py` pode ser qualquer um com `numpy`, `opencv-python`, `soundfile` e `requests`.
O mais simples é usar o mesmo venv.

## 4. Chaves (variáveis de ambiente, nunca em arquivo)

| Chave | Para quê |
|---|---|
| `ELEVENLABS_API_KEY` | transcrição palavra a palavra (Scribe). Sem ela, o `prep.py` para na etapa `palavras` |
| `EPIDEMIC_API_KEY` | só para baixar trilha pelo `baixar_trilhas.py`. Também dá para usar o MCP da Epidemic ou baixar manualmente |

No Windows: `setx ELEVENLABS_API_KEY "..."` e abra um terminal novo.

## 5. MCPs úteis no Claude Code (opcionais)

- **Geração de imagem e vídeo:** a ferramenta conectada por MCP, com Meta Muse Images 1.0 para a placa limpa e as reiluminações do quarto, e Seedance nos planos de IA da VSL. Sem ela, diga isso e peça as placas e os planos à pessoa.
- **Epidemic Sound:** busca e download de trilhas e SFX.

## 6. Teste rápido do motor (sem vídeo)

1. Copie um exemplo: `cp -r projetos_exemplo/C017A projects/C017A`.
2. Prepare um vídeo qualquer com `novo_projeto.sh`.
3. Rode `node run.mjs C017A stills 1.0`.
   - O log precisa mostrar a GPU (`NVIDIA` no Windows, `Apple` no Mac).
   - Se aparecer `SwiftShader`, a GPU não foi usada: atualize o driver ou confira os flags no `run.mjs`.
