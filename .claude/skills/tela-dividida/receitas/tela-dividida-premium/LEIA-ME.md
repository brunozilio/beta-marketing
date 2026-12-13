# Tela dividida premium: o que tem nesta pasta

Receita do vídeo vertical diário do perfil: avatar (ou gravação) embaixo, motion gráfico em cima, cabeça recortada por
cima da emenda, legenda no peito, trilha da Epidemic e efeitos na batida. Cada vídeo sai diferente do anterior: estilo
de cor e tipo, fio condutor, transição, variantes de cena e trilha são sorteados com histórico (arquivo na variável
`TELA_DIVIDIDA_HIST`).

**Preparar uma máquina**
1. Siga `receitas/tela-dividida-premium/references/instalacao.md` (FFmpeg, Node + Playwright, Python + SAM 2 +
   faster-whisper).
2. Confira `receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md` (assets e exemplo que não vêm com a skill).
3. Rode `python3 .claude/skills/tela-dividida/receitas/tela-dividida-premium/scripts/verificar.py`.

**O que tem aqui**
- `receitas/tela-dividida-premium/references/`: padrão de motion medido nas referências, biblioteca de cenas, recorte, áudio, HeyGen, armadilhas,
  instalação.
- `receitas/tela-dividida-premium/scripts/`: novo_projeto, sortear_estilo, roto, refinar_recorte, render.mjs, renderizar, mix, verificar.

A trilha não vem junto: cada vídeo baixa a sua pela Epidemic (licença da conta), sem repetir as últimas 10.
