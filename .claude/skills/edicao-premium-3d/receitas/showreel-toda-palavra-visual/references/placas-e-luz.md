# Quarto em 3 luzes (placas do Muse) e câmera 3D

## Por que existe
O que mais vende "premium" é a **luz motivada**: o quarto acende branco quando entra um herói, escurece e esfria antes da
virada, e no drop vira azul (a luz "vem" do símbolo do kit).

O motor NÃO troca o fundo pela placa: trocado, parece que o vídeo virou uma imagem/JPEG. O motor:
- usa a placa limpa e as reiluminadas só como **referência de luz**;
- aplica sobre o vídeo real a razão de luminância de baixa frequência (reiluminada ÷ limpa) mais a cor dominante da luz nova;
- não recorta nada para isso.

## Gerar as placas (Meta Muse Images 1.0 pela ferramenta de imagem conectada, 2K, ~10 créditos cada)
Escolha um quadro do A-roll com a pessoa centralizada e o fundo bem visível (`<MEDIA>/<ID>/aroll/NNNN.jpg`). Faça 3 edições:

1. **Placa limpa**, a partir do quadro:
   > Remove the man completely from this photo (his body, head, glasses, clothes, hands and anything he holds) and reconstruct
   > the empty room behind him: the wall, curtains, shelves and objects continue naturally. Keep EXACTLY the same framing,
   > camera position, lens, perspective, lighting and colors. Photorealistic, no people, no text.
2. **`relit_branco`**, a partir da placa limpa:
   > Change only the lighting of this empty room photo, keeping the same framing and every object in place: cold white light
   > coming from above (a strong overhead key), visible light rays and a soft haze in the air, deeper shadows below. Same
   > camera, same composition, photorealistic.
3. **`relit_azul`**, a partir da placa limpa:
   > Change only the lighting of this empty room photo, keeping the same framing and every object in place: the room is dark,
   > lit only by one electric-blue light point high above (like a glowing product light), blue rays through haze, deep navy
   > shadows. Same camera, same composition, photorealistic.

Dicas para não gastar créditos à toa:
- O Muse **recusou um prompt com "leather chair"**. Descreva a cadeira de outro jeito ("the chair", "the office chair").
- Se a placa sair com outro enquadramento, refaça. O alinhamento corrige escala e deslocamento pequenos, não perspectiva.
- Uma sala serve todos os vídeos gravados nela. Guarde em `<MEDIA>/_salas/<sala>/` e copie para cada projeto.

Salve como PNG em `<MEDIA>/<ID>/`: `plate.png`, `relit_branco.png` e `relit_azul.png`. Depois rode:

```bash
python scripts/alinhar_placa.py <ID> <MEDIA>/<ID>/plate.png     # -> placa.json (uma matriz por plano, SIFT só no fundo)
```

Confira os `inliers`: precisa de dezenas por plano. Plano curto ou sem fundo fica sem matriz, e o motor desliga a luz nele.

## Usar no `setPlateFn` (`p3d: 1`)
```js
await setupRoom();                       // carrega plate + relit_branco + relit_azul + placa.json
setPlateFn(t => ({
  p3d: 1, s: 1.1, y: 85,                 // base: nunca s < 1,1 com y 85
  ox, oy, dz,                            // câmera 3D: translação (px) e avanço (dolly-in até ~600)
  bgBlur: 4..18,                         // profundidade de campo SEM recorte (peso suave do matte)
  alt: 'branco' | 'azul', altMix: 0..1,  // troca de luz (gradação sobre o vídeo real)
  tint: [r,g,b], tintAmt: ≤ 0.32,        // pessoa ganha a cor da luz nova (azul no drop)
  darkBg: ≤ 0.78, vig, scrim, expo,
  logOn, wipe,                           // bruto LOG (se houver logRange) e cortina LOG→cor
}));
```
Movimentos que funcionam:
- push lento;
- órbita leve;
- **rack focus** (o fundo desfoca quando o assunto é a pessoa);
- punch nos acentos com `E.outX`;
- whip com `fast(t0, t1, 16–32)` para motion blur.

NÃO use mais o zoom 2D (`s`) como movimento principal.

## Planos de IA (só VSL/HERO)
Na VSL do topo da página, alguns momentos CURTOS viram um plano gerado por IA a partir da placa:
- Seedance pela ferramenta de vídeo conectada por MCP, sempre com a placa como frame inicial, nunca só texto;
- quadros em `<MEDIA>/<ID>/vid/<nome>/0000.jpg…` a 24 fps;
- registre com `addVid(nome, n)` e use no `setPlateFn` com `bgVid: nome, bgT: segundos`. A pessoa é recortada sobre ele, e o `mapa` inclui esses quadros sozinho.

Exemplo completo no projeto de exemplo `C001H` (`luz.js`, `tempos.js`), na pasta de ativos.

## LOG (bruto sem cor), só quando a fala pedir
Quando a fala contrasta "qualidade péssima" com "cor bem feita", o bruto em LOG aparece só no começo e numa volta. Nunca o vídeo todo.
1. Extraia os quadros do bruto alinhados aos índices do polido em `<MEDIA>/<ID>/log/NNNN.jpg`.
2. Defina `"logRange": [a, b]` no `config.json`. O intervalo é contíguo.
3. Buracos podem ser preenchidos com `receitas/showreel-toda-palavra-visual/scripts/log_sintetico.py` (ajusta um LUT cor→LOG nos pares reais).
4. No `setPlateFn`, use `logOn: 1` e `wipe` (0..1, posição da cortina) para a passagem LOG→cor na palavra "cor".
