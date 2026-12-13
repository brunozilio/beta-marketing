---
name: recorte-de-pessoa
description: Tira a pessoa do fundo num vídeo filmado sem fundo verde, com alfa de verdade em cabelo e motion blur, pelo padrão RecorteIDEAL 1.0 (SAM 2.1 por cliques num quadro nítido + MatAnyone 2 na GPU local), com QA eliminatório e escolha do motor pela licença. Use quando pedirem "recorta a pessoa", "rotoscopia", "texto atrás da cabeça", "palavra atrás do corpo", "troca o fundo do vídeo", "a borda do cabelo tá ruim". Não use para fundo verde real (chroma key no ffmpeg) nem para foto ou asset parado (BiRefNet).
---

# Recorte de pessoa: padrão RecorteIDEAL 1.0 (RECORTE PERFEITO)

Padrão da casa para tirar a pessoa do fundo num vídeo filmado **sem fundo verde**. Substitui o SAM sozinho (borda em degrau) e soluções quadro a quadro / MediaPipe (flicker e borda mole) sempre que a licença permitir (veja **Licença** abaixo).

## Arquitetura do fluxo RECORTE PERFEITO

O fluxo opera em **quatro estágios determinísticos**:

```text
[Bruto limpo (sem legenda nem grafismo)]
   │
   ├─ 1. recorte_util.py planos + grade ────► cliques.json (1 item por plano ou sub-plano)
   │
   ├─ 2. recorte_local.py na GPU local (CUDA ou Apple MPS; CPU funciona, mas lento):
   │     ├─ RecorteSAM 1.0 (SAM 2.1 float32, 2 passos) ──► mask_NN.png (~2 s)  [GATE 1]
   │     └─ RecorteIDEAL 1.0 (MatAnyone 2 bidirecional) ──► pha/NNNNN.png + tempos.json
   │
   ├─ 3. recorte_util.py montar [--cor-frente] ─► pessoa.mov (ProRes 4444) + previa.mp4 + folha.jpg
   │
   └─ 4. recorte_util.py qa [--cor-frente] ─────► qa_report.json (PASS/WARN/FAIL) + qa_erros.jpg (4 fundos) [GATE 2]
```

1. **RecorteSAM 1.0 (SAM 2.1, Meta, Apache-2.0):** recebe cliques positivos/negativos (e caixa opcional) em **um único quadro nítido** do plano, roda em **`float32` limpo** (sem `bf16`) e em **2 passos** (1ª passada multimáscara -> escolhe maior IoU previsto -> 2ª passada refinando com `mask_input`) para devolver a máscara binária exata (`mask_NN.png`).
   - `tiny` (39 M, ~156 MB): padrão rápido para planos limpos e poses estáveis.
   - `large`: obrigatório quando há **cabelo fino ao vento, contraluz ou silhueta complexa**, combinado com resolução nativa (`--max-size -1`).
2. **RecorteIDEAL 1.0 (MatAnyone 2, CVPR 2026):** recebe `mask_NN.png` e propaga um **alfa de matting 8 bits** nos dois sentidos (para a frente até `fim` e para trás até `inicio`) a partir do quadro do clique, fatiando vídeos longos em pedaços (`--pedaco 600`) com reancoragem pela última máscara. Preserva meio-tom real nos fios de cabelo, barba e motion blur sem flicker entre quadros.

## Quando usar e quando não

- **Use:** palavra-tese ou texto atrás do corpo, cabeça atravessando a emenda da tela dividida, objeto 3D passando atrás da pessoa, troca ou desfoque de fundo, palco escuro só no destaque.
- **Recorte só onde precisa (R52, em `.claude/skills/tecnicas-de-movimento-e-camera/SKILL.md`):** apenas os trechos com elemento atrás (mais **3 quadros de folga** de cada lado), nunca o vídeo inteiro. O restante do A-roll fica intacto.
- **Fundo verde de verdade, bem iluminado:** chroma key é melhor, determinístico e gratuito. Use `chromakey` + `despill` do ffmpeg.
- **Objeto parado, foto ou asset gerado:** não é este caso. Use o recorte de imagem das receitas (BiRefNet, ou `.claude/skills/edit-falando/receitas/falando-premium-emocional/motor/recorte_verde.py` para asset gerado sobre verde).
- **Pessoa que entra no quadro só depois do primeiro quadro do plano:** marque `"quadro"` onde ela já aparece inteira. A propagação anda para trás e para a frente dali.

## Licença (ler antes de cada trabalho)

- **RecorteSAM 1.0 / SAM 2.1:** Apache-2.0. Uso livre, inclusive comercial.
- **RecorteIDEAL 1.0 / MatAnyone e MatAnyone 2:** **S-Lab License 1.0, só uso não comercial.** Para uso comercial a licença manda pedir autorização aos autores, do S-Lab da NTU, pelo contato do README e do LICENSE de `github.com/pq-yang/MatAnyone2`.
- **Licença comercial registrada pela pessoa responsável:** nenhuma. Quando houver, a pessoa responsável escreve aqui a data e o escopo.
- **Sem licença comercial**, o MatAnyone só entra em teste interno, estudo, conteúdo próprio não monetizado e prévia de aprovação. Trabalho pago de cliente, anúncio e conteúdo monetizado usam o **motor comercial**: o combo **SAM 2.1 + RVM** (`.claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/motor/eng/roto_combo_ref.py`). O RVM é GPL-3.0, que rege o código e não o vídeo que ele produz.
- **Na dúvida se o trabalho é comercial, ele é.** Diga em uma linha qual motor usou e por quê.
- **Não confie em wrapper que se diz "Apache"** (há nós de ComfyUI assim). A licença que vale é a do repositório oficial.

## Passo a passo operacional

Os scripts ficam em `scripts/` (`recorte_util.py` e `recorte_local.py`, os dois na máquina local; o `recorte_local.py` usa a GPU local). Os comandos abaixo partem da pasta da skill; de outra pasta, use o caminho `.claude/skills/recorte-de-pessoa/scripts/...`. Guias complementares em `references/playbook-rotoscopia-perfeita.md` e `references/checklist-rotoscopia.md`.

### 1. Bruto limpo (nunca o editado)
Recorte sempre do bruto ou do intermediário de base cortada, **sem legenda nem grafismo queimado**.
- Com clique faltando sobre uma letra branca em cima da pessoa, a letra vira buraco no alfa.
- Com clique sobre a letra, ela fica opaca e vai junto para o fundo novo. Nos dois casos reprova.
- **Base 4K:** por padrão (`--max-size 1080`), o script reduz para 1080 no menor lado e devolve o alfa ampliado à resolução da fonte. Para fluxo 1080p nativo, gere o intermediário em 1080 antes.

### 2. Divida por planos de câmera (`planos`)
```bash
python3 scripts/recorte_util.py planos base.mp4 cliques.json --limiar 0.35
```
- **Um plano de câmera por item, sempre.** Nem o RecorteSAM 1.0 nem o RecorteIDEAL 1.0 sabem que houve corte: atravessar um corte faz os dois "grudarem" na pessoa ou no grafismo seguinte (medido).
- Apague do `cliques.json` os planos sem pessoa e os trechos que não precisam de recorte.
- Encurte `inicio`/`fim` às janelas com elemento atrás + **3 quadros de folga** de cada lado (R52).

### 3. Escolha um quadro nítido por plano (e sub-planos em viradas fortes)
- Defina `"quadro"` como um quadro **nítido** (sem motion blur), com a pessoa inteira e a pose mais aberta possível. Quadro borrado gera máscara ruim e o erro se propaga pelo plano inteiro.
- **Sub-planos:** se dentro do mesmo plano de câmera a pose, a silhueta ou a luz mudarem muito (mão sobe ao cabelo, rosto vira de frente para perfil contraluz, mecha grande voando), divida o plano em **sub-planos contíguos** alinhados aos saltos de movimento, cada um com seu `"quadro"` nítido e seus cliques próprios (ex.: `0..47 (q28)`, `48..75 (q64)`, `76..123 (q100)`).

### 4. Gere a grade de coordenadas (`grade`)
```bash
python3 scripts/recorte_util.py grade base.mp4 QUADRO grade.jpg
```
Abra `grade.jpg`: malha a cada 100 px (destaque vermelho a cada 500 px) em pixels reais da fonte.

### 5. Preencha o `cliques.json` (e overrides por plano)
- **Positivos (`pos`):** rosto, topo da cabeça, **cada massa de cabelo solto** (esquerda, direita, pontas inferiores), tronco e **cada peça de roupa e acessório que precisa ficar** (blusa, alça, jaqueta, boné, bolsa, alça de câmera, microfone de lapela, mão que gesticula). O que não recebe clique costuma sumir (medido: blusa sem clique sumiu inteira; com 4 cliques nas alças e barra ficou inteira no plano todo).
- **Negativos (`neg`):** pessoa ou objeto colado que **não** pode entrar (outra pessoa, cadeira, microfone de mesa, prédio atrás do ombro) e ao menos um ponto de fundo próximo ao contorno do cabelo.
- **Caixa (`caixa`, opcional):** `[x0, y0, x1, y1]` em volta da pessoa quando houver gente parecida no quadro.
- **Cabelo solto voando:** marque positivos **dentro das mechas** (no próprio fio, conferindo a cor do pixel, nunca no céu ao lado) e **nunca** coloque clique negativo perto de fios abertos no contorno externo (um negativo a 20 px amputa o arco inteiro no plano todo). **Exceção cirúrgica — bolsos de céu sob arcos de cabelo no topo da cabeça (contraluz):** se fios em arco fecharem janelas de céu claro (25–35 px) na coroa, `dilate: 16` e ausência de negativo selam pontes brancas sólidas (`α = 255`) — marque `neg` diretamente dentro dos bolsos de céu, `pos` nos fios arqueados acima deles e reduza o sub-plano para **`"erode": 3, "dilate": 5`**, conferindo antes com `--so-mascara`. Confira também se nenhum negativo caiu sobre a roupa.
- **Overrides por plano (opcionais):** `"erode"`, `"dilate"`, `"warmup"`, `"recortesam_modelo"` (`tiny`, `small`, `base_plus`, `large`) e `"max_size"` (`-1` = resolução nativa), caindo nos padrões globais da CLI quando ausentes. Para cabelo fino ou contraluz geral: `"erode": 4, "dilate": 16`; sub-plano com bolsos de céu sob arcos de cabelo no topo da cabeça: `"erode": 3, "dilate": 5`.

Exemplo de `cliques.json`:
```json
[
  {
    "inicio": 0,
    "fim": 47,
    "quadro": 28,
    "pos": [[720, 410], [690, 260], [540, 520], [890, 540], [710, 980]],
    "neg": [[200, 350], [1180, 380]],
    "erode": 4,
    "dilate": 16
  }
]
```

### 6. Rode na GPU local
```bash
python scripts/recorte_local.py \
  --video base.mp4 \
  --cliques cliques.json \
  --saida recorte/ \
  --max-size 1080 \
  --pedaco 600
```
- **Cabelo fino / contraluz / pose complexa:** sub-planos + `--recortesam-modelo large --max-size -1` (resolução nativa; o pico medido em 1440x1440 foi 5,8 GB de VRAM: confira se a placa local comporta).
- **Pré-checagem barata de cliques (`--so-mascara`):** roda só o RecorteSAM 1.0 (segundos) e grava `mask_NN.png` antes de gastar GPU no matting; combine com `recorte_util.py qa`.
- **Re-rodar só o plano que falhou (`--so-planos`):** ex. `--so-planos 1,2` reprocessa só esses índices e preserva os quadros e `tempos.json` dos demais.
- **Opções úteis:** `--dispositivo auto|cuda|mps|cpu` (padrão `auto`: CUDA, depois Apple MPS, depois CPU), `--motor matanyone2` (padrão) ou `matanyone`, `--pedaco 600` (blocos para vídeo longo com 1 quadro de sobreposição e reancoragem automática).
- **Requisitos:** GPU local com CUDA (NVIDIA) ou Apple MPS (Mac com Apple Silicon); em CPU funciona, mas lento. Não precisa de conta, token nem credencial. As dependências pip (torch, SAM 2.1, MatAnyone 1 e 2) estão listadas no comentário do topo do `recorte_local.py`; o MatAnyone 2 e o MatAnyone 1 ficam em ambientes Python separados. Os pesos do RecorteSAM baixam uma vez para `~/.cache/recorte-de-pessoa/pesos` (ou a pasta de `RECORTE_PESOS`).
- **Um plano por vez:** os planos rodam em sequência na GPU local; cada plano é gravado assim que termina. Recorte longo roda em segundo plano com log (skill `render-local`).
- **Saídas:** `recorte/pha/NNNNN.png` (alfa 8 bits na resolução da fonte, índice = quadro da fonte), `recorte/mask_NN.png` e `recorte/tempos.json`.

### 7. Gate 1 — Confira `mask_NN.png` ANTES de montar
Abra todos os `mask_NN.png` (ou rode logo `qa` para gerar a Seção A do painel):
```bash
python3 scripts/recorte_util.py qa base.mp4 recorte/ --cliques cliques.json
```
Se faltou blusa, alça, mão, microfone ou massa de cabelo, **não monte ainda**: ajuste os cliques e re-rode apenas aquele plano (`--so-planos N`). Máscara errada no quadro do clique **nunca** melhora sozinha na propagação.

### 8. Monte `pessoa.mov`, `previa.mp4` e `folha.jpg` (`montar`)
```bash
# Alfa natural (cabelo solto, troca/desfoque de fundo, tela dividida, 3D)
python3 scripts/recorte_util.py montar base.mp4 recorte/ --verde

# Cabelo fino / contraluz / fundo contrastante (céu, prédio escuro): anti-halo
python3 scripts/recorte_util.py montar base.mp4 recorte/ --verde --cor-frente
```
- **`--cor-frente` (anti-halo sem cortar fios):** preserva o alfa intacto e substitui a cor na faixa semitransparente (`0 < α < 0.95`) pela cor limpa de frente `F`, puxada dos pixels opacos vizinhos (`α >= 0.92`) por blur gaussiano normalizado em cascata (4 -> 12 -> 28 px), e desmistura `I = αF + (1−α)B` nos fios isolados. Remove halo claro de céu e halo escuro/marrom de fundo em `pessoa.mov` (BT.709), `previa.mp4`, `previa_verde.mp4` e `folha.jpg`.
- **Saídas:**
  - `recorte/pessoa.mov`: ProRes 4444 (`yuva444p10le`) com pixels da **fonte** (ou `F` com `--cor-frente`) + alfa do MatAnyone.
  - `recorte/previa.mp4`: pessoa composta sobre magenta (`#FF00FF`; `--verde` gera também `previa_verde.mp4` em `#78FF9B`).
  - `recorte/folha.jpg`: 10 quadros amostrados + zoom 2× na janela de 300 px de pior borda (maior meio-tom).
- **Nunca** use `_fgr.mp4` emitido direto pelo MatAnyone: ele vem pré-composto sobre verde com spill na borda. Componha sempre **fonte original + canal alfa**.
- Montagem longa em 4K roda em segundo plano com log, dentro dos limites da skill `render-local`.

### 9. `--niveis`: borda seca somente longe de cabelo solto
Quando houver letra atrás do tronco/ombros pedindo rampa de ~2,5 px:
```bash
python3 scripts/recorte_util.py montar base.mp4 recorte/ --niveis 0.35,0.65
```
Grava `pha_niveis/` e reconstrói `pessoa.mov`, `previa.mp4` e `folha.jpg`.
- **NUNCA use `--niveis` em cabelo solto ou barba rala:** ele decepa os fios finos. Nesse caso mantenha o alfa natural (com `--cor-frente` se houver halo) e passe o texto atrás do corpo e da cabeça, longe das pontas soltas.

### 10. Gate 2 — QA eliminatório (`recorte_util.py qa`)
```bash
python3 scripts/recorte_util.py qa base.mp4 recorte/ --cliques cliques.json --cor-frente
```
Gera e audita:
- **`qa_report.json`**: por máscara (área coberta, buracos fechados `>= 25 px`, `pos` fora / `neg` dentro) e pela sequência `pha/` (quadros faltando, buracos separados em **erro** com vídeo parado vs. **em movimento** vs. **vão persistente**, salto `1−IoU`, salto **não explicado** pelo movimento do vídeo, fração de meio-tom, `cor_frente` e veredito `PASS`/`WARN`/`FAIL`). Sai com código `2` em `FAIL`.
- **`qa_erros.jpg`**:
  - **Seção A:** máscaras `mask_NN.png` em ciano com cliques `pos` (verde), `neg` (X vermelho) e caixa + resultado final.
  - **Seção B:** 4 quadros críticos (maior salto/buraco) em original | magenta | alfa.
  - **Seção C:** pior região de borda com **zoom 2.5× em 4 fundos** (verde `#78FF9B`, magenta `#FF00FF`, **preto** e **branco** — halo claro aparece no preto, halo escuro aparece no branco).
- `WARN` exige leitura no painel: vão real de fundo (entre braço/pescoço/cachos) ou emenda de sub-plano no pico do gesto é aceitável após conferência visual; erro real não passa.

Confirme também na `folha.jpg` e quadro a quadro no `previa.mp4` (checklist detalhado em `references/checklist-rotoscopia.md`):
1. Zero buracos no corpo (alça, mão borrada, testa, letra queimada).
2. Zero peças de roupa ou acessórios sumindo.
3. Vãos reais (braço/corpo, pescoço, dedos, bolsos de céu sob arcos de cabelo no topo da cabeça) mostrando o fundo magenta.
4. Fios de cabelo e barba estáveis, sem halo ou serrilhado.
5. Zero invasão de outra pessoa ou objeto após cortes.

Se reprovar, corrija só o item correspondente no `cliques.json` e re-rode com `--so-planos`. **Nunca entregue defeito na região do texto, do 3D ou da emenda.**

## Como compor em outro lugar

O alfa em `pha/` é PNG escala de cinza 8 bits, numerado pelo quadro exato da fonte (`00000.png`...).

- **FFmpeg** sobre fundo novo ou elemento atrás:
  ```bash
  ffmpeg -i fundo.mp4 -i base.mp4 -start_number 120 -i recorte/pha/%05d.png \
    -filter_complex "[2:v]format=gray[a];[1:v][a]alphamerge[fg];[0:v][fg]overlay=shortest=1:format=auto" \
    -c:v libx264 -crf 16 -pix_fmt yuv420p saida.mp4
  ```
  Use `-start_number` igual ao primeiro quadro recortado quando o trecho não começa no quadro `0` (alinhando o `select`/`trim` de `base.mp4`).
- **Motion (HyperFrames / motor de canvas):** use `pessoa.mov` ou a sequência RGBA extraída dele, no **mesmo fps** da base.
- **Vazamento de cor (spill) persistente:** use `--cor-frente` no `montar`, `.claude/skills/tela-dividida/receitas/tela-dividida-premium/scripts/refinar_recorte.py`, ou estimação `pymatting` (MIT) em vez de `--niveis`.

## Tempos medidos (referência: GPU NVIDIA de 48 GB)

Na GPU local o tempo varia com a placa; no Apple MPS e na CPU fica mais lento. Os planos rodam um por vez, então o tempo total é a soma dos planos.

| Prova | Quadros | Configuração | Tempo | VRAM pico | Observação |
|---|---:|---|---:|---:|---|
| SAM 2.1 Tiny, 1 quadro | 1 | `tiny` | ~1,8 s | - | carregando modelo |
| MatAnyone 1, corpo inteiro 1920x1080 | 251 | `tiny` + `1080` | 72 s (53 s matting) | 6,2 GB | escritório cheio |
| MatAnyone 2, o mesmo plano 1920x1080 | 251 | `tiny` + `1080` | 91 s | - | melhor detalhe em fios |
| Take 1440x1440 rosto/ação estável | 124–125 | `tiny` + `1080` | 19,9–21,2 s | 2,12 GB | 1 plano, QA `PASS` |
| Take 1440x1440 cabelo solto / contraluz | 124–125 | 3 sub-planos `large` nativo (`-1`), `erode=4, dilate=16` | 37,5–43,3 s soma | 5,8 GB | QA limpo com `--cor-frente` |
| SAM 2.1 Tiny propagando máscara binária | 251 | sem matting | 15 s | - | borda em degrau, perde orelha: só serve para reancorar |

- **Primeira execução:** baixa os pesos do RecorteSAM para `~/.cache/recorte-de-pessoa/pesos` (ou `RECORTE_PESOS`) e os do MatAnyone pelo Hugging Face; depois ficam em cache.

## Problemas conhecidos (contornados nos scripts ou na instalação)

- O `pip install` do MatAnyone2 pelo git falha: o `pyproject.toml` inclui a pasta `config` duas vezes. Clone e remova o bloco `force-include` antes de instalar (passo a passo no topo do `recorte_local.py`).
- O MatAnyone2 fixa um `huggingface_hub` antigo, incompatível com o MatAnyone 1. Por isso cada motor fica no seu próprio ambiente Python (venv) na máquina local.
- O CLI do MatAnyone2 quebra (`new_h` indefinido) quando `--max-size` é maior que o vídeo. O script reduz automaticamente para `-1` nesse caso.
- SAM 2.1 em `bfloat16` direto com `multimask_output=False` gera ruído nos logits e máscara mais pobre; o script força **`float32` em 2 passos** (`multimask_output=True` -> melhor IoU -> refinamento com `mask_input`).
- Planos de mais de ~60 s em 1080p estouram memória sem fatiamento: `--pedaco 600` processa em blocos reancorados.

## Outras ferramentas (o que foi comparado)

- **BEN3** (MIT + licença DINOv3): automático e sem clique, mas quadro a quadro e sem escolha de pessoa. Contra fundo verde real teve ~2x mais erro e ~2x mais tempo que SAM 2 + MatAnyone; serve só para lote automático ou foto solta.
- **SAM 3 / 3.1** (licença própria da Meta, acesso pedido): aceita texto ("person") no lugar de clique, mas tem 848 M de parâmetros e 3,5 GB; só vale para lote sem ninguém para clicar.
- **RVM:** sozinho deixa névoa escura em volta e pega a cadeira; no combo com SAM 2.1 (`roto_combo_ref.py`) fica firme e é o motor comercial da casa.
- **Sammie-Roto 2** (GPL-3.0): app de mesa com SAM2 + MatAnyone para interface visual local; não roda em servidor.

## Arquivos desta skill

- `references/playbook-rotoscopia-perfeita.md`: árvore de decisão do motor, contrato de entrada (`cliques.json`) e de saída, comandos padrão, as 6 regras invioláveis e o loop de recuperação por sintoma.
- `references/checklist-rotoscopia.md`: ordem de inspeção do QA (auditoria automática, máscara, quadros críticos, halo em 4 fundos, prévia) e os 5 critérios eliminatórios com a ação corretiva de cada um.
- `scripts/recorte_util.py`: ferramentas locais (`planos`, `grade`, `montar`, `vitrine`, `qa`): divide por plano de câmera, gera a grade de coordenadas, monta `pessoa.mov`, prévia e folha, e faz o QA com veredito PASS, WARN ou FAIL.
- `scripts/recorte_local.py`: roda na GPU local (`python scripts/recorte_local.py ...`) o RecorteSAM 1.0 (SAM 2.1) e o RecorteIDEAL 1.0 (MatAnyone 2), um plano por vez, e devolve `pha/`, `mask_NN.png` e `tempos.json`.
