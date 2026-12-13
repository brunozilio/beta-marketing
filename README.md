# beta-marketing

Um time de agentes de IA para agência de marketing, que roda no Claude Code. São 17 especialistas: gerente de
operação, diretor de arte, editor de vídeo, estrategista de conteúdo, social media, SEO, pesquisa de tendências e um
time inteiro de tráfego pago na Meta.

Você conversa com o gerente, e ele distribui o trabalho.

## Como começar

Você não precisa saber programar. O próprio Claude instala o que falta.

1. **Instale o Claude Code.** É o Claude que trabalha com arquivos no seu computador. Ele vem no app desktop do Claude
   (aba Code) e também pode ser instalado no terminal: https://claude.com/claude-code. Use a mesma conta do Claude que
   você já tem.
2. **Baixe esta pasta.** Nesta página, clique no botão verde **Code** e depois em **Download ZIP**. Abra o ZIP e
   guarde a pasta `beta-marketing` onde preferir, por exemplo em Documentos.
3. **Abra a pasta no Claude Code** e escreva:

   > configura o time para mim

   O Claude confere o seu computador e pergunta o que você vai usar. Depois instala só o necessário, conecta as suas
   contas (Figma, Google Drive, anúncios da Meta...) com o seu login e testa tudo no fim.

## O que precisa de quê

| Você quer | Precisa instalar | Tempo |
|---|---|---|
| Estratégia, pautas, legendas, roteiros, SEO, copy de anúncio | nada | na hora |
| Artes (carrossel, post, story, capa, apresentação) | alguns programas, o Claude instala | ~5 min |
| Edição de vídeo | vários programas e modelos de IA (~15 GB) | 30 a 60 min |
| Subir e acompanhar anúncios | conectar a sua conta de anúncios da Meta | ~5 min |

Para artes e vídeo, o instalador funciona no **Mac**, de preferência com chip Apple (M1 ou mais novo). No Windows, a
parte de textos funciona normalmente.

## Depois de configurado

Converse com o gerente de operação ("fala com o gerente de operação: preciso da pauta da semana da marca X") ou, no
terminal:

```bash
claude --agent operacao-gerente   # o time todo
claude --agent trafego-lider      # só tráfego pago
```

O time sempre pede o seu ok antes de gastar verba, publicar ou enviar algo para fora.

## O que não vem aqui

- **Trilhas, efeitos sonoros, LUTs e fontes pagas.** Use os seus, com licença, na pasta `acervo/`. O time pergunta
  quando faltar algo e nunca inventa um substituto.
- **A fonte Satoshi**, cuja licença não permite redistribuir. Ela é grátis em https://www.fontshare.com/fonts/satoshi, e
  o Claude explica onde colocar.
- **Senhas e chaves.** Ficam na configuração de cada conexão, nunca nesta pasta nem no chat.

## Para quem é técnico

- `CLAUDE.md`: estrutura do time, como rodar e regras da casa.
- `.claude/agents/`: os subagentes (o prefixo é a área: `operacao-`, `criacao-`, `conteudo-`, `trafego-`).
- `.claude/skills/`: métodos e receitas, com scripts e kits.
- `.claude/skills/configurar-time/`: diagnóstico (`scripts/verificar.sh`), instalador por nível
  (`scripts/instalar.sh design|video`) e dependências Python (`requisitos/python-video.txt`). Node em `package.json`.
