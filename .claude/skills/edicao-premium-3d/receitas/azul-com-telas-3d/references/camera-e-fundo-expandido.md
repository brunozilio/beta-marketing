# Fundo expandido e câmera virtual

## Por que não há recorte

Recorte da pessoa de cabelo cacheado sobre fundo azul ou branco não fica bom: SAM + RVM, roto em 1440, pymatting e despill
deixam borda no cabelo. No lugar: câmera parada → expandir o fundo com IA e fazer um jogo de câmera grande no quadro alargado.

O vídeo real nunca é recortado, então não há borda para quebrar, e sobra espaço lateral para texto e movimento.

## Placa por cenário (`motion/fundo_expandido/`)

Cenário = mesma câmera, luz, roupa e lugar (ex.: `couch_beige`, `couch_pink`, `counter_pink`).

1. Pegue um quadro 4K JÁ graduado (o look aprovado) com a pessoa e ponha numa tela 2048² com laterais cinza.
2. Na ferramenta de imagem conectada por MCP, com Muse Images 1.0, peça para estender o fundo com o centro idêntico. Cerca de 10 créditos. Sem ferramenta conectada, diga isso e peça a placa à pessoa.
3. Upscale para 3840² e alinhamento ECC afim só no fundo (ecc ≥ 0,94). Confira num teste "largo" e num "lateral".
4. Salve `<cenario>_placa.png` (mais `_quadro.png`, `_tela.jpg` e os testes).
5. O `base.largo()` monta o quadro largo:
   - vídeo real no centro, `EXP = 840` px de placa de cada lado;
   - costura em rampa de `COSTURA = 240` px dentro da borda do vídeo.
6. O `cam.py` trabalha em coordenadas desse quadro largo.

A conferir em cada projeto: mão que atravessa a costura e emenda visível em pans grandes.

## Câmera (`cam.py` + `dsl.fim()`)

- **Alternância por corte:** cada plano entre cortes secos alterna aberto (fator 1,0) e fechado (`fechado = 1.30`), com deriva lenta de 3,5% dentro do plano. É o "ângulo novo a cada corte".
- **Punches** (`D.punch(t, fator)` ou `D.F(..., zoom=1.32)`): o fator é absoluto e vale até o próximo corte.
- **Volta de cena cheia:** `_volta` alterna `zoom_volta = [1.32, 1.0]`, para nunca sobrar 1–4 quadros de outro take.
- **Troca instantânea é DEGRAU** (dur < 0,01). Uma rampa de 1 ms cai entre quadros e pisca um quadro.
- **Motion blur só nos movimentos.** Nunca amostra através de corte, punch ou troca seca (`amostras()` exclui os degraus).
- **`_consolidar_trocas`:** troca seca 1–4 quadros depois de outro evento (corte, borda de cena, outra troca) vai para cima dele. Fica uma troca só, sem enquadramento intermediário.
- **`_encostar_cenas`:** tela cheia que começa até 4 quadros depois de um corte, ou termina até 4 antes, encosta no corte.

## Destaque (`D.recorte(a, b, spec)` → `dsl.destaque`)

Substitui o recorte: a câmera vai até a pessoa ficar grande na borda, com METADE do rosto cortada pela borda (o = 0,96 ou 0,04, zoom 1,70). O bloco de letreiro entra do outro lado, preso ao cenário.

**Movimento** (lento e suave):
- 18 quadros (0,75 s), curva "suave" (bezier 0,65 0 0,35 1);
- a janela inteira desliza do enquadramento de antes ao de depois (`cam.travessias`: pan e zoom na mesma curva);
- obturador 360°, até 48 amostras, passo de 3 px;
- a ida começa em a − 0,3·D: o letreiro anterior fica até o fim da palavra e sai em 0,35·D;
- o bloco entra no pouso e sai voando na volta.

**NUNCA atravessar corte** (com o deslize lento, o rosto pula no corte):
- corte perto da ida → a câmera sai 0,5 quadro depois do corte;
- corte perto da volta → pousa 1 quadro antes (volta de 16 quadros);
- `_contraste_destaque` garante troca de enquadramento ≥ 12% em todo corte vizinho;
- o bloco sai no meio da volta, com a última linha ≥ 0,25 s na tela.

**Som:** whoosh suave no meio do movimento. O best_whoosh forte é só para movimentos rápidos.

Não use a versão "chicote" (8 quadros, 540°): é rápida demais.

## Jump cut

Corte com a pessoa dos dois lados e o mesmo enquadramento pede um leve punch-in no corte.

- Rode `python jump_cuts.py`. Ele lista cortes com a pessoa dos dois lados onde o zoom muda < 8% e o centro anda < 6% da janela.
- No roteiro, logo depois do `F()` do letreiro daquele trecho, chame `D.suavizar_corte(t)`. Ele:
  - põe punch 1,15 no quadro EXATO do corte (`D.corte(t)`);
  - termina no corte o letreiro que o atravessava.
- Use 1,15 dos dois lados:
  - aberto → leve punch-in;
  - fechado (1,30) → abre levemente para 1,15. Também resolve.
- Um tempo arredondado (ex.: 13,64 em vez de 13,6386) deixa o 1º quadro com o enquadramento velho, ou seja, uma piscada. Por isso existe `corte(t)`.

## Rosto

- **`rosto.py`** rastreia o rosto quadro a quadro. Isso alimenta:
  - a proteção do texto;
  - o centro da câmera fechada (`_janela`: quanto mais fechado, mais centrado no rosto);
  - o "metade do rosto na borda" do destaque.
- **Durante os movimentos do destaque**, o `_rosto` ignora os quadros (a janela ali é interpolada).
