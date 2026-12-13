# Do After Effects para o `motion`

Medido no `motion` 0.24.1. O `motion` roda o mesmo modelo de objetos do ExtendScript (`app.project`, comps, camadas,
propriedades, expressões) sem tela, então `receitas/ads-pro-palestra/scripts/build_ec.jsx` é o `receitas/ads-pro-palestra/scripts/build_ae4.jsx` com estas diferenças:

| After Effects | `motion` |
|---|---|
| Monta dentro do `.aep` aberto | `receitas/ads-pro-palestra/scripts/build.sh` cria um `reel.ecproj` vazio na pasta do reel e roda o script nele (`--save`). Scripts só leem arquivos dentro da pasta do projeto: job.json, placa e áudio ficam em `<work>/<tag>/`. |
| Deep Glow 2 (`PEDG2`, pago) | dois Glows nativos: largo (limiar 70, raio 60, intensidade 0,18) + núcleo (80, 10, 0,25); Light Sweep com intensidade 30 (o padrão queima a palavra de branco) |
| PixDither (`WUNK PixDither`) | Noise nativo, 4%, monocromático, na camada de ajuste do blur card |
| `CS Vignette` | `CC Vignette` (Angle of View = parâmetro 2) |
| CC Light Sweep `CC Light Sweep-0004/0006` | o mesmo efeito, parâmetros por índice (4 largura, 6 intensidade da borda) |
| Seletor de expressão `ADBE Text Range Type2` / `ADBE Text Expressible Amount` | `basedOn` / `amount` (o builder tenta os dois) |
| Preset de saída `TXT IN.OUT Position Opacity.ffx` | um animador de texto `EXIT` feito em código: sobe 40 a 60 px, blur 20, fade, nos últimos 0,792 s |
| `app.fonts` (checagem de fonte) | não existe: fonte que falta renderiza em outra sem aviso, então as fontes se conferem por fora (`fc-list`) |
| Pasta e comp com o mesmo nome | nomes são únicos: a pasta é `<nome> (files)` |
| Track da cabeça com SAM 2.1 (CUDA ou MPS) | `receitas/ads-pro-palestra/scripts/track_face_cpu.py` (YuNet do OpenCV, CPU, placa 4K de 10 s em ~5 s). SAM 2.1 local (`recorte_local.py` da skill `recorte-de-pessoa`) só se o YuNet falhar |
| Motion blur de camada no corte | DESLIGADO na placa e nos textos: as chaves de câmera pulam de um quadro para o outro em cada corte e o obturador misturava os dois enquadramentos numa imagem dupla no quadro do corte |
| `aerender` / exportação do Premiere | `motion-cli render --format h264` + mux e loudness com ffmpeg no `receitas/ads-pro-palestra/scripts/render.sh` |
| Palavras atrás da cabeça por roto (Object Matte) | não existe: pule, ou use o matte do `recorte_local.py` (skill `recorte-de-pessoa`) como luma track matte |

Velocidade: um reel de 9 s renderiza em ~70 s num PC com Windows (GPU desligada); na CPU do servidor, conte 3 a 5x mais.
