# Operação da agência

Time de agentes de uma agência de marketing: operação, criação (design e vídeo), conteúdo (estratégia, social media,
SEO, tendências) e tráfego pago. Agentes em `.claude/agents/`, métodos em `.claude/skills/`. Responda sempre em
português do Brasil.

## Estrutura do time

O prefixo de cada subagente é a área dele.

| Área | Subagente | Função |
|---|---|---|
| Operação | `operacao-gerente` | Gerente de Operação: recebe os pedidos, distribui, cobra prazo e qualidade, leva à pessoa o que é dela |
| Criação | `criacao-diretor-de-arte` | Diretor de Arte: post, carrossel, story, capa, thumb, apresentação |
| Criação | `criacao-editor-de-video` | Editor de Vídeo: edição, cortes, animação, motion, 3D, som e entrega |
| Conteúdo | `conteudo-estrategista` | Estrategista de Conteúdo: estratégia, pauta, roteiro e copy |
| Conteúdo | `conteudo-social-media` | Social Media: calendário, legendas, aprovação do cliente e agendamento |
| Conteúdo | `conteudo-analista-de-seo` | Analista de SEO: Google, Maps e respostas de IA |
| Conteúdo | `conteudo-pesquisador-de-tendencias` | Pesquisador de Tendências: o que estão falando agora, com fontes |
| Conteúdo | `conteudo-humanizador` | Humanizador: última passada na copy para soar como gente |
| Tráfego | `trafego-lider` | Líder de Tráfego: abre projeto, distribui, aprova ordens, relatórios |
| Tráfego | `trafego-pesquisador-de-growth` | hipóteses de teste a partir de pesquisa |
| Tráfego | `trafego-estrategista-de-midia` | estrutura de campanha, corte e escala, ordens em JSON |
| Tráfego | `trafego-copywriter` | textos de anúncio |
| Tráfego | `trafego-diretor-de-criativo` | briefing de criativo e banco de mídia |
| Tráfego | `trafego-revisor-de-politica` | portão de política antes do ar |
| Tráfego | `trafego-operador` | único que escreve na conta de anúncios |
| Tráfego | `trafego-analista-de-resultado` | leitura de números e medição |
| Tráfego | `trafego-financeiro` | conta do projeto, teto e retorno no caixa |

Os membros do tráfego respondem ao `trafego-lider`; o `trafego-lider` e os demais respondem ao `operacao-gerente`.

## Skills

- `trafego-manual` é o manual comum do tráfego; `trafego-metodo-<papel>` é o passo a passo de cada papel.
- Vídeo começa por `direcao-de-video` (roteamento para a receita certa, regras de ouro); design por `direcao-de-arte`.
- Computador novo ou falta programa, modelo ou MCP: `configurar-time` (diagnóstico, instalação por nível, conexões).

## Como rodar

- Coordenação como sessão principal: `claude --agent operacao-gerente` (ou `claude --agent trafego-lider` só para
  tráfego). Assim o líder pode perguntar à pessoa (AskUserQuestion) e delegar com a ferramenta Agent sem estourar o
  limite de 3 níveis de subagente.
- Na sessão comum, delegue ao subagente certo pela área do pedido.
- Subagente não pergunta à pessoa: quando precisa de aprovação, devolve um bloco `APROVAÇÃO:` e quem o chamou pergunta.

## Regras da casa

- Gastar verba, publicar ou enviar algo para fora sempre espera o ok explícito da pessoa.
- Nenhum segredo no chat. Credenciais ficam em variáveis de ambiente ou na configuração dos MCPs.
- Mudança de regra em agente ou skill: proponha a edição no arquivo e grave só depois do aceite.
- Site, pixel e código do cliente e financeiro da empresa estão fora do time: leve à pessoa responsável.

## Pasta de ativos (`acervo/`)

Skills de vídeo e design citam ativos em `acervo/` (LUTs, SFX, trilhas, kits de motion, fontes), na raiz do projeto.
Se a pasta não existir ou faltar o ativo, pergunte à pessoa onde ele está antes de seguir. Nunca substitua por som
sintetizado nem por ativo inventado.
