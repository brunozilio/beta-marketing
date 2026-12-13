# Motor

Determinístico: cada quadro depende só de `t`. Composição em espaço de tela de 1920×1080 com a origem no centro. `y` positivo é para baixo.

## Comandos (raiz do projeto)

```bash
node filme/run.mjs stills 1.0,2.5 qa/stills 6      # PNGs nos tempos dados; o último número é a amostragem
node filme/run.mjs video render/video.mp4 0 1390 16 # quadros 0 a 1389 com 16 subquadros
RASCUNHO=1 node filme/run.mjs video render/teste.mp4 870 1020 6   # testa movimento com placas provisórias
```

## Exports de `motor.js`

`W, H, FPS, GPU, CAMD, clamp, lerp, prog, hash, E, kf, mola, camera, bg, preto, anel, quad, brilho, txt, canvasTex, IMG, loadImg, loadSvg, texCanvas, atualiza, renderiza, pixels`

- `kf(t, [[t0, v0], [t1, v1, 'ioX'], ...])`: chaves com curva (`lin, outC, inC, ioC, outX, inX, ioX, outB`).
- `mola(t, f, z)`: mola de 0 para 1 com pequena ultrapassagem.
- `camera({x, y, z, rx, ry, rz})`: `zoomZ(z) = CAMD * (1 - 1/z)` converte zoom em distância. Chame `camera({})` antes de desenhar texto fixo na tela.
- `bg({bri, half})`: fundo azul-escuro com halftone. `preto(cor)`: fundo sólido.
- `anel({cx, cy, r, w, amt, cell})`: anel de halftone.
- `txt(texto, {fonte, peso, tam, trk, cor, pad, skew})`: texto vira textura, com cache.
- `canvasTex(chave, w, h, desenha)`: textura de canvas uma vez só. `texCanvas` + `atualiza`: canvas que muda a cada quadro.
- `brilho(tex, opções, {blur, cor, amt})`: halo aditivo.
- `renderiza(t, desenha, postAt, S, shutter)`: acumula `S` subquadros. É o motion blur real.
- `registraClipe`, `preparaClipes`, `quadroClipe`, `clipeInfo`: clipe de vídeo como sequência de JPG, ver `references/produto-video.md`.

## `quad(tex | null, opções)`

Sem textura, desenha cor sólida.

| Grupo | Campos |
|---|---|
| Posição | `x, y, z, rx, ry, rz, w, h, s` |
| Aparência | `op, blur, sat, expo, preto, rad, cor, cor2, add, curve` |
| Recorte | `c0: [u, v], c1: [u, v]` |
| Efeitos | `rip, ripF, ripP, scan, gl, glS, ca, bordW, bord, rev, mos` |
| Máscara | `mask: tex, maskR: [ox, oy, sx, sy]`: multiplica pelo alfa de outra textura. `janela()` em `cenas.js` calcula o retângulo |

## Pós (`postAt`)

Devolve `{ bloom, thr, ca, radial, flash, fade, grain, vig }` por tempo. Foto pede pós discreta: `bloom` até .05, `vig` até .12. Bloom e vinheta fortes em foto dão cara de render.

`RAPIDO` lista os trechos de movimento forte, que usam 3× mais subquadros. Sem isso, chicote vira degrau. Acrescente todo movimento novo rápido.

## Tempo depois do GIF

`D` é múltiplo de batidas e alonga a cena do GIF. O caminho seguro é trocar conteúdo dentro da mesma janela de tempo.

Para mudar `D`, mude junto os tempos absolutos do GIF: `PAREDE`, `REPETE` e `FORA` em `cenas.js`, e os literais do bloco GIF e de `A_` em `mix.py`. Com `D` menor sem isso, a parede sai da tela antes de terminar.

Para tirar ou mover uma cena, percorra: `desenha`, `postAt`, `CORTES`, `RAPIDO`, a condição de `marca(t)` em `desenha`, e em `mix.py` os blocos `sec` e os efeitos daquele trecho. Mantenha número inteiro de batidas.

## Erros conhecidos

- **Foto de ponta-cabeça nos passes:** `VSF` usa `vUv = a`.
- **Câmera invertida:** `camera` usa `M.tr(-x, y, z)`. Câmera com `y` positivo desce.
- **Foto que não cobre o quadro:** com `wi = l / fw` a imagem pode ficar menor que 1920. Confira as bordas nos quadros.
- **Imagem com alfa no GIF:** quadros de fundo branco podem vir transparentes. Ponha um `quad` branco atrás.
- **Letra cortada ao revelar:** use máscara por letra, não retângulo por cima; o retângulo corta a letra vizinha.
- **FFmpeg:** esta versão não aceita `-vsync`; use `-fps_mode passthrough`.
- **Windows:** heredoc longo com aspas no Bash falha. Escreva o arquivo com a ferramenta Write e rode depois.
- **Render em segundo plano:** `nohup ... &` junto de `run_in_background` encerra a tarefa. Use só o `run_in_background`.
