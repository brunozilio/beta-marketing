# Arquivos desta receita que ficam no acervo

A sequência de vidro `assets/3d/glass` (45,5 MB) não vem com a receita: fica em
`acervo/assets-das-skills/motion-premium-kinetic-type/`, com o mesmo caminho relativo.

Antes de renderizar com esta receita, ponha os arquivos de volta no lugar, de dentro de
`.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/`:

```bash
ACERVO_EDITOR="<raiz do projeto>/acervo" bash restaurar_assets.sh
```

Ele copia sem sobrescrever o que já existe. Se a pasta `acervo/` não existir, pergunte à pessoa onde ela está. Sem
esses arquivos a receita ainda serve (texto, regras e scripts), mas o render que usa os vidros flutuantes falha.
