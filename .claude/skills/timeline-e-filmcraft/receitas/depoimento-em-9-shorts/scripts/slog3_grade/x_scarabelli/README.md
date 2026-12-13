Variante da cor S-Log3 com o look aprovado SEP V2 (casa branca com luz de janela, FX30 + FX3 anamórficas). Copie para
`<root>/_EDIT/grade/` junto com `slog3_grade/looks.py` e `skinref.py` (`qa.py` e `sheet.py` vão para `<root>/_EDIT/qa/` e
rodam com cwd = `_EDIT`).
- `extract.py`: quadros de 16 bits na convenção da receita, sincronizados por câmera a partir do sync.json; aceita uma
  exportação H.264 "For Translation" do Premiere (S-Log3 mapeado de full para tv: P_receita = (1023*P_full - 64)/876).
- `opts.py`: WB por pessoa x câmera, exposição resolvida no rosto, pessoa com uma câmera só (B = cor de A).
- `stills.py`: prints enquadrados como a timeline (desqueeze 1,3333 + recorte 16:9 a 1080p, quadro do punch-in), réplica do acabamento.
- `bake.py`: cubos RESOLVE_FULL (os originais FX30/FX3 e a exportação são lidos como P = code10/1023 no Resolve).
- `qa.py`: receita por plano contra a exportação (médias de blocos 8x8, imune ao grão), com a geometria do punch,
  especificações, loudness e grade de 1,5 s.
- `sheet.py`: quadro do meio de cada plano de uma exportação (enquadramento, rostos nas bordas, cor casada entre ângulos).
