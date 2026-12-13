# Promo de produto

O padrão é o filme do GPT Image 2.6: `promo-de-produto/motor/cenas.js` reproduz esse filme com a marca-exemplo BRUMA e é a régua. Rode os stills dele (passo 5) antes de começar para ver o nível.

Caminhos: `<receita>` é a pasta `receitas/promo-de-produto/` da skill em uso (por exemplo `.claude/skills/filme-de-lancamento/receitas/promo-de-produto`); `references/...` neste arquivo fica dentro de `<receita>`. `filme/`, `audio/`, `assets/`, `qa/`, `testes/` e `render/` são pastas do projeto do filme, criadas por `novo_projeto.py`; os comandos rodam na raiz dele.

## A ideia do formato

Lista de recursos não prende ninguém. Aqui o produto é o enredo: alguém pede uma coisa simples, e o filme constrói uma marca inteira na frente do público. Cada diferencial aparece porque resolve a próxima etapa, e cada cena é prova, não promessa. O visual e o som seguem uma referência forte (no filme-modelo, o vídeo do FLOW), mas a ideia é nossa.

## O que entrega

- MP4 16:9, 1920×1080, 30 fps, H.264 + AAC, cerca de 45 s, -14 LUFS, pico até -1 dBFS.
- Peças de marca completas: logo em vetor, 12 ou mais imagens, GIFs.
- Registro de QA e nota honesta do que é composição, dramatização ou ainda não existe no produto.

## Mapa da receita

| Caminho em `<receita>` | O que tem |
|---|---|
| `motor/` | Copiado para `filme/` do projeto: `motor.js` (WebGL2), `cenas.js` (filme-modelo), `marca.js` (geometria do logo), `run.mjs` (Chromium na GPU + FFmpeg), `palavra.mjs` (checagem de texto) |
| `audio/` | `mix.py` (mixagem em numpy) |
| `scripts/` | `novo_projeto.py`, `openai_imagem.mjs`, `marcacao.mjs`, `capturar_ui.mjs`, `mede_logo.py`, `contorno_letras.py`, `cola_area.py`, `svg2png.mjs`, `batidas.py`, `medir_audio.py`, `folha.py`, `quadros.py` |
| `references/cenas.md` | Mapa de cada cena: função, tempo, o que trocar, linguagem aprovada. Leia ao montar o storyboard |
| `references/motor.md` | API do motor e erros conhecidos. Leia antes de mexer em `cenas.js` |
| `references/marca-e-foto.md` | Como criar a marca e dirigir as fotos, com prompts que funcionaram. Leia antes de gerar qualquer imagem |
| `references/gpt-image-26.md` | Limites e parâmetros reais da API. Leia antes de usar SVG, GIF ou marcação |
| `references/audio.md` | Trilha, efeitos, grade e mixagem. Leia antes do som |
| `references/produto-video.md` | Produto que não gera imagem: enredo, troca de cenas, clipes no motor. Leia se o filme não for de modelo de imagem |
| `references/qa.md` | Rubrica e como rodar a revisão independente. Obrigatória |

Ativos que não vêm com a receita: o kit de efeitos `audio/sfx/` (15 FLAC, lista em `references/audio.md`) e a pasta `motor/a/` (fontes Inter Tight e Panchang, logo do produto, ícones). `novo_projeto.py` copia `audio/sfx/` e falha sem ela; `cenas.js` avisa "fonte faltando". Ponha os dois em `<receita>` antes de criar o projeto, ou peça à pessoa.

## Antes de tudo

- **GPU:** o `run.mjs` imprime `GPU:`. Se aparecer SwiftShader ou llvmpipe, conserte antes: fica cerca de 10 vezes mais lento.
- **Ferramentas:** Node, Playwright (`npm i playwright && npx playwright install chromium-headless-shell` na raiz do projeto, ou `PLAYWRIGHT_MODULE`), FFmpeg, Python com numpy, Pillow e opencv.
- **Geração:** a ferramenta de geração de imagem conectada por MCP e o MCP do Epidemic para música e efeitos; sem eles, diga isso e peça à pessoa. Chave da OpenAI só em arquivo local apontado pela variável `OPENAI_API_KEY_FILE`, combinado com a pessoa. Nunca peça a chave no chat, nunca imprima, e apague o arquivo ao terminar.
- **Dinheiro:** imagem cobra crédito. Se a pessoa ainda não autorizou gastar neste filme, cote e peça o ok (AskUserQuestion na conversa principal; rodando como subagente, pare e devolva um bloco `APROVAÇÃO:` com o valor). Nada é gerado antes do ok. Um filme de imagem custa cerca de 5.000 créditos na ferramenta de geração e US$ 5 na API, contando refações. Vídeo custa bem mais: some por segundo antes de começar.
- **Tempo:** 0,45 s por quadro na RTX 4070 SUPER, cerca de 11 minutos por render completo. Teste por quadros e só depois renderize tudo.

## Fluxo

### 1. Provar antes de escrever

Crie o projeto: `python <receita>/scripts/novo_projeto.py "<pasta do projeto>"`.

Confirme que o modelo existe de verdade (a listagem de modelos da ferramenta de geração, `listar_modelos`). Sem ele, pare e pergunte: filme sem teste real não sai.

Levante do produto: modelos, preço, limites, formatos e o que está exposto na interface. `references/gpt-image-26.md` é o exemplo de levantamento. Faça testes reais de cada diferencial e anote em `testes/resultados.jsonl`, uma linha por teste: `{"id", "http", "ms", "modelo", "formato", "custo"}`. Monte esta tabela e mostre à pessoa as lacunas antes de gastar com o lote:

| Diferencial | Prova real | Cena | Existe no produto hoje? |

Sem prova, a frase não entra. Se o recurso só existe na API e o filme diz "agora no <produto>", isso é decisão da pessoa, não detalhe: ou o recurso entra no produto, ou a cena sai. Número na tela precisa valer para o que aparece na tela.

### 2. Marca com conceito

Leia `references/marca-e-foto.md`. A marca precisa caber numa frase, ter uma cor e uma referência cultural de verdade. Gere o logo em vetor, com várias opções, e escolha olhando. Monte lockup horizontal e vertical e suba cada um como referência separada: prancha com vários logos é copiada inteira nas peças.

Se o produto não gera imagem, leia `references/produto-video.md` antes: ele define quem faz cada peça.

### 3. Teste de estilo, depois o lote

1. Gere 5 imagens de teste (arquitetura, pessoa, produto, mão, gráfico) e olhe em tamanho cheio.
2. Corrija a direção e dispare o lote inteiro de uma vez.
3. Rode a revisão independente de `references/qa.md`. Refaça o que reprovar, não disfarce.
4. Peças finais vão para `assets/final/` com os nomes que `cenas.js` espera.

Ao terminar uma peça com um objeto recorrente (lata, xícara, máquina), passe a imagem aprovada como referência das seguintes. Assim o objeto não muda de proporção entre as peças.

### 4. Interface real

Interface recriada tem cara de HTML. Capture a real com `node testes/capturar_ui.mjs` e ajuste as medidas de `s_ui` (`references/cenas.md`).

### 5. Storyboard

1. Escolha a trilha agora (`references/audio.md`): os tempos dependem dela. Mantenha 88 BPM, ou refaça os tempos.
2. Reescreva `filme/marca.js` com o logo novo.
3. Adapte `filme/cenas.js` cena por cena. Mantenha a linguagem de movimento do modelo e troque o conteúdo dentro da mesma janela de tempo. Mover ou tirar cena tem receita em `references/motor.md`.
4. Rode por quadros e olhe a folha:

```bash
node filme/run.mjs stills 1.2,2.9,5.2,10.0,12.0,14.6,17.6,19.7,23.4,25.6,27.6,28.8,30.3,31.6,33.6,36.4,38.2,39.3,41.5,44.5 qa/stills 6
python <receita>/scripts/folha.py qa/stills qa/stills.jpg 4 500
```

5. `node filme/palavra.mjs` precisa terminar com zero palavras soltas e vocabulário limpo.

As placas provisórias deixam ver o movimento antes das imagens existirem. O render final se recusa a rodar enquanto faltar imagem.

### 6. Som

Leia `references/audio.md`. Com a trilha já escolhida, meça a grade com `batidas.py`, refaça os blocos em `audio/mix.py` e rode `python audio/mix.py`.

O modelo não escuta. Confira com `medir_audio.py` que cada batida importante sobe na hora da imagem, e diga isso na entrega.

### 7. Render

```bash
node filme/run.mjs video render/video.mp4 0 <NFRAMES> 16
ffmpeg -y -v error -i render/video.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a aac -b:a 256k -shortest render/<NOME>_16x9.mp4
```

`NFRAMES` é a duração vezes 30. O master sai no encoder de hardware da máquina (VideoToolbox no macOS, NVENC com NVIDIA; sem eles, libx264); a entrega passa por libx264 de propósito, para o arquivo final ficar menor com a mesma qualidade. Rode o render com `run_in_background` da ferramenta Bash e confira duração, quadros e LUFS no arquivo final.

### 8. QA do arquivo final

Tire quadros do arquivo final com `quadros.py` e rode a revisão independente de novo. Corrija os bloqueios e repita até sair limpo. Revisor vê quadro parado: avise a pessoa que movimento e som não passaram por ele.

### 9. Entrega

Entregue o arquivo com o caminho completo e peça a revisão da pessoa. Diga em poucas linhas:

- o que está no filme;
- o que a pessoa precisa decidir antes de publicar (recurso fora do produto, frase sustentada por colagem, cena dramatizada);
- o que não foi conferido (movimento, som);
- quanto custou;
- que a chave foi apagada.

Depois ofereça o 9:16.

## Regras que mais derrubam

1. **Realismo é parecer fotografado de verdade, nunca parecer velho.** Prédio acabado, embalagem amassada, avental sujo e cardápio plastificado reprovam. Foto de campanha real é nova, limpa e bonita.
2. **Marca bonita e conceitual.** Marca genérica não passa, mesmo com foto perfeita.
3. **Serviço profissional.** Café é máquina de expresso, não bule. Vale para qualquer setor: mostre como o profissional faz.
4. **Final no logo horizontal oficial.** Nunca use ícone quadrado como logo. O filme termina na tela do lockup, sem cartão extra.
5. **Recurso precisa parecer o que é.** GIF é loop, repetição e reação; uma porta subindo uma vez parece vídeo ruim. Pergunte como a pessoa reconhece aquele recurso na vida real.
6. **Honestidade.** Sem número medido não há número. Se refez peças depois do lote, o tempo do lote não vale para elas: o número sai do filme. Composição e dramatização são ditas na entrega.
7. **Marca de terceiro.** Logo de outra empresa só com autorização. Nome do modelo pode aparecer; "×" sugere parceria.
8. **Efeito com causa.** Todo efeito precisa de motivo no enredo. Nada de brilhinho, varinha ou partícula mágica.

## Regra universal: nunca palavra solta

Nenhuma letra ou palavra curta (até 4 letras) sozinha numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao lado da palavra-chave ou tire o letreiro se for só um conector. Exceção: termo-chave de destaque grande e colorido. Antes de renderizar, rode `node filme/palavra.mjs` e só renderize com zero.
