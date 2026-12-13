# GPT Image 2.6: o que foi medido

Medido em testes reais. Se o filme for de outro modelo, faça o mesmo levantamento antes de escrever qualquer frase.

## Modelos e preço

`gpt-image-2.6-flare` (rápido) e `gpt-image-2.6-sunburst` (edição fina). Texto US$ 5/M, imagem de entrada US$ 8/M, saída US$ 30/M.

Na plataforma de geração da agência: motor `gpt-image-2-6`, `variante` flare ou sunburst, cotas de 82 créditos em 2K, +11 a 12 por referência, 147 em 4K com referência. Saída em JPEG. `editar_imagem` sem `proporcao` em imagem 21:9 falha: passe `proporcao`.

A plataforma também faz `formato: "gif"` (loop de 12 quadros, 136 créditos, aceita referências), `formato: "vetor"` (SVG só por texto, 50 créditos) e `marcacao` em `editar_imagem` (URL de um PNG transparente do tamanho da primeira imagem, sem custo extra). Para mais de 12 quadros ou outro ritmo, use a API direta.

## Rotas

- `POST /v1/images/generations`: geração, sem imagem de entrada.
- `POST /v1/images/edits`: com `images: [{ image_url }]`, aceitando data URL.

`<receita>/scripts/openai_imagem.mjs` resolve a rota sozinho. Campos `imagem`, `referencias` e `marcacao` são caminhos locais.

## SVG

`output_format: "svg"` com `svg: { model: "gpt-6-luna" }` (o `gpt-6-sol` custa até 30 vezes mais e a qualidade ficou parecida), de 15 a 130 s. Às vezes volta 502: repita. Texto em círculo deu 502 duas vezes. Logos de formas simples saem limpos, com `path` e `rect` legíveis, e o motor consegue desenhar âncoras reais.

## GIF

`output_format: "gif"`, `frame_count` de 2 a 16 na referência da API (o guia cita 64; o filme usou até 16), `frame_duration_ms` de 20 a 2000, tamanho múltiplo de 16.

O GIF nasce de uma folha de quadros, e a folha tem limite (lado até 3840, 8,29 MP):

| Quadros | Maior tamanho |
|---|---|
| 16 | 720×720 |
| 12 | 960×720 |
| 9 | 960×960 |

Cerca de US$ 0,15 e 40 s cada. Para ampliar na tela, prefira 12 quadros a 960×720 e `quality: "high"`.

O que sai bem: loop gráfico, stop-motion, reação humana, macro de líquido, objeto girando. O que sai mal: movimento fotográfico com muito detalhe parado, porque o cenário muda de quadro para quadro.

Prompt de reação que funcionou: "Vídeo curto em loop, câmera parada, plano fechado do peito para cima. [Pessoa], camisa branca nova, limpa e bem passada, sem nenhuma mancha, de olhos fechados e cara de sono, leva uma xícara à boca, toma um gole e abre os olhos de repente, bem desperta, depois sorri. Fundo liso de parede branca limpa, luz suave de janela, sem sombras na parede."

Para animar peça existente, mande a foto como `imagem`. Quadros de fundo branco podem vir transparentes.

## Marcação

`markup: { image_url }` junto de `images`, PNG transparente do mesmo tamanho da foto. Segunda imagem como referência de logo funciona.

- Escreva o que cada risco significa, em lista numerada, e diga que os traços não fazem parte da foto.
- Riscar à mão com traço fino faz a letra sair fina. Riscar o contorno da letra pesada mantém o peso (`contorno_letras.py`).
- Peça a luz da cena: sem isso, o interior da loja veio âmbar. "Mesma luz neutra do dia, sem nenhuma luz amarela."
- O resto da foto muda pouco, mas muda. Se a frase do filme promete que nada mais muda, a promessa precisa de colagem, e isso vai para a entrega.

## Máscara

`mask` e `markup` são mutuamente exclusivos. Na prática `mask` deixou a área em preto e redesenhou em volta. Para trocar um texto, edite pela plataforma e traga só a área com `cola_area.py`.

## Outros

`complexity` low, medium e high não mudaram tokens nem tempo no teste. 4K 16:9 aceita `3840x2160` e rendeu bem em zoom de 3×.
