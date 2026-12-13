# Kinetic preto e dourado: versão para servidor Linux

O look, os arquivos e o fluxo são os de `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado.md`.
Aqui ficam só as diferenças do servidor (Linux, sem tela, muitos núcleos e render local). Nesta página,
`KS` = `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/versao-servidor-linux`.

## Antes de usar

O `$KS/engine/build.sh` procura `engine/lib_v3b.jsx`, `engine/part_lib.jsx` e `palettes/` dentro de `$KS`, e eles
só existem na pasta principal da receita. Copie-os de `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/`
(e a pasta de exemplo `templates/example-part`, se for partir dele) para os mesmos caminhos em `$KS` antes do primeiro build.
`engine/lib.jsx` é igual nas duas pastas.

## Render

- `$KS/engine/render.sh <part_dir> <COMP> [30]` renderiza cada parte na máquina local: divide a parte em 4 pedaços de
  tempo e um limite da máquina inteira mantém no máximo 4 renders ao mesmo tempo (~8 GB cada, 125 GB de RAM), então
  disparar todas as partes juntas é seguro (~1,25 quadro/s no total, 15 s de vídeo ≈ 6 a 7 min). Rode as partes juntas
  em segundo plano, com log: `bash -c "$KS/engine/render.sh part-a MAIN 30 & $KS/engine/render.sh part-b MAIN 30 & ...; wait" > render.log 2>&1`.
- No máximo 8 processos de render ou workers ao mesmo tempo e uma fila de render por vez por projeto. Render que pode
  passar de ~20 min roda em segundo plano com log e checkpoints.
- Acompanhe pelo fim do log ou conferindo os arquivos part.mov; nunca `while pgrep -f "<texto>"`: o padrão casa com o
  próprio shell que espera e o laço nunca termina.
- Processo morto por memória ("Killed", código 137): reduza o paralelismo ou a resolução por pedaço, nunca repita igual.
- Skill `render-local` para os limites da máquina e o disco.

## Regras

As de `$KS/RULES.md` (iguais às da receita principal, com a regra 11 do render adaptada ao servidor).
