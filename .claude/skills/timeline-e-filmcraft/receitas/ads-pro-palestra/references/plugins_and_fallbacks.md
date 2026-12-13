# Plugins, fontes, licenças e o modo "sem plugins pagos"

A montagem original usa coisas pagas ou de terceiros, e quem recebe a receita pode não ter. Confira primeiro
(`receitas/ads-pro-palestra/scripts/check_requirements.py` por fora; dentro do After Effects o `receitas/ads-pro-palestra/scripts/build_ae4.jsx` confere na partida) e, se
faltar algo, **diga à pessoa com clareza e OFEREÇA a montagem segura**:

> "Faltam Deep Glow 2 e/ou as fontes licenciadas. Posso montar sem eles: Glow nativo do After no lugar do Deep Glow, sem
> o PixDither (só a vinheta) e fontes gratuitas parecidas. Fica um pouco diferente, mas abre sem erro. Quer assim?"

Nunca troque calado. Pergunte uma vez (na conversa principal, AskUserQuestion; rodando como subagente, devolva a
pergunta num bloco `APROVAÇÃO:`), depois use `ADSPRO_SAFE = true` (força a montagem segura mesmo com o plugin
instalado) ou deixe o builder cair sozinho no fallback.

## Inventário

| Item | Onde entra | Custo / origem | Fallback (já no build_ae4.jsx) |
|---|---|---|---|
| **Deep Glow 2** (`PEDG2`) | brilho neon nas palavras grandes | pago, Plugin Everything | **Glow** nativo (`ADBE Glo2`, limiar 60, raio 60, intensidade 1,1); no `motion`, os 2 Glows de `receitas/ads-pro-palestra/references/motion.md` |
| **PixDither** (`WUNK PixDither`) | grão/dither na camada de ajuste do blur card | terceiro | pulado; a CC Vignette fica |
| CC Light Sweep, CC Vignette, Gradient Ramp, Drop Shadow, Motion Tile, Tint, Transform | em todo lugar | nativos do After Effects | não precisa |
| **Object Matte** (roto por IA, `ADBE Samurai`) + Inner/Outer Key | palavras atrás da cabeça (passo manual) | nativo nos AE recentes (precisa do recurso de IA / assinatura) | pule a palavra com roto, ou gere um matte com SAM 2.1 (dá para adaptar `receitas/ads-pro-palestra/scripts/track_head_sam2.py`) e use como Luma Inverted Matte |
| Articulat CF ExtraBold | palavra grande (papel big_art) | fonte licenciada | **Montserrat ExtraBold** (grátis) -> Arial Black |
| Awesome Serif Bold ExtraTall | palavra grande (big_aws) | fonte licenciada | **DM Serif Display** (grátis) -> Georgia Bold |
| PP Editorial New Regular / Italic | legendas, big_ed | fonte licenciada (Pangram Pangram, grátis só para uso pessoal) | **Playfair Display** (grátis) -> Georgia |
| Plus Jakarta Sans SemiBold | linhas pequenas | grátis (Google Fonts) | Montserrat SemiBold -> Arial |
| Helvetica Neue Medium | (papel sm_helv, raro) | licenciada | Inter Medium -> Arial |
| `TXT IN.OUT Position Opacity.ffx` | animação de saída do texto | preset do próprio autor | o texto só corta no fim (o builder pula quando falta o arquivo); no `motion`, animador `EXIT` em código |
| MONEY UP.mov | overlay de "money" (manual) | pack pago de overlays | omitir, ou qualquer overlay grátis de dinheiro caindo |
| After Effects 2024+ | a montagem inteira | assinatura Adobe | o `motion` (`motion-cli`), ver `receitas/ads-pro-palestra/references/motion.md` |
| Premiere Pro | stems + exportação (opcional) | assinatura Adobe | o mesmo no ffmpeg: `receitas/ads-pro-palestra/scripts/audio_conform.py` grava o wav do MIX; junte com o render |
| Trilha + SFX (Epidemic Sound) | cama, digitação, whoosh, hits | assinatura; **os arquivos não vêm com a receita** | qualquer trilha licenciada + amostras de digitação/whoosh/hit: ajuste `FILES` em `receitas/ads-pro-palestra/scripts/audio_post.py` e `REELS` em `receitas/ads-pro-palestra/scripts/audio_lee.py` |
| Whisper large-v3 (faster-whisper), SAM 2.1, ffmpeg, OpenCV | análise | grátis / código aberto | CPU funciona, mais devagar |

## Substitutos grátis mais próximos
- Glow: o Deep Glow é o look; o Glow do AE com raio maior chega perto. Não precisa de plugin grátis para a montagem
  segura.
- Fontes: Google Fonts (Montserrat, DM Serif Display, Playfair Display, Plus Jakarta Sans, Inter).

## Como o builder decide
`receitas/ads-pro-palestra/scripts/build_ae4.jsx` roda `hasEffect(matchName)` e `app.fonts.getFontsByPostScriptName(ps)` na partida e grava cada
fallback no log (`<temp>/lee_build.log`, linhas que começam com `FALLBACK` / `FONT fallback`). Relate essas linhas à
pessoa no fim. No `motion` não existe `app.fonts`: confira as fontes com `fc-list` antes.
