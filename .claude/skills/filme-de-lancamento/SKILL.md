---
name: filme-de-lancamento
description: Faz filme de lançamento de produto, recurso ou ferramenta em que o produto é o enredo e cada diferencial é provado em cena, com interface real capturada, peças de marca, trilha editada para a imagem, QA por quadros e nota honesta na entrega; inclui o manifesto narrado estilo "promo clean". Use quando pedirem "filme de lançamento", "vídeo de lançamento do produto", "promo da ferramenta", "igual ao filme do GPT 2.6", "igual ao do Clone", "promo clean", "igual ao lançamento do MAGI-2", "manifesto estilo wiive". Não use para explicativo com personagem 3D (use `animacao-explicativa`).
---
# Filme de lançamento

## Qual receita

| Pedido | Receita |
|---|---|
| filme de ~45 s, 16:9, em que um pedido simples vira uma marca inteira (modelo de imagem, vídeo, voz ou ferramenta), "igual ao filme do GPT 2.6" | `receitas/promo-de-produto.md` |
| promo de 25 a 32 s de uma ferramenta da plataforma da agência com a interface real, "igual ao do Clone"; vídeo de marca de cliente no motor Motion | `receitas/promo-de-ferramenta.md` |
| manifesto narrado de 45 a 55 s com texto cinético e imagens geradas, "promo clean", "igual ao MAGI-2" | `receitas/promo-clean-cinema.md` |

A régua de motion da casa está em `references/motion-e-promo.md`; as receitas resumidas em `references/motion-e-promo-receitas.md`; render e som em `references/motion-e-promo-render.md`.

## A ideia do formato

Lista de recursos não prende ninguém. **O produto é o enredo**: alguém pede uma coisa simples e o filme constrói o resultado na frente do público. Cada diferencial aparece porque resolve a próxima etapa, e cada cena é prova, não promessa. O visual e o som podem seguir uma referência forte, mas a ideia é nossa.

## Entrega

Promo de produto e de ferramenta: MP4 16:9, 1920x1080, 30 fps, H.264 + AAC, -14 LUFS, pico até -1 dBTP; depois ofereça o 9:16. O manifesto (promo clean cinema) sai em 1:1 1080x1080 25 fps por padrão, com master e versão web, como manda a receita dele. Junto, um registro de QA e uma nota honesta do que é composição, dramatização ou ainda não existe no produto.

## Fluxo

Vale para o promo de produto e o de ferramenta. O manifesto tem fluxo, som e QA próprios em `receitas/promo-clean-cinema.md`.

### 1. Provar antes de escrever
Levante do produto: o que faz, preço, limites, formatos e o que está exposto na interface. Faça testes reais de cada diferencial e anote cada um (status, tempo, custo). Monte a tabela e mostre as lacunas a quem pediu antes de gastar:

| Diferencial | Prova real | Cena | Existe no produto hoje? |

Sem prova, a frase não entra. Recurso que só existe fora do produto ("agora no produto") é decisão da pessoa responsável: ou o recurso entra no produto, ou a cena sai. Número na tela vale para o que aparece na tela.

### 2. Direção e modo
Escolha um modo pelo pedido (pedido explícito ganha): **premium** (uma ideia por plano, transições de continuidade, BPM ~100 a 118, no máximo 2 cortes secos e 1 quadro de flash) ou **hype** (até ~128 BPM, mais cortes). Entre direções possíveis (keynote limpo, editorial de luxo, hype, produto na mão, minifilme), nunca repita a última da mesma marca; ofereça 2 ou 3 quando perguntar. Identidade (cores, tipografia, logo) só da skill de marca.

### 3. Interface real
Interface recriada tem cara de HTML. Capture a interface real (navegador automatizado em resolução alta, estados preenchidos e ativos injetados com a própria marcação do produto, cliques reais para trocar de estado), salve as placas e as caixas de cada elemento. Nunca capture vidro transparente como elemento solto (sai corrompido): recorte sobre placa opaca. Use exemplos reais da biblioteca de mídia do cliente quando existirem.

### 4. Quadro de design, depois storyboard
Pose 8 a 12 quadros-chave parados e revise numa folha ANTES de animar. Estrutura típica: gancho (0 a 4 s, a "mágica" em um visual + título em duas linhas), a interface entrando, passos numerados com arquivo ou cursor caindo, o recurso especial, três batidas de clique, botão de gerar aceso com progresso, o resultado (antes e depois na batida), a galeria recuando ("a tela vai para trás") com a frase de promessa, cartão final com o logo. Tempos presos à grade da música (batida n = n x 60 / BPM): escolha a trilha antes do storyboard.

### 5. Peças de marca e imagens (quando o filme precisa criar)
Marca com conceito (cabe numa frase, tem uma cor e uma referência cultural de verdade), logo em vetor com opções, lockups horizontal e vertical. Teste de estilo com 5 imagens (arquitetura, pessoa, produto, mão, gráfico) antes do lote. Objeto recorrente: passe a imagem aprovada como referência das seguintes. Revisão independente das peças; refaça o que reprovar, não disfarce. Geração paga só com cotação e ok da pessoa (AskUserQuestion na conversa principal; como subagente, bloco `APROVAÇÃO:` no recado final).

### 6. Motor e revisão por quadros
Tudo determinístico a partir do tempo. Câmera com easing (exponencial nos chicotes, assentamento suave), motion blur em todo movimento rápido, nada teletransporta sem um corte na batida. Título nunca sobre interface movimentada sem um véu de profundidade de campo; nada cortado na borda. Rode stills, monte a folha, leia, corrija, repita. Nenhuma palavra curta sozinha numa linha.

### 7. Som
Uma trilha única por filme, editada para a imagem: respiro antes das viradas, silêncio antes do drop, drop na revelação do resultado ou do logo, fim natural da faixa no cartão final. Efeitos com orçamento (no máximo 8 a 10 por 30 s no modo premium), cada um com motivo, de biblioteca real em vez de sintetizados, 10 a 16 dB abaixo da música. Confira por medição que cada batida importante sobe na hora da imagem: você não ouve, diga isso na entrega.

### 8. Render, QA e entrega
Teste um segundo do chicote mais rápido antes do render inteiro. QA do arquivo final por quadros com revisão independente; avise que movimento e som não passaram pelo revisor de quadros. Na entrega, em poucas linhas: o que está no filme, o que precisa de decisão antes de publicar (recurso fora do produto, cena dramatizada, estado de interface injetado), o que não foi conferido e quanto custou.

## Regras que mais derrubam

1. **Realismo é parecer fotografado de verdade, nunca velho**: prédio acabado, embalagem nova, ambiente limpo e bonito.
2. **Serviço profissional**: mostre como o profissional faz (café é máquina de espresso, não bule).
3. **Final no logo horizontal oficial**, sem cartão extra; nunca ícone quadrado como logo.
4. **Recurso precisa parecer o que é** (GIF é loop e reação; uma porta subindo uma vez parece vídeo ruim).
5. **Honestidade**: sem número medido não há número; composição e dramatização são ditas na entrega; números e preços só como a interface mostra.
6. **Marca de terceiro** só com autorização; "x" entre marcas sugere parceria.
7. **Efeito com causa**: nada de brilhinho, varinha ou partícula mágica sem motivo no enredo. Um acento de cor por vez.
8. Chave de API de serviço externo só por variável de ambiente ou arquivo local combinado com a pessoa, nunca no chat; apague ao terminar.

## Arquivos desta skill

Régua, receitas resumidas, render e som:
- `references/motion-e-promo.md`: a régua de motion da casa (nada com cara de HTML), leis de movimento, catálogo de costuras, letra animada em números e como ler crítica vaga.
- `references/motion-e-promo-receitas.md`: resumo de cada receita aprovada de motion e de promo, para escolher e não repetir erro.
- `references/motion-e-promo-render.md`: pegadinhas medidas de HyperFrames, Chromium, ffmpeg, motion e Blender, e o som do motion.

Promo de produto (`receitas/promo-de-produto.md`), motor WebGL2 próprio:
- `receitas/promo-de-produto/references/cenas.md`: mapa de cada cena do filme-modelo, o que trocar, peças por nome e linguagem aprovada.
- `receitas/promo-de-produto/references/motor.md`: comandos, API e erros conhecidos do motor.
- `receitas/promo-de-produto/references/marca-e-foto.md`: como criar a marca e dirigir as fotos, com prompts que funcionaram.
- `receitas/promo-de-produto/references/gpt-image-26.md`: limites e parâmetros medidos do GPT Image 2.6 (SVG, GIF, marcação, máscara).
- `receitas/promo-de-produto/references/audio.md`: trilha, grade de batidas, efeitos, mapa de som e conferência por medição.
- `receitas/promo-de-produto/references/produto-video.md`: quando o produto não gera imagem: quem faz cada peça e troca de cenas.
- `receitas/promo-de-produto/references/qa.md`: rubrica de reprovação e como rodar a revisão independente.
- `receitas/promo-de-produto/motor/`: `motor.js` (motor WebGL2 com motion blur real), `cenas.js` (storyboard do filme-modelo), `marca.js` (geometria do logo), `run.mjs` (servidor local + Chromium na GPU + FFmpeg), `palavra.mjs` (checagem de palavra solta).
- `receitas/promo-de-produto/audio/mix.py`: mixagem do filme-modelo em numpy; troque os blocos `sec` pela trilha nova.
- `receitas/promo-de-produto/scripts/`: `novo_projeto.py` (cria o projeto), `openai_imagem.mjs` (API de imagens direta), `capturar_ui.mjs` (captura real da interface), `marcacao.mjs` (riscos sobre a foto), `contorno_letras.py`, `cola_area.py`, `mede_logo.py`, `svg2png.mjs` (peças e logo), `batidas.py`, `medir_audio.py` (som por medição), `folha.py`, `quadros.py` (folhas de contato).

Promo de ferramenta (`receitas/promo-de-ferramenta.md`): pipeline JavaScript + Playwright + FFmpeg com interface real capturada.

Promo clean cinema (`receitas/promo-clean-cinema.md`), motor em Python:
- `receitas/promo-clean-cinema/engine/promo.py`: motor de imagem que reproduz o look aprovado (texto creme, flashes, cartões, grão).
- `receitas/promo-clean-cinema/engine/mixlib.py`: biblioteca de mixagem (voz, trilha em camadas, SFX por evento, lettering).
- `receitas/promo-clean-cinema/engine/gen_audio.py`: gera e confere voz, SFX e trilha no ElevenLabs.
- `receitas/promo-clean-cinema/engine/qc.py`: QA do arquivo exportado (folha, tira, quadro exato, sincronia, volume, caudas).
- `receitas/promo-clean-cinema/engine/render_all.sh`: renderiza o `edit.py` em pedaços paralelos e junta.
- `receitas/promo-clean-cinema/engine/finish.sh`: loudnorm em 2 passagens (−14 LUFS / −1 dBTP) e mux do master e da versão web.
- `receitas/promo-clean-cinema/templates/brief.md`: brief a preencher antes de gerar qualquer coisa.
- `receitas/promo-clean-cinema/templates/edit_template.py` e `mix_template.py`: modelos de linha do tempo e de mixagem para copiar ao projeto.
- `receitas/promo-clean-cinema/reference/ANALISE_referencia_wiive.md`: análise quadro a quadro do manifesto "wiive", a referência de estilo.
- `receitas/promo-clean-cinema/reference/shots_magi2.md`: planos do lançamento MAGI-2 com os prompts que funcionaram e os que reprovaram.
- `receitas/promo-clean-cinema/reference/magi2_launch/`: `edit.py` e `mix.py` do filme aprovado sobre o motor, os originais `render_original.py` e `mix_original.py`, e `gen_music2.py` (trilha).
