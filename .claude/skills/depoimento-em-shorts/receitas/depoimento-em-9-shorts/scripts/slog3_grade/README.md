Cópia de referência da cor S-Log3 com o look aprovado "1 · SEP V2" (FX3 + FX3A, interior de igreja, luz de LED).
Copie esta pasta para `<root>/_EDIT/grade/`, extraia quadros sincronizados de 16 bits em `grade/src/` (matriz BT.709, ver
o passo 1 da receita `depoimento-em-9-shorts.parte-1.md`) e adapte os dados do projeto antes de rodar qualquer coisa:
- `measure.py`: caixas SKIN por quadro e câmera
- `measure_anchors.py`: caixas ANCH (parede, cadeira, camisa) por pessoa e câmera
- `opts.py`: WB da CAM B, TINT por pessoa, TARGET dos rostos, KEYS
- `stills.py`: ROWS, caixas WALL
Ordem: `measure.py` -> `measure_anchors.py` -> `opts.py` (resolve a exposição por pessoa x câmera no rosto) -> `stills.py`
(prints A|B com o acabamento; mande e peça o ok) -> `bake.py <opção>` (cubos + conferência com ffmpeg lut3d) -> copie para
`LUT/SEP/` (pasta de LUTs do Resolve) com nome novo. O cubo do CST vai nesta pasta como `cst_slog3_sg3c_to_709.cube` (ou aponte `CST_CUBE`).

IMPORTANTE (faixa): a receita aqui trabalha com P = (code-64)/876 (quadros extraídos com in_range=tv). O XAVC HS S-Log3 da
Sony FX3/FX3A vem marcado como faixa FULL, então o Resolve alimenta o LUT com P = code/1023: mantenha `RESOLVE_FULL = True`
no `bake.py` (remapeamento de entrada), senão o render sai mais chapado que os prints. Confira a marcação de cada câmera nova:
`ffprobe -show_entries stream=color_range`.
