# Regras duras no servidor

Valem todas as regras de `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/RULES.md`, com a
regra 11 trocada por esta:

11. Renderize com `engine/render.sh` na máquina local (skill `render-local`). As partes podem renderizar ao mesmo
    tempo: o `engine/render.sh` divide cada parte e segura um limite de 4 renders na máquina (125 GB de RAM,
    ~8 GB cada). Nunca espere com `pgrep -f` num padrão (ele casa com o próprio comando que espera); use `wait <pid>`.
    Render que pode passar de ~20 min roda em segundo plano, com log.
