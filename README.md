# beta-marketing

Configuração de um time de agentes do Claude Code para uma agência de marketing: operação, criação (design e vídeo),
conteúdo (estratégia, social media, SEO, tendências) e tráfego pago na Meta.

- `CLAUDE.md`: estrutura do time, como rodar e regras da casa.
- `.claude/agents/`: os subagentes (o prefixo é a área: `operacao-`, `criacao-`, `conteudo-`, `trafego-`).
- `.claude/skills/`: os métodos e receitas de cada área, com scripts e kits.

## Como usar

Copie `.claude/` e `CLAUDE.md` para a raiz do seu projeto e rode a coordenação como sessão principal:

```bash
claude --agent operacao-gerente   # o time todo
claude --agent trafego-lider      # só tráfego pago
```

## O que não vem aqui

- Ativos citados pelas skills de vídeo e design (`acervo/`: LUTs, SFX, trilhas, kits de motion, fontes). Use os seus,
  com licença.
- A fonte Satoshi usada em `filme-de-lancamento/receitas/promo-clean-cinema`, cuja licença não permite redistribuir.
  Baixe em https://www.fontshare.com/fonts/satoshi e coloque os `.otf` em `kit/fonts/`.
- Credenciais: ficam em variáveis de ambiente ou na configuração dos MCPs, nunca no repositório.
