# Quando o produto não gera imagem

O filme aprovado foi de um modelo de imagem. Para modelo de vídeo, áudio ou uma ferramenta, a tese continua a mesma: o produto é o enredo e cada cena é prova. Muda o que nasce na tela e quem faz cada peça.

## Quem faz o quê

- **Prova:** só saída do produto anunciado conta como prova. Clipe de modelo de vídeo vem do próprio modelo.
- **Apoio:** quadros-chave, peças de marca e cartazes usam o modelo de imagem padrão da pessoa (Muse Images 1.0). Logo em vetor sai pelo GPT Image 2.6 na API.
- **Entrega:** diga o que é prova do produto e o que é apoio. O filme não pode insinuar que o modelo de vídeo gerou uma peça que veio de outro modelo.

## Enredo por tipo de produto

| Produto | O que nasce na tela | Exemplos de prova |
|---|---|---|
| Modelo de vídeo | Um comercial inteiro de uma marca fictícia | Mesmo personagem em 5 planos, câmera difícil, texto em cena, áudio nativo, reference-to-video |
| Modelo de voz ou música | A campanha sonora da marca | Mesma voz em tons diferentes, troca de idioma, trilha que acompanha a cena |
| Ferramenta do produto | Um trabalho real do começo ao fim | Antes e depois com tempo medido, interface real |

## Troca de cenas para modelo de vídeo

| Cena | Vira |
|---|---|
| `s_logo` | Mantém: a marca do comercial nasce |
| `s_fachada` | Primeiro plano do comercial: imagem parada ganha movimento no reveal |
| `s_trava` | Mesmo personagem ou produto em 5 planos, travado no centro |
| `s_cardapio` | Texto dentro do vídeo, se o modelo sustentar; senão sai |
| `s_outdoor` | Plano mais difícil que o modelo faz. Não amplie: clipe 1080p não aguenta zoom de 3× |
| `s_antesDepois`, `s_alterna` | Edição do mesmo clipe, só com o que mudou |
| `s_gif` | Parede de clipes curtos |
| `s_mural` | Clipes tocando na parede curva |

Recorte, não amplie. Até 1,3× em clipe 1080p; mais que isso, gere em resolução maior.

## Clipes no motor

Extraia em sequência de JPG:

```bash
mkdir -p assets/clipes/plano1
ffmpeg -y -v error -i plano1.mp4 -q:v 3 assets/clipes/plano1/%06d.jpg
```

Registre em `cenas.js`, no topo:

```js
const CLIPES = [['plano1', '/assets/clipes/plano1', 120, 30]];        // nome, pasta, quadros, fps
const JANELAS_CLIPE = [['plano1', 13.3, 17.3]];                       // nome, início e fim no filme
```

Na cena: `quad(vq('plano1', t, 13.3), { w: W, h: H })`. O motor carrega só os quadros em uso e solta os outros, então vários clipes não estouram a memória da placa. O clipe toca em velocidade real, diferente de `gq`, que encaixa um GIF em 2 batidas.

Áudio do clipe entra em `mix.py` com `coloca`, como um efeito: `SFX['plano1'] = le('assets/clipes/plano1.wav')`.

## Custo

Vídeo custa muito mais que imagem por peça. Cote com a ferramenta de geração conectada por MCP e some antes de começar. Se o motor oferecer rascunho, gere todos em rascunho, aprove e só então finalize. Peça o ok da pessoa com o total (AskUserQuestion na conversa principal; como subagente, bloco `APROVAÇÃO:` no recado final) e não gere nada antes dele.

## QA de clipe

Quadro parado não basta para um filme que vende movimento: veja `references/qa.md`, rodada de clipes.
