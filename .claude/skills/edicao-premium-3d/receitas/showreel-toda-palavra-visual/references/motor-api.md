# API do motor (COMO fazer)

O motor tem quatro peças:
- `motor/core.js` (vem em duas partes, `core.parte-1.js` e `core.parte-2.js`: monte antes): composição, câmera e efeitos;
- `motor/kit.js`: estilos, legendas e marca;
- utilidades por projeto (`lib3.js`, `corpo_base.js`, `lib.js`, nos projetos de exemplo da pasta de ativos): copie do exemplo mais parecido;
- `run.mjs`: abre um Chromium headless na GPU, serve `/media/*` (= `<MEDIA>/<ID>/`), `/proj/*` (= `projects/<ID>/`) e `/fonts`, `/assets` (do motor). Recebe cada quadro e manda para o FFmpeg.

## Comandos
```bash
cd <HOME>/motor
node run.mjs <ID> stills 1.2,3.4,5.0 <pasta dos stills>   # PNGs com motion blur (≈1–3 s cada) — ≤ 40 por rodada
node run.mjs <ID> cues                          # <MEDIA>/<ID>/audio/cues3.json + "palavras sem visual: [...]" (tem que ser [])
node run.mjs <ID> mapa                          # <MEDIA>/<ID>/pessoa_quadros.json (quadros que precisam de recorte bom)
node run.mjs <ID> video saida.mov [q0] [q1]     # ProRes 422 HQ 1080x1920 24p (o fazer.sh faz isso + mux)
MEDIA_ID=C001 node run.mjs C001H ...            # projeto que usa a mídia de outro (VSL sobre o mesmo A-roll)
python scripts/folha.py <pasta_stills> 12       # folhas 6x2 dos stills
```

## Esqueleto de `scenes.js`
```js
// PLANO (tempo → frase → ideia → técnica) — escreva antes de codar
import { setPlateFn, setPostFn, setupRoom, scene, sfx, impact, flash, caHit, fast, cover, E, kf, prog, clamp, lerp, Wd, We, L } from '/core.js';
import { st, before, Phrase, loadBrand } from '/kit.js';
import { off, vis, capt, at, hair3, Hero, HeroRemap, makeFlare } from './lib3.js';

const f = (n, file, d = {}) => [n, '/fonts/' + file, d];
export const FONTS = [f('Geist', 'Geist.ttf', { weight: '100 900' }), f('GeistMono', 'GeistMono.ttf', { weight: '100 900' }),
  f('Gambetta', 'gambetta-600-italic.woff2', { weight: '600', style: 'italic' }), f('Newsreader', 'NewsreaderItalic.ttf', { weight: '200 800', style: 'italic' })];
export const FONTS3D = [];
export const MUSIC = { drop: 23.53, quiet: [22.4, 23.47], end: 42.74 };   // drop = a virada; quiet = respiro antes; end = fim da fala

await setupRoom();
setPlateFn(t => ({ p3d: 1, s: 1.1, y: 85, dz: kf(t, [[0, 0], [3, 180, E.ioC]]), bgBlur: 8, alt: t > 23.5 ? 'azul' : null, altMix: prog(t, 23.45, 23.7) }));
setPostFn(t => ({ bloom: 0.9, bloomThr: 0.95, streak: 0.4, grain: 0.04 }));

// efeitos declarados FORA do build (senão não entram no mapa de áudio)
sfx('w3_dark_fast', 5.9, -12); impact(5.92, 14); flash(23.53, 0.14); caHit(23.53, 0.8); fast(5.8, 6.1, 20);

scene('S1', 0, 4.2, async () => {
  const p = new Phrase([[[0, 'cap'], [1, 'cap'], [2, st('serif', { size: 112 })]]], { y: 300, out: before(3), otype: 'up' });
  const h = new Hero('iris', { n: 64, start: 1.0, size: 540 });          // <MEDIA>/<ID>/b3d/iris/0000.png…
  return t => {
    capt(p, t);
    if (off(t)) { h.hide(); return; }                                    // t < -1e8 = esconder tudo
    const cy = Math.max(hair3(t) - 230, 470);                            // FOLGA do cabelo (base do herói ≥ 30 px acima)
    h.show(t, t >= 1.0 && t < 4.1, 540, cy, -380, { par: 0.6, op: 1 - prog(t, 3.9, 4.1) });
  };
});
```

## Camadas (`L`)
| Camada | O que vai nela |
|---|---|
| `L.bg` | o vídeo (já está lá) |
| `L.behind` | entre o quarto e a pessoa: heróis Blender, palavra gigante atrás da cabeça, parede de vídeos. **Se algo aqui ficar visível, a pessoa é recortada por cima naquele quadro.** Por isso o `mapa` e o `roto_hd` existem |
| `L.front` | na frente da pessoa: legendas, UI com vidro (`glassSolid`), botões. Nunca na área do rosto |
| `L.top` | flare, overlays de tela |

## Câmera e plate (`setPlateFn(t => ({...}))`)
| Campo | Faz |
|---|---|
| `p3d: 1` | câmera 3D: `ox`/`oy` (px), `dz` (dolly-in até ~600) |
| `s: 1.1, y: 85` | base. Nunca `s < 1.1` com `y 85` (aparece a borda) |
| `bgBlur` (4–18) / `personBlur` | foco raso (rack focus) |
| `alt: 'branco'\|'azul'`, `altMix 0..1` | luz do quarto (gradação, ver `placas-e-luz.md`) |
| `tint [r,g,b]`, `tintAmt ≤ 0.32` | pessoa ganha a cor da luz nova |
| `expo`, `sat`, `vig`, `scrim`, `darkBg ≤ 0.78` | exposição/vinheta/escurecer fundo |
| `logOn`, `wipe` | LOG (com `logRange` no config) e cortina LOG→cor |
| `split`, `glitch` | separação RGB / faixas de glitch (só em "erro/problema") |
| `bgVid`, `bgT` | plano de IA como fundo (VSL), com `addVid(nome, n)` |
| `hide`, `noPerson` | some com o A-roll / não recortar |

`impact(t, amp)` adiciona tremor. O `fast(t0, t1, n)` sobe os subquadros do motion blur: 16–20 para movimento rápido, 24–32 para linha fina rápida.

## Pós (`setPostFn`)
`{ bloom 0.9–1.0, bloomThr 0.95, streak 0.35–0.4, grain 0.035–0.04, vig, ca, flash, expo }`. Bloom 1.0 só nos momentos de luz (drop, profissional, logo).

## Efeitos globais (no topo do arquivo, fora do build)
- **`sfx(nome, t, dB, {dur})`**: `t` = instante do PICO. Em risers, typing, clock, startup, databeat, error e shimmer, `t` = INÍCIO. Ver `audio.md`.
- **`impact(t, amp=14, dur=0.35)`**: tremor.
- **`flash(t, amt ≤ 0.16, dur)`**: blend screen. 0,5 lava meio quadro.
- **`caHit(t, amt)`**: aberração cromática.
- **`fast(t0, t1, n)`**: motion blur forte.
- **`cover(i)` / `cover(a, b)`**: marca a palavra como visualizada quando ela não está numa `Phrase`.

## Texto
- **`Phrase(lines, o)`:**
  - `lines = [[[i, estilo, {text, up, at, type, gap, boost, dx, dy}], ...], [linha 2...]]`;
  - `i` = índice da palavra em `palavras.txt` (ou `[i, j]` para juntar);
  - `o = { x, y, z, layer, align, lineGap, out, otype, odur, type, stagger, lead, anchor, space }`.
  - Cada palavra entra no início real da fala (`Wd(i)`) com `type` (`rise` padrão, `pop`, `slam`, `blur`...) e sai em `out`. Use `out: before(próxima)`.
- **`capt(p, t, par=0.8)`** (lib3): atualiza e prende a legenda à faixa com paralaxe leve. Chame no `update`.
- **Estilos:** `st('serif', { size: 112, grad: GBLUE })` deriva de `ST`. Ver tabela em `estilo-e-regras.md`.
- **Outros:** `word(i)` dá o texto da palavra; `Wd(i)`/`We(i)` dão o início/fim da palavra em segundos.

## Heróis (sequências RGBA do Blender)
- **`new Hero(nome, { n, start, size, layer = L.behind, active })`** (lib3):
  - lê `/media/b3d/<nome>/0000.png…`;
  - `show(t, on, sx, sy, z, { par, op, blur, boost, size, tint, tintAmt })` posiciona em TELA (sx, sy) na profundidade z.
- **`HeroRemap(nome, o, map)`:** a mesma sequência com outro tempo (reprise, segurar quadro).
- **`hero2(dir, n, start, a0, a1)` + `.fit(t, { ov, maxW, r0, r1, z, op, blur, k, dy, x })`** (C006 `lib.js`): encaixe AUTOMÁTICO pelo `bbox.json` real dos PNGs.
  - A base do conteúdo fica `ov` px relativo ao cabelo e o topo nunca passa do limite da legenda.
  - **Use `ov: -30` para folga do cabelo.** O padrão +35 prende ATRÁS do cabelo e só serve quando a fala pede "acoplar".
  - Gere o bbox com `python scripts/bbox_seq.py <MEDIA>/<ID>/b3d/<nome>`.
- **Posição e câmera:** `hair3(t)` dá o topo do cabelo NA TELA com a câmera 3D; `at(o, t, sx, sy, z, par)` prende qualquer objeto à tela com paralaxe.

## Marca
- `await loadBrand()` carrega o símbolo em 6 peças, o logo e `BRAND.logo`.
- `new Symbol(size)` monta o símbolo 2D em peças.
- O logo final é feito pelas utilidades de cada projeto (`logoParts`, `logoAnim`, `streakVec`).

## Armadilhas
- **`obj.visible = 0` NÃO esconde** no three.js: use sempre booleano (`!!x`) ou `vis(o, v)`.
- **`renderOrder` em Group** vira a ordem do grupo dos filhos: não use em grupos.
- **Todo `scene(...)`:** o `update(t)` com `t < -1e8` esconde tudo (padrão `if (off(t)) {...; return;}`).
- **`sfx`/`flash`/`impact`/`fast`** dentro do `build` não entram no mapa de áudio.
- **Comentário `//` no meio de uma linha JS** come código num patch: comente em linha própria ou no fim de linha completa.
- **Dois projetos com corpo comum (ADS/FEED):** edite só o MESTRE e rode o `sync_*.sh`. Senão os dois divergem.
- **Obturador × corte:** o motion blur não atravessa os cortes do A-roll (`cuts` no config). Se adicionar um corte, rode o `prep.py ... cortes,config`.
- **Recorte faltando nos stills:** o objeto do `L.behind` aparece por cima da pessoa. É normal até rodar `mapa` + `roto_hd`.
- **404 de `/media/log/NNNN.jpg`** fora do `logRange` real: inofensivo se não houver `logOn` naquele quadro.
