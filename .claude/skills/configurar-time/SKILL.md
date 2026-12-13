---
name: configurar-time
description: Prepara o computador de quem baixou o time de agentes, em linguagem simples e sem pedir conhecimento técnico, com diagnóstico, instalação por nível (conteúdo, design, vídeo), conexão dos MCPs com o login da própria pessoa e teste no fim. Use quando alguém disser "configura o time", "instala tudo", "primeira vez aqui", "o que falta para funcionar", "conecta o Figma", "conecta a conta de anúncios", ou quando uma skill falhar por falta de programa, modelo ou MCP.
---

# Configurar o time

Deixa o computador pronto para o time trabalhar. Quem pede normalmente **não é técnico**: fale como numa conversa, sem
jargão, e faça você mesmo tudo o que dá para fazer. Peça à pessoa só o que só ela pode fazer: digitar a senha do Mac,
entrar numa conta, aprovar um gasto.

## Os três níveis

| Nível | O que libera | O que instala | Espaço e tempo |
|---|---|---|---|
| Conteúdo | estrategista, social media, humanizador, SEO, tendências, a parte de texto do tráfego | nada | pronto na hora |
| Design | peças em HTML (carrossel, post, story, capa, apresentação) | Node, Playwright e Chromium | ~1 GB, uns 5 min |
| Vídeo | todas as skills de vídeo, recorte de pessoa e 3D | design + ffmpeg completo, Blender, Python com torch, SAM 2, Whisper e modelos | ~15 GB, 30 a 60 min |

O instalador cobre **macOS**, de preferência com chip Apple (M1 ou mais novo). Em Windows ou Linux, o nível conteúdo
funciona. Para design e vídeo, diga com franqueza que o instalador não cobre e ofereça montar o passo a passo manual.

## Passos

1. **Diagnóstico.** Rode `bash .claude/skills/configurar-time/scripts/verificar.sh` na raiz do projeto. Ele só lê. Conte
   à pessoa em duas ou três linhas o que já funciona e o que falta, sem colar a saída.
2. **Pergunte o que ela vai usar.** Uma pergunta só (AskUserQuestion, quando estiver disponível): "Só textos e
   estratégia", "Também artes", "Também vídeos". Recomende o menor nível que atende. Vídeo é pesado: diga o espaço e o
   tempo antes.
3. **Homebrew, quando faltar** (design e vídeo). Ele pede a senha do Mac, então quem roda é a pessoa. Explique: "vou te
   passar um comando; cole no Terminal do Mac (Aplicativos > Utilitários > Terminal), aperte Enter, digite a senha do
   Mac quando pedir (ela não aparece enquanto digita, é normal) e me avise quando terminar". O comando é o oficial de
   https://brew.sh. Confira lá antes de passar, não escreva de memória. Ao final, o Homebrew mostra "Next steps" com
   dois comandos: peça para ela rodar esses também.
4. **Instale o nível.** Rode `bash .claude/skills/configurar-time/scripts/instalar.sh design` ou `... video`. Para o
   vídeo, rode em segundo plano, porque passa de 10 minutos, e avise a pessoa de tempos em tempos em que etapa está
   (`instalacao.log` na raiz). Código de saída 10: falta o Homebrew (passo 3). Código 11: o sistema não é macOS. Qualquer
   outro erro: leia o fim do log, corrija a causa e rode de novo (o script pula o que já está pronto). Na mesma falha,
   não tente mais de duas vezes antes de explicar à pessoa.
5. **Confira.** Rode o diagnóstico de novo. Pronto é "NIVEL ...: pronto" no resumo, nunca a palavra do instalador.
   No vídeo, faça também um teste curto: gere um clipe de 2 s com o ffmpeg e transcreva com o Whisper. Avise que o
   modelo do Whisper (~3 GB) baixa nesse primeiro uso.
6. **Ativos.** Trilhas, efeitos sonoros, LUTs e fontes pagas são da pessoa, com licença. Não vêm no repositório e nunca
   se trocam por som sintetizado ou ativo inventado (regra da casa). Explique onde colocar: `acervo/trilhas/`,
   `acervo/sfx-biblioteca/`, `acervo/luts/`, `acervo/fontes/`. Diga também que as skills perguntam quando faltar algo.
   A fonte Satoshi (do `filme-de-lancamento`) é grátis em https://www.fontshare.com/fonts/satoshi. Os `.otf` vão em
   `acervo/fontes/` e em `.claude/skills/filme-de-lancamento/receitas/promo-clean-cinema/kit/fonts/`.
7. **MCPs, só os que ela vai usar** (abaixo). Um de cada vez, conferindo cada um antes do próximo.
8. **Fechamento.** Diga o que ficou pronto e mostre como começar: `claude --agent operacao-gerente` no terminal, ou na
   conversa "fala com o gerente de operação". Dê dois exemplos de pedido do nível que ela instalou.

## MCPs

Nenhum MCP é obrigatório para o nível conteúdo. As skills funcionam sem eles e dizem quando um faria falta.

| MCP | Para quê | Quem usa | Precisa? |
|---|---|---|---|
| Anúncios da Meta | ler e mexer nas campanhas | `trafego-operador`, `trafego-analista-de-resultado` | só para tráfego pago |
| Figma | montar peças no Figma | `criacao-diretor-de-arte` | não: o HTML substitui |
| Google Drive | buscar brutos e entregar arquivos | vídeo, design, social media | não: dá para usar pastas locais |
| HeyGen | avatar falando | vídeo | só para avatar |
| ElevenLabs | voz e efeitos sonoros | vídeo | só para voz sintética |
| Epidemic Sound | trilhas e efeitos licenciados | `som-do-video` | não: dá para baixar à mão |
| DaVinci Resolve | timelines do depoimento | `depoimento-em-shorts` | não: sai um arquivo para importar |
| Portal de aprovação, Frame.io | revisão do cliente | `social-media-operacao`, `versoes-e-entrega` | não |

Para conectar:

1. **Procure o caminho oficial na hora.** Conectores e servidores mudam. Faça uma busca na web pela página oficial do
   fornecedor sobre MCP ou "Claude connector" e use só o que for do próprio fornecedor ou da Anthropic. Pacote de
   terceiro desconhecido só com a pessoa ciente do risco, e nunca para a conta de anúncios, que gasta dinheiro.
2. **Prefira o conector com login.** Se existir em claude.ai (Configurações > Conectores), a pessoa entra com a conta
   dela e o conector aparece também no Claude Code com o mesmo login. Se for servidor remoto com login (OAuth), adicione
   com `claude mcp add --transport http <nome> <url>` e peça para ela abrir `/mcp` e entrar.
3. **Chave de API nunca passa pelo chat.** Se o fornecedor só oferece chave, escreva o comando completo com
   `COLE_A_CHAVE_AQUI` no lugar da chave e peça para ela rodar no Terminal do Mac, fora do Claude, trocando o texto pela
   chave. Não peça a chave nem a leia de volta.
4. **Confira.** `claude mcp list` mostra "Connected". Depois faça uma leitura simples (listar contas, arquivos ou
   projetos), nunca uma escrita.
5. **Anúncios.** Conectar não autoriza gastar. Toda ordem que gasta ou publica continua esperando o ok explícito da
   pessoa (`trafego-manual`).

## Armadilhas

- **Colar a saída técnica para a pessoa.** Ela quer saber o que funciona e o que falta, em português comum.
- **Instalar o nível vídeo sem avisar o tamanho.** São ~15 GB e quase uma hora. Pergunte antes.
- **ffmpeg comum no lugar do completo.** Uma atualização do Homebrew pode religar o ffmpeg comum. O diagnóstico acusa
  "ffmpeg completo" e o instalador religa o ffmpeg-full.
- **Misturar versões do numpy.** O `mediapipe` exige numpy 1.x. Não atualize pacotes soltos na `.venv`. Mude
  `requisitos/python-video.txt` e teste numa `.venv` nova com `uv pip install --dry-run`.
- **Recorte de pessoa com MatAnyone.** Fica fora deste instalador, num ambiente separado e com licença só para uso não
  comercial. O passo a passo está em `recorte-de-pessoa`.
