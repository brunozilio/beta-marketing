# Edição azul com Blender: porte para Linux sem NVIDIA

Esta pasta não é uma segunda receita. As regras e o fluxo são os de `receitas/azul-com-telas-3d.md`; aqui ficam só os
arquivos do motor trocados para rodar num servidor Linux (ou em qualquer máquina sem placa NVIDIA).

## Como usar

1. Monte o motor como manda a receita (passo 2, "Montar o projeto do motor").
2. Sobreponha os arquivos desta pasta nos mesmos caminhos dentro de `<projeto>/_EDIT/motion/`:
   ```bash
   SV=".claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/versao-servidor-linux/motor"; M="<projeto>/_EDIT/motion"
   cp -r "$SV"/eng/. "$M/eng/" && cp -r "$SV"/blender/. "$M/blender/"
   ```
3. Defina as variáveis de ambiente:
   - `AZUL_PY`: o Python do motor usado pelas filas (padrão `python3`);
   - `AZUL_BLENDER`: o executável do Blender;
   - `AZUL_ROTO_PY`: o Python do recorte (padrão `python3`).
4. Render pesado (Blender, encode longo) roda na máquina local pela skill `render-local`: em segundo plano com log,
   no máximo 8 processos ao mesmo tempo.

## O que muda em cada arquivo

| Arquivo | Mudança |
|---|---|
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/blender/lib3d.py` | Cycles na CPU e denoiser OpenImageDenoise (sem OptiX) |
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/api.py` | caminhos com `os.path.join`, Blender por `AZUL_BLENDER`, recorte por `AZUL_ROTO_PY` |
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/cam.py` | zoom base 1,0 para o cenário `estudio` |
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/render.py` | encode libx264 `-preset medium -crf 14` no lugar do NVENC |
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/mix.py` | caminho da skill sem barra invertida |
| `receitas/azul-com-telas-3d/versao-servidor-linux/motor/eng/fecha.sh`, `fila.sh`, `video_fila.sh` | Python por `AZUL_PY` |
