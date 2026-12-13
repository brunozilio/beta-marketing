# Arquivos que não vêm com a skill

Os scripts procuram estes arquivos dentro de `.claude/skills/tela-dividida/receitas/tela-dividida-premium/`, e eles não
estão no projeto:

- `receitas/tela-dividida-premium/assets/estilos.json`: estilos fechados, fios, transições e variantes de cena (usado por `receitas/tela-dividida-premium/scripts/sortear_estilo.py` e
  `receitas/tela-dividida-premium/scripts/verificar.py`).
- `receitas/tela-dividida-premium/assets/template/scene/` (`index.html`, `nucleo.js`, `cenas.js`): o modelo de cena que o `receitas/tela-dividida-premium/scripts/novo_projeto.py` copia.
- `receitas/tela-dividida-premium/assets/fonts/` (Archivo e Geist, licença OFL) e `receitas/tela-dividida-premium/assets/icones/` (ícones 3D de vidro com alfa).
- `receitas/tela-dividida-premium/assets/sfx/` (ativa, boom, certo, clique, estalo, fim, holo, impacto, pop, pop2, reverso, snap, whoosh, click,
  enter): os efeitos validados que o `receitas/tela-dividida-premium/scripts/mix.py` usa.
- `receitas/tela-dividida-premium/assets/referencias/`: folhas de quadros das 5 referências de motion (sheet1 a 5, strip_*).
- `receitas/tela-dividida-premium/assets/haarcascade_frontalface_default.xml`: cópia do classificador de rosto para o OpenCV 5 do pip.
- `exemplos/<exemplo-avatar>/`: o vídeo aprovado de exemplo (folha de quadros, projeto, `sfx.json`).

Antes do primeiro vídeo, rode `python3 .claude/skills/tela-dividida/receitas/tela-dividida-premium/scripts/verificar.py`.
Se faltar algo, procure em `acervo/` e, se não estiver lá, pergunte à pessoa onde está antes de seguir. Sem os SFX os
efeitos ficam mudos no render; nunca troque por som sintetizado.
