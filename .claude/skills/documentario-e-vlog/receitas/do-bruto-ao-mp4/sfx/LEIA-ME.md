# Efeitos sonoros por vaga

As receitas `edit-falando` e `tela-dividida` deste kit chamam cada efeito por um nome fixo, a **vaga** (cliques de
letreiro, teclas, whooshes, impactos, brilhos e outros). O mix procura um arquivo com o nome da vaga e leva cada um ao
nível aprovado dela, seja qual for a origem.

Onde o mix procura, em ordem:
1. `sfx/` dentro da pasta do projeto (`<vaga>.wav`, ou outra extensão de áudio);
2. a pasta indicada na variável `EDIT_SFX_PACK`;
3. `sfx/vagas/` do kit (aqui ou em `~/.edit-falando/sfx/vagas/`).

O pack padrão (`vagas/`, `candidatos/`, `vagas.json` e o gerador) não está nesta cópia do kit. E ele é gerado por
código: pela regra R68 (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`) nenhum som sintetizado entra
num vídeo. Use arquivo real com o nome da vaga: a biblioteca da casa (`acervo/sfx-biblioteca/`), a Epidemic Sound ou
geração no ElevenLabs para o que nenhum banco tem. Lista de vagas e busca sugerida de cada uma: rode
`receitas/edit-falando/motor/vagas.py` dentro do projeto. Vaga sem arquivo fica em silêncio e o mix avisa.

## Trocar um som pela Epidemic

Com o MCP da Epidemic Sound conectado à conta da pessoa: `SearchSoundEffects` com a busca da vaga,
`DownloadSoundEffect` (WAV) e salve em `sfx/<vaga>.wav` dentro do projeto. O volume se acerta sozinho. A licença é a da
assinatura dela.

Licença e termos de cada origem: `LICENCA-SFX.md`.
