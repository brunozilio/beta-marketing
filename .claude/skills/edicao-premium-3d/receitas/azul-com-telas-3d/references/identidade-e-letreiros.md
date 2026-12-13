# Identidade e letreiros

A identidade vem de duas referências estudadas quadro a quadro (`receitas/azul-com-telas-3d/references/estudo-ex1-ex2.md`):
- **ex1:** lettering palavra a palavra e inserts de tela;
- **ex2:** paleta azul e branco.

Os letreiros são um port fiel do motor de letreiros da skill `edit-falando` (`receitas/azul-com-telas-3d/motor/eng/x.py`), com uma troca: sem serifa.
A chave é Inter Black.

## Paleta (`receitas/azul-com-telas-3d/motor/ident.py`)

| Uso | Cor |
|---|---|
| termo-chave sobre a pessoa / B-roll | azul-céu `#14AEF5` (`AZUL_CEU`) |
| telas 3D (mesa) | azul royal `#0855E0` (`AZUL_ROYAL`) |
| texto azul sobre fundo branco | `#0B4AC4` (`AZUL_TINTA`) |
| apoio | branco `#F5F7FA` (`.BRANCO` = 250,250,248) |
| alerta (máx. 1 por vídeo) | vermelho `#E8330A` |

**Chave BRANCA** nos cenários listados em `spec.CHAVE_BRANCA`. É a roupa em que o azul não lê (ex.: blusa rosa).
- Azul-céu não dá leitura, azul royal não fica bonito, aura escura e faixa atrás do texto não servem.
- Tudo branco sobre ela.
- B-roll e telas 3D continuam azuis.

## Fontes (`motion/fontes/`, da pasta de ativos)

- **Apoio:** Montserrat Bold (`bold`) e Montserrat Light (`light`).
- **Termo-chave:** Inter Black (`serif` no código = o papel da serifa).
- **Telas 3D (Blender):** Inter Display Black.
- Todas OFL, uso comercial livre.

## Sintaxe do `spec` (em `D.F`, `D.broll`, `D.recorte`, `D.cta`)

- **`|`** separa linhas.
- **Linha inteira em CAPS = chave.** Uma sigla numa linha leve não vira chave: a linha toda tem que estar em caps.
- **`_texto_`** = linha leve.
- **`!TEXTO`** = alerta vermelho em CAPS.
- **Linha normal** = apoio bold.

A **caixa** final vem da TRANSCRIÇÃO: maiúscula só no começo de frase e nas iniciais do nome do produto; o resto minúsculo.
Ou a frase toda em maiúscula (alerta), ou caixa de frase. Implementação (`_caixa_frase`):
- começo de frase = palavra maiúscula na fala OU palavra depois de `. ? !` (`PONTO_INICIA`). O Scribe às vezes deixa minúscula depois de ponto;
- siglas e números ficam; ordinal em minúscula (`14th`);
- o nome do produto (ex.: "Beneficios en Vida") sempre com iniciais;
- o alerta fica inteiro em CAPS;
- o CTA começa com maiúscula sempre (`cta()`).

Para outro cliente ou produto, acrescente os termos em `_caixa_frase` (termo), `_produto` e `_corte_ok` no `dsl.py`.

## Tipologias (escolha automática em `fim()`)

- **bloco lateral:**
  - coluna estreita encaixada (linhas na mesma largura, coladas), zona esquerda x 70–450 ou direita x 640–1020;
  - a câmera joga o rosto para o lado oposto (o = 0,78 / 0,22);
  - linhas curtas de 1–2 palavras para o corpo ficar grande;
  - bloco seguido de bloco vira pilha (alternância).
- **pilha centrada:**
  - embaixo do queixo, base ~1400–1470;
  - largura máx. `W_PILHA = 760` px: em vez de ir até a borda, divida em 2 linhas;
  - se não cabe sob o queixo sem encolher > 15%, vai para o bloco lateral (`_pilha_alta`).
- **forte:** 1 linha curta grande. Frase comprida que iria de borda a borda vira 2 linhas centradas (`_partir2`).
- O nome do produto NUNCA vai para o bloco lateral: na coluna estreita ele quebra.

## Regras de encaixe

1. **Termo-chave = maior linha** (`_chave_maior`).
   - Chave de 2+ palavras menor que 90% da maior linha de apoio quebra (light pesa 0,8), e o encaixe é refeito.
   - Na pilha, apoio ≤ 0,85 × a maior chave (`_hierarquia`).
2. **Sem palavra solta** (`_sem_palavra_solta`): linha de apoio com 1 palavra curta (≤ 4 letras: "con", "to", "like", "or a"):
   - vira prefixo LEVE ao lado da chave ("to protect", "or a serious");
   - ou sobe para a linha de apoio de cima; a conjunção desce.
   - Exceção: no bloco lateral, palavra curta em NEGRITO cresce até 1,35× (desenho; juntar deixa a linha minúscula).
3. **Lista falada → um item por linha**, em bold, entrando um a um (`_lista`): é mais impactante.
4. **Linha comprida → 2 linhas equilibradas**, preferindo cortar depois de vírgula, sem metade com palavra solta (`_partir2`).
   - Linha leve que ficaria < 62 px ou bold < 52 px no encaixe também quebra (`_partir_longas`).
5. **Produto nunca partido em duas linhas** (`_produto`, `_corte_ok`). Partido, o descendente de uma linha abre vão sobre a outra (ex.: o "g" de Living sobre o "fi" de Benefits).
6. **Ícone = uma palavra do lock-up** (`_encaixar_icone`):
   - entra no vão do fim de uma linha, do tamanho das maiúsculas dela;
   - na pilha, a chave NÃO encolhe por ele;
   - reempilha sem vão.
7. **Safe zone do Reels:**
   - topo 250, esquerda 70;
   - direita 1025 até y 1110, depois 887 até y 1500;
   - base 1500.
8. **Nada na frente do rosto nem da boca, nenhum texto.** `api.finalizar` → proteger rosto: caixa testa→queixo + margem, com a câmera virtual; empurra para baixo do queixo, reduz ou vai para o lado.

## Animação

- **"sobe":** tabela medida na referência, em fração por quadro a 30 fps: `0, .11, .54, .81, .92, .97, .99, 1`. Deslocamento 60 px, desfoque 18 → 0, alfa 0,55 → 1 em 4 quadros. Usada nas linhas grandes.
- **"foco":** desfoque 14 → 0 em 4 quadros, com fade. Linhas de apoio.
- **Saída:** desfoque nos 3 últimos quadros.
- **Texto preso ao cenário** durante os movimentos do destaque: motion blur com kernel de linha no vetor do obturador (`..desenhar`). Cópias por subquadro deixam o texto listrado/fantasma.
- **Letreiro que atravessa um corte com troca de câmera** termina NO corte (`suavizar_corte`). Senão o texto pula junto com o enquadramento.

## B-roll com texto (`cenas.Broll`)

- **Imagem:** push-in lento (1,00 → 1,08), puxada para o azul (`tom=0.25`).
- **Pilha:**
  - embaixo (`y_base=1400`, véu navy 0,5) ou em cima (`pos="cima"`, `y_topo=300`, véu 0,55);
  - use `pos="cima"` quando houver rosto ou tela na metade de baixo;
  - `y_base` maior desce a pilha (rostos baixos).
- **Ícone de cena:** `D.icone(..., cena=c)`, posição livre. Ponha numa área vazia (ex.: na parede, não no rosto).
