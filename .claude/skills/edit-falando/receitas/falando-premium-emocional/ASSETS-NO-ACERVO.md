# Arquivos desta receita que ficam no acervo

Dois conjuntos de arquivos grandes não vêm junto com a receita. Eles ficam na pasta de ativos do time, em
`assets-das-skills/edit-falando/`, com o mesmo caminho relativo que teriam aqui:

- `assets/props` (68,6 MB): os recortes de papel das telas cheias.
- `exemplos/<projeto de exemplo>/musica/trilha.wav` (33,4 MB): a trilha do vídeo de exemplo.

Antes de renderizar com esta receita, ponha esses arquivos de volta no lugar:

1. Aponte a variável `ACERVO_EDITOR` para a pasta de ativos que contém `assets-das-skills/` (por exemplo, `acervo/` na
   raiz do projeto). Sem a variável, o script procura em `~/acervo-editor-video`.
2. Rode `bash restaurar_assets.sh` de dentro desta pasta (`receitas/falando-premium-emocional/`). Ele copia sem
   sobrescrever o que já existe.

Se a pasta de ativos não estiver na máquina, pergunte à pessoa onde ela está. Sem esses arquivos a receita ainda serve
como texto, regras e scripts, mas o render que usa os recortes falha.
