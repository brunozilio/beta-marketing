# ADS PRO: o que vem nesta pasta

Monta reels verticais (1080x1920) a partir de palestra gravada com Cam A, Cam B e gravador Zoom, no estilo "ADS PRO"
(letreiros palavra por palavra, palavra grande em azul neon, jogo de câmera, desfoque nos close-ups, trilha e SFX).
O fluxo e as regras estão em `receitas/ads-pro-palestra.md`.

## Do que precisa

- Motor: `motion-cli` 0.24 (sem tela) ou After Effects 2024+ (Premiere Pro opcional); ffmpeg; Python com `numpy`,
  `opencv`, `faster-whisper`; para o track com SAM, `torch` (CUDA, ou MPS no Mac), `sam2` e o checkpoint do SAM 2.1
  (`SAM2_DIR`, ou `.claude/skills/edit-falando/modelos/` ou `acervo/modelos/` na raiz do projeto).
- **Não vem junto (licenciado ou pago):** trilha e SFX, as fontes Articulat CF, Awesome Serif, PP Editorial New e
  Helvetica Neue, e os plugins **Deep Glow 2** e **PixDither**.

## Sem os plugins pagos ou as fontes

A receita confere antes e **pergunta** se pode montar sem eles: Glow nativo no lugar do Deep Glow, só a vinheta (sem
PixDither) e fontes gratuitas (Montserrat, DM Serif Display, Playfair Display). Fica um pouco menos brilhante, mas abre
sem erro. Também dá para forçar com `ADSPRO_SAFE = true`. Ver `receitas/ads-pro-palestra/references/plugins_and_fallbacks.md`.

## Conteúdo

- `references/`: pipeline, estilo medido, plugins e fallbacks, armadilhas, diferenças do `motion`.
- `scripts/`: todas as ferramentas. As pastas vêm de variáveis de ambiente, listadas em
  `receitas/ads-pro-palestra/scripts/paths.md`.
- Os exemplos de `scenes_<tag>.py`, `shots_reel*.json` e `sync_offsets_example.json` não vêm com a receita: escreva os
  do trabalho seguindo os formatos descritos em `receitas/ads-pro-palestra/references/pipeline.md`.
