# PLAYBOOK — ROTOSCOPIA PERFEITA (`recorte-de-pessoa` / RecorteIDEAL 1.0)

Manual operacional autocontido para rotoscopia de pessoas em vídeo real com o padrão **RecorteIDEAL 1.0 (fluxo RECORTE PERFEITO)**: **RecorteSAM 1.0 (SAM 2.1 float32, 2 passos) + RecorteIDEAL 1.0 (MatAnyone 2) + `recorte_util.py`**.

---

## 1. Árvore de Decisão (rode ANTES de chamar qualquer motor)

```text
O vídeo/asset precisa separar sujeito do fundo?
│
├─ É imagem estática, foto, sticker ou asset 3D/IA parado?
│  ├─ Sobre fundo verde (#00B140) ──► Use recorte_verde.py ou chroma estático.
│  └─ Fundo livre ──────────────────► Use BiRefNet (recorte de imagem parada).
│
├─ É vídeo gravado sobre FUNDO VERDE REAL e bem iluminado?
│  └─ SIM ──► Use FFmpeg chromakey + despill (determinístico, instantâneo, grátis).
│
└─ É PESSOA EM VÍDEO REAL sem fundo verde?
   └─ Verifique licença comercial:
      ├─ Teste interno, estudo, conteúdo próprio não monetizado, prévia,
      │  ou autorização S-Lab registrada ──► USE RECORTE PERFEITO (RecorteSAM 1.0 + RecorteIDEAL 1.0).
      └─ Job comercial pago / anúncio sem licença S-Lab ──► Use motor comercial (SAM 2.1 + RVM,
         `roto_combo_ref.py`) e registre em 1 linha o motor e o motivo.
```

`recorte_verde.py` fica em `.claude/skills/edit-falando/receitas/falando-premium-emocional/motor/`; `roto_combo_ref.py`, em
`.claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/motor/eng/`.

---

## 2. Contrato Estrito de Entrada e Saída

### Entrada: `cliques.json`
Lista JSON com **exatamente um objeto por plano contínuo (ou sub-plano)** (coordenadas em pixels reais do vídeo fonte, obtidas via `recorte_util.py grade`):

```json
[
  {
    "inicio": 120,
    "fim": 245,
    "quadro": 182,
    "pos": [[540, 420], [540, 780], [430, 560], [650, 560], [520, 1280]],
    "neg": [[140, 380], [920, 380]],
    "caixa": [260, 180, 840, 1880],
    "erode": 4,
    "dilate": 16
  }
]
```

| Campo | Tipo | Obrigatório | Significado |
|---|---|---|---|
| `inicio` | `int` | Sim | Primeiro quadro do plano a recortar (0-based, incluso). Inclua 3 quadros de folga antes do efeito. |
| `fim` | `int` | Sim | Último quadro do plano a recortar (0-based, incluso). Inclua 3 quadros de folga depois do efeito. |
| `quadro` | `int` | Sim | Quadro **nítido** dentro de `[inicio, fim]` onde os cliques foram marcados. O matting propaga dele para `fim` e para `inicio`. |
| `pos` | `[[x, y], ...]` | Sim | Pontos positivos sobre a pessoa: rosto, topo da cabeça, massas de cabelo, tronco, roupas, alças, acessórios e mãos. |
| `neg` | `[[x, y], ...]` | Não (recomendado) | Pontos negativos: outra pessoa/objeto próximo + fundo perto do contorno do cabelo. |
| `caixa` | `[x0, y0, x1, y1]` | Não | Bounding box opcional para isolar o sujeito quando há pessoas parecidas no quadro. |
| `erode`, `dilate` | `int` | Não | Override por plano da erosão/dilatação da máscara inicial (fallback na CLI). Cabelo fino/contraluz geral: `4` / `16`; sub-plano com bolsos de céu sob arcos de cabelo no topo da cabeça: `3` / `5`. |
| `warmup` | `int` | Não | Override por plano das iterações de warmup do MatAnyone 2 / RecorteIDEAL 1.0. |
| `recortesam_modelo` | `str` | Não | Override por plano do porte do RecorteSAM 1.0 (`tiny`, `small`, `base_plus`, `large`). |
| `max_size` | `int` | Não | Override por plano do menor lado no matting (`-1` = resolução nativa). |

**Sub-planos:** quando a pose, a silhueta ou a luz viram forte **dentro do mesmo plano de câmera** (mão sobe ao cabelo, rosto vira de frente para perfil contraluz), divida o plano em itens contíguos alinhados aos saltos de movimento, cada um com seu quadro nítido e cliques.

### Saída em `<saida>/`

| Artefato | Produtor | Formato e contrato |
|---|---|---|
| `pha/NNNNN.png` | `recorte_local.py` | PNG escala de cinza 8 bits (`0` = fundo, `255` = pessoa), resolução da fonte, índice `NNNNN` = número exato do quadro na fonte. |
| `mask_NN.png` | RecorteSAM 1.0 | Máscara binária no quadro de clique do plano `NN` (`00`, `01`, ...). **Obrigatório conferir antes de montar.** |
| `tempos.json` | `recorte_local.py` | Telemetria por plano: `plano`, `quadro_clique`, `quadros`, `segundos_recortesam`, `segundos_recorteideal`, `segundos_total`, `dispositivo`, `vram_pico_gb` (só no CUDA), `recortesam_modelo`, `recortesam_precisao`, `recortesam_iou` (passos 1 e 2), `recortesam_area_px`, `max_size`, `warmup`, `erode`, `dilate`. |
| `pha_niveis/NNNNN.png` | `recorte_util.py montar --niveis` | Alfa com rampa comprimida (gerado somente quando `--niveis a,b` é passado). |
| `pessoa.mov` | `recorte_util.py montar` | ProRes 4444 (`prores_ks`, `yuva444p10le`, `apl0`), pixels originais da fonte (ou cor de frente `F` com `--cor-frente`, BT.709) + alfa, do menor ao maior quadro recortado. |
| `previa.mp4` | `recorte_util.py montar` | H.264 sobre fundo magenta (`#FF00FF`) para inspeção rápida de vazamentos e buracos. |
| `folha.jpg` | `recorte_util.py montar` | Prancha de 10 quadros (original vs. magenta + zoom 2× na janela de 300 px de maior meio-tom). |
| `qa_report.json` | `recorte_util.py qa` | Métricas por máscara e da sequência `pha/` + `status` (`PASS`/`WARN`/`FAIL`) e `alertas`. |
| `qa_erros.jpg` | `recorte_util.py qa` | Painel: **A** cliques sobre cada `mask_NN.png`; **B** 4 quadros críticos (original/magenta/alfa); **C** pior borda com zoom 2.5× em verde, magenta, preto e branco. |

---

## 3. Comandos Padrão do Fluxo

```bash
# 1. Detectar planos de câmera
python3 scripts/recorte_util.py planos base.mp4 cliques.json --limiar 0.35

# 2. Gerar grade de pixels para o quadro nítido escolhido
python3 scripts/recorte_util.py grade base.mp4 182 grade_p00.jpg

# 3. Rodar na GPU local (CUDA ou Apple MPS; CPU funciona, mas lento), um plano por vez
python scripts/recorte_local.py --video base.mp4 --cliques cliques.json --saida recorte/ --max-size 1080 --pedaco 600
#    Cabelo fino / contraluz / pose que vira: sub-planos + RecorteSAM large em resolução nativa
python scripts/recorte_local.py --video base.mp4 --cliques cliques.json --saida recorte/ --recortesam-modelo large --max-size -1
#    Só conferir os cliques (RecorteSAM, segundos): --so-mascara · re-rodar só planos: --so-planos 1,2
#    Forçar o dispositivo: --dispositivo cuda|mps|cpu (padrão auto)

# 4. Conferir cliques e mask_NN.png antes de montar (painel qa_erros.jpg, Seção A)
python3 scripts/recorte_util.py qa base.mp4 recorte/ --cliques cliques.json

# 5. Montar pessoa.mov + previa.mp4 + folha.jpg
#    --cor-frente para cabelo fino/contraluz (anti-halo); --niveis 0.35,0.65 apenas se borda seca SEM cabelo solto
python3 scripts/recorte_util.py montar base.mp4 recorte/ --verde --cor-frente

# 6. QA real (saída 2 em FAIL): qa_report.json + qa_erros.jpg
python3 scripts/recorte_util.py qa base.mp4 recorte/ --cliques cliques.json --cor-frente
```

---

## 4. As 6 Regras Invioláveis

1. **Sempre partir do bruto sem legenda/grafismo queimado.** Qualquer texto ou lower third sobre a pessoa gera buraco (se não clicado) ou objeto opaco colado no recorte (se clicado).
2. **Sempre cortar por plano de câmera (`planos`) e encurtar à janela necessária + 3 quadros de folga (R52).** Nunca passe um corte dentro do mesmo item de `cliques.json`, e nunca desperdice GPU no vídeo inteiro.
3. **Sempre escolher quadro nítido com pessoa inteira; marcar roupas, alças, mãos e massas de cabelo como `pos` e fundo/intrusos como `neg`.** Peças contrastantes sem clique costumam sumir.
4. **Sempre conferir `mask_NN.png` antes da montagem final.** Máscara inicial defeituosa nunca melhora na propagação; ajuste e re-rode apenas o plano `--so-planos NN`.
5. **Nunca usar `_fgr.mp4` composto sobre verde — sempre compor `fonte + alfa`.** Use `pessoa.mov` ou `base.mp4 + pha/%05d.png` via `alphamerge`.
6. **Nunca aplicar `--niveis` em cabelo solto.** `--niveis 0.35,0.65` é exclusivo para borda seca (ombros/tronco) longe de fios soltos.

---

## 5. Loop de Recuperação por Plano

| Sintoma observado | Causa raiz provável | Ação corretiva imediata |
|---|---|---|
| **Faltou roupa, alça, mão ou acessório** | Faltou clique positivo na região contrastante. | Abra `grade.jpg`, adicione 2–4 pontos em `pos` e re-rode com `--so-planos NN`. |
| **Borda borrada, trêmula ou vazando fundo** | Quadro de clique com motion blur ou pose fechada. | Troque `"quadro"` por um quadro nítido de pose aberta, refaça grade e cliques. |
| **Recorte grudou em outro plano/pessoa após corte** | Corte de câmera dentro de `[inicio, fim]`. | Divida em 2 planos separados no `cliques.json` e re-rode. |
| **Objeto colado (cadeira, pessoa atrás) entrou** | Falta de negativo ou caixa. | Adicione `neg` sobre o intruso e `"caixa": [x0,y0,x1,y1]`. |
| **Cabelo vazando cor do fundo (halo céu/escuro)** | Fios semitransparentes carregam cor do fundo original. | **Não** use `--niveis`; monte com `--cor-frente` e confira Seção C do `qa_erros.jpg`. |
| **Mecha solta amputada** | Negativo perto da mecha, nenhum positivo no fio ou virada forte de pose. | Remova negativos vizinhos, marque `pos` dentro do fio, use sub-planos e `--recortesam-modelo large --max-size -1` com `"erode": 4, "dilate": 16`. |
| **Bolsos de céu claro presos sob arcos de cabelo no topo da cabeça (contraluz)** | `dilate: 16` fecha pontes sobre janelas de 25–35 px ou falta clique `neg` dentro dos bolsos. | Marque `neg` diretamente dentro dos bolsos de céu, `pos` nos fios arqueados acima deles e ajuste esse sub-plano para `"erode": 3, "dilate": 5`; confira antes com `--so-mascara` e `qa` (Seção A e Seção C sobre preto). |
| **Plano longo falhou por memória (OOM)** | Intervalo maior que ~60 s em 1080p sem fatiamento suficiente. | Reduza `--pedaco` (ex.: `300`) ou encurte o trecho pela R52. |
| **Buraco branco/retangular no tronco** | Entrada tinha legenda ou grafismo queimado. | Troque pelo bruto limpo e re-execute o recorte. |

---

## 6. Portão de Aprovação (QA Obrigatório)

Antes de passar `pessoa.mov` ou `pha/` para a renderização final, rode `recorte_util.py qa`, leia `qa_report.json` e `qa_erros.jpg` inteiros e confira os 5 critérios em `references/checklist-rotoscopia.md`. `FAIL` bloqueia; `WARN` exige justificar cada alerta no painel.
