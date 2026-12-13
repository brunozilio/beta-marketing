# Edição azul com Blender

Receita do modo estúdio: takes verticais de uma pessoa lendo roteiro viram vários shorts 9:16 com fundo expandido por IA,
câmera virtual, lettering linha a linha, telas e ícones 3D do Blender, B-roll e trilha cinematográfica.

Antes de mudar qualquer regra daqui, confira se ela não responde a uma nota já dada (regras de texto, cor, som e imagem
abaixo). Não desfaça o que já foi pedido.

## Regras que valem sempre

**Corte sempre pela forma de onda.** Nunca pelo tempo da transcrição (Whisper, Scribe): ele vem adiantado até ~1 s e come
palavras. Cada borda em silêncio real ≥ 80 ms; vale curto dentro de palavra (p/t/k) não é silêncio; olhe ±1 s: se a fala
volta logo, a pausa é no meio da frase e a palavra entra; o vale entre palavras encadeadas se mede no áudio bruto. Palavra
faltando na retranscrição final é erro de corte: nunca entregue assim. Método completo na skill `corte-pela-forma-de-onda`.

**Nunca palavra solta.** Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha
numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao
lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta.
Exceção: termo-chave de destaque grande e colorido. Antes de renderizar, rode a checagem automática em todos os letreiros
(`textos_qa.py`) e só renderize com zero.

## O que entrega

**Vídeo:**
- 9:16 1080×1920, 23,976 fps, H.264 + AAC 320k, −14 LUFS (true peak ≤ −1,2 dBTP);
- um arquivo por short, separados por tema;
- nomes de arquivo em inglês quando o cliente é estrangeiro (local e no Drive).

**Imagem:**
- **Fundo e câmera:** a pessoa real sobre um fundo estendido por IA. Uma câmera virtual alterna o enquadramento a cada corte e faz o **destaque**: desliza até deixar metade do rosto na borda, com o bloco de texto do outro lado.
- **Lettering:** sobe linha a linha no tempo da fala.
- **B-roll:** stock em tela cheia com texto.
- **Telas 3D:** 1 ou 2 por vídeo, com palavras 3D que caem numa mesa azul royal sob sombra de persiana.
- **Ícones 3D animados:** casa, escudo, documento, alianças, coração, moeda, calendário, presente e cruz, encaixados no texto como uma palavra.

**Som:**
- voz polida;
- uma trilha cinematográfica e emocional da Epidemic, diferente em cada short;
- um clique por linha de texto (kit);
- um pop-up baixinho nos ícones;
- swoosh e impactos nas telas 3D.

## Ferramentas

- **Python do motor** com OpenCV, PIL, numpy e torch (CUDA na NVIDIA, MPS no Mac, senão CPU).
- **Blender 5.2** headless, Cycles na GPU (OptiX na NVIDIA, Metal no Mac). Cache por hash dos parâmetros.
- **ffmpeg/ffprobe** com encoder de hardware (VideoToolbox no Mac, NVENC com NVIDIA; libx264/libx265 no resto). GPU primeiro sempre.
- **Geração de imagem** pela ferramenta conectada por MCP, com Meta Muse Images 1.0 (não GPT Image), para as placas de fundo
  expandido. Se não houver ferramenta de imagem conectada, diga isso e peça a placa à pessoa. Não gaste créditos de geração
  (Higgsfield ou outro) sem perguntar.
- **MCP da Epidemic Sound** para trilhas e SFX.
- **Claude in Chrome** para o B-roll do Pexels (sem chave de API, ver `receitas/azul-com-telas-3d/references/broll.md`).
- **Transcrição palavra a palavra:** ElevenLabs Scribe (chave em variável de ambiente). O motor lê `transcripts/<clipe>.json`
  (words com type/start/end).
- **Máquina sem NVIDIA (servidor Linux):** ver `receitas/azul-com-telas-3d/versao-servidor-linux/SKILL-servidor.md`.

## Mapa da receita (`receitas/azul-com-telas-3d/`)

| Pasta | O que tem |
|---|---|
| `receitas/azul-com-telas-3d/motor/eng/` | o motor do estágio 2: câmera (`cam.py`), roteiro (`dsl.py`, em duas partes), letreiros (`x.py`), cenas (`cenas.py`), render, mix, QA e entrega |
| `receitas/azul-com-telas-3d/motor/blender/` | `tela_azul3d.py`, `icone3d.py`, `persiana_trans.py`, `lib3d.py` (rodam DENTRO do Blender) |
| `receitas/azul-com-telas-3d/motor/ident.py` | paleta e fontes da identidade |
| `receitas/azul-com-telas-3d/motor/roteiros_exemplo/` | 7 roteiros reais (r01, r04, r08, r09, r13, r14, r16) para copiar o jeito |
| `receitas/azul-com-telas-3d/motor/estagio1/` | estágio 1 (POLIDOS): decupagem, corte por forma de onda, voz, cor, render 4K, verificação, docs |
| `receitas/azul-com-telas-3d/motor/extras/` | `tela_fone.py` (troca de tela de celular no próprio clipe) e o modelo `baixar_trilhas_cinema.py` |
| `receitas/azul-com-telas-3d/versao-servidor-linux/` | os arquivos do motor portados para Linux sem NVIDIA |
| `receitas/azul-com-telas-3d/references/` | detalhes: leia o arquivo da etapa em que estiver |

## O que não vem nesta skill

O código está aqui; os ativos ficam na pasta de ativos do time (`acervo/`, ver o `CLAUDE.md` do projeto). Se faltar algum,
pergunte à pessoa onde está antes de seguir. Nunca troque por som sintetizado nem por ativo inventado.
- **Fontes** (Inter, Inter Display, Montserrat, PT Serif, todas OFL): o motor procura em `motion/fontes/`.
- **SFX:** os cliques de letra do kit, whooshes, pop Bubbly e impactos. O `mix.py` procura em `sfx_kit/` e `sfx_epidemic/`
  dentro de `acervo/edicao-premium-3d/` (ou da pasta em `AZUL_SFX`; `ACERVO` muda a raiz do acervo).
- **Exemplos aprovados:** 13 quadros do resultado final, um por elemento, mais a folha `00_FOLHA_resultado_aprovado.jpg`.
- **Material do estudo ex1/ex2:** vídeos 720p, folhas, prints, tiras quadro a quadro e transcrições.
- **Registro de trilhas** (`registrar.py`, em `acervo/trilhas-registro/`).
- **`dsl.py`** vem partido em duas partes. Monte antes de usar:
  `(cat dsl.parte-1.py; echo; cat dsl.parte-2.py) > dsl.py` dentro de `motion/eng/`.

## Referências visuais (olhe antes de começar)

- **A folha do resultado aprovado** (`00_FOLHA_resultado_aprovado.jpg`, nos exemplos aprovados) é a régua. Mostra:
  - gancho no bloco lateral e pilha centrada;
  - tela azul 3D com e sem linha pequena;
  - alerta vermelho e produto numa linha;
  - destaque com meia face e chave branca na blusa rosa;
  - lista um item por linha e ícone 3D encaixado;
  - B-roll com texto em cima e tela trocada;
  - versão em espanhol e CTA.
  - Compare seus prints com ela antes de pedir o ok.
- **`receitas/azul-com-telas-3d/references/estudo-ex1-ex2.md`:** de onde o estilo veio. Ritmo, entrada do lettering em quadros, inserts, paleta.
  - Use quando precisar recriar um elemento do zero ou explicar uma escolha.
  - O que prevalece sobre o estudo está no topo do arquivo.

O motor da cópia é portátil:
- acha o projeto pela própria pasta (`<projeto>/_EDIT/motion/eng`);
- aceita `AZUL_EDIT` e `AZUL_POL` para testar fora dela.

## Fluxo: siga nesta ordem

### 1. Estágio 1: POLIDOS (corte + cor + voz)

Ver `receitas/azul-com-telas-3d/references/estagio1-polidos.md`. Resumo:
- **Decupagem:** melhor take de cada linha, fora falsos começos, tropeços e fala do diretor. Fica em `spec.py` (`pieces` = faixas de índice de palavra).
- **Corte só em silêncio real**, medido na forma de onda (`cut.py`). Nunca comer começo nem fim de palavra.
- **Voz:** respirações −15 dB, −16 LUFS (`build_audio.py`).
- **Cor:** CST + mistura de LUTs aprovada nos prints, com contraste (`receitas/azul-com-telas-3d/motor/estagio1/grade/`).
- **Saída:** `POLIDOS/<tema>/NN_<Nome>.mp4` (2160×3840 HEVC 10 bits), `edl.json` e `transcripts/`.

Se a pessoa pedir "só o estágio 1", pare aqui e entregue a POLIDOS com LEIA-ME e CUTLIST.

### 2. Montar o projeto do motor

```
<projeto>/
  POLIDOS/<tema>/NN_<Nome>.mp4      (estágio 1)
  _EDIT/
    spec.py        SHORTS, THEMES, SETUP (clipe -> cenário), LANG, CHAVE_BRANCA  (modelo: receitas/azul-com-telas-3d/motor/estagio1/spec_exemplo.py)
    edl.json  transcripts/  audio/NN_*.wav (voz polida 48 kHz)
    audio_lib/  music/NN_<Nome>.wav  sfx/  plans/  catalog.json
    broll/<NN_Nome>/PEXELS_<id>_<slug>.mp4
    motion/
      eng/ blender/ fontes/ ident.py     <- motor/ desta receita + fontes da pasta de ativos
      roteiros/rNN.py
      fundo_expandido/<cenario>_placa.png ...
      proj/                              <- saídas (video.mp4, mix.wav, NN_<Nome>_vK.mp4, teste/)
```

Para copiar o motor (a partir da raiz do projeto do Claude Code):
```bash
SK=".claude/skills/edicao-premium-3d/receitas/azul-com-telas-3d/motor"; M="<projeto>/_EDIT/motion"
mkdir -p "$M"/{roteiros,proj,fundo_expandido,fontes} && cp -r "$SK"/{eng,blender,ident.py} "$M/"
(cat "$M/eng/dsl.parte-1.py"; echo; cat "$M/eng/dsl.parte-2.py") > "$M/eng/dsl.py"
```
Depois copie as fontes para `$M/fontes/` (ver "O que não vem nesta skill").

Atenção: o `render.py` do estágio 1, que fica em `_EDIT/`, tem o mesmo nome do `motion/eng/render.py`. Nos scripts
auxiliares, carregue o do motor pelo caminho (importlib), nunca com `import render`.

### 3. Fundo expandido por cenário

Faça uma placa por cenário (luz, roupa e lugar iguais) antes de qualquer roteiro. Assim a câmera pode abrir e andar
de lado sem mostrar borda.

Passos:
1. Quadro 4K graduado com a pessoa, numa tela quadrada com laterais neutras.
2. Ferramenta de imagem conectada (Muse): "estender o fundo, centro idêntico".
3. Upscale e alinhamento ECC afim no fundo (ecc ≥ 0,94).
4. Salvar em `motion/fundo_expandido/<cenario>_placa.png`.

Detalhes em `receitas/azul-com-telas-3d/references/camera-e-fundo-expandido.md`.

Não tente recortar a pessoa de cabelo cacheado: a borda nunca fica boa. Use fundo expandido mais câmera.

### 4. Roteiro de cada short (`motion/roteiros/rNN.py`)

O roteiro diz O QUÊ e ONDE. Tempos, tamanhos, tipologia, câmera, proteção do rosto e sons ficam com o motor.

```python
"""#14 Annual_Review_Dont_Forget (34,45 s) — bancada."""
from dsl import Diretor
N = 14

def montar():
    D = Diretor(N)
    D.F("Let me tell you | SOMETHING IMPORTANT.")                          # letreiro sobre a pessoa
    D.F("Having a life insurance policy | _isn't something you buy once_", zoom=1.32)   # + punch-in
    D.broll(5.20, 6.30, "filing-documents", "AND FORGET ABOUT.", inicio=3.5)  # stock em tela cheia + texto
    D.F("and your protection | SHOULD CHANGE TOO.")
    D.suavizar_corte(11.55)                                                  # jump cut -> leve punch no corte
    D.azul3d(12.40, 15.55, "ANNUAL | POLICY REVIEW", sub="is so important,")   # tela azul 3D
    D.icone("calendario", 15.58, 17.95)                                      # ícone 3D encaixado no texto
    D.recorte(28.35, 30.95, "If you haven't | REVIEWED YOUR POLICY | _this year,_")   # DESTAQUE (câmera)
    D.cta("contact the person | _who shared_ | THIS VIDEO | as soon as possible.")
    return D.fim()
```

(No exemplo, os comentários ficam no fim de linha completa. Comentário no meio de uma chamada engole o resto dela.)

**Sintaxe do texto:**
- `|` separa linhas.
- Linha INTEIRA em CAPS = termo-chave: Inter Black azul-céu, branco nos cenários de `CHAVE_BRANCA`.
- A caixa que aparece vem da fala (caixa de frase), não do roteiro.
- `_texto_` = linha leve (Montserrat Light).
- Linha normal = apoio (Montserrat Bold).
- `!TEXTO` = alerta vermelho em CAPS, no máximo um por vídeo.
- As palavras precisam existir na transcrição, na ordem: o motor acha o tempo de cada linha pela fala, a partir do
  cursor do letreiro anterior.

**Comandos:**
- `F(spec, tipo=None, lado=None, t_fim=None, zoom=None)`: tipologia automática (bloco lateral, pilha centrada ou forte). `zoom` = punch absoluto (1.0 aberto, 1.32 fechado).
- `broll(a, b, arquivo, spec, inicio, pos="baixo"|"cima", y_base=1400, whoosh=True)`.
- `azul3d(a, b, "LINHA | LINHA", sub=...)`.
- `icone(nome, t0, t1[, cx, cy, larg, cena=c])`.
- `recorte(a, b, spec)` = destaque.
- `cta(spec)`.
- `suavizar_corte(t)`.
- `punch(t, fator)` e `corte(t)` (tempo exato do corte).

Copie o jeito dos `receitas/azul-com-telas-3d/motor/roteiros_exemplo/`. Em geral:
- gancho com letreiro;
- 1 a 3 B-rolls;
- 1 tela 3D no meio;
- 1 destaque perto do fim;
- CTA.

### 5. Prints ANTES de renderizar

Rode `python prints.py NN` (um quadro por letreiro e cena, em `proj/NN/teste/prints_final.jpg`) e peça o ok antes de
renderizar: na conversa principal, mostre o caminho e pergunte com AskUserQuestion; como subagente, devolva um bloco
`APROVAÇÃO:` com os caminhos das folhas. Prints vêm antes de todo render com mudança visual; o lettering quase sempre recebe
nota.

Para um still pontual, use `python render.py NN quadros t1 t2 …`. Não use `SECO=1` nesse caso, porque as telas 3D precisam
do cache.

### 6. Trilha e SFX

Ver `receitas/azul-com-telas-3d/references/audio.md`. Resumo:
- **Trilha:**
  - uma trilha cinematográfica/emocional da Epidemic por short, nunca repetida (`registrar.py check` antes, `add` na entrega);
  - edit com a duração do vídeo + 15 s;
  - confira o envelope: pausa dramática perto do CTA pede um edit novo com AVOID.
- **O mix cuida sozinho de:**
  - pôr o final da música no fim do vídeo;
  - subir a introdução baixa;
  - ducking sob a voz;
  - master −14 LUFS em 2 passadas.
- **Letras:** os SFX do kit, nada inventado.

### 7. Render e fechamento

```bash
cd <projeto>/_EDIT/motion/eng
bash video_fila.sh 1 2 3            # vídeo sem áudio (UMA fila por vez)
VER=1 bash fecha.sh 1 2 3           # mix + mux + qa.py + LUFS -> proj/NN_*/NN_<Nome>_v1.mp4 (resumo em proj/fecha.log)
```

O resumo de cada short precisa dizer:
- `APROVADO`;
- sincronia da voz `+0.0 ms`;
- `I: -14.0 LUFS`;
- `trilha vai até o fim: ok`.

### 8. QA completo: só entregue depois

O QA do fechamento não basta: ele passa e ainda sobram defeitos reais (produto partido, trilha com pausa antes do CTA,
gancho sem música, true peak alto, jump cut).

Rode TODOS os gates de `receitas/azul-com-telas-3d/references/qa-e-entrega.md`:
- `textos_qa.py` e `textos_fala.py`;
- folhas do mp4 final em partes legíveis (`folha_final.py` + `folha_partes.py` + `folha_extra.py`), lendo TODAS;
- `audio_qa.py`;
- `trilha_vs_voz.py`;
- `jump_cuts.py`.

Corrija, rerenderize só o que mudou e rode o QA de novo.

### 9. Entrega

- `python entregar.py`: última versão para `<projeto>/FINAL/<tema>/NN_<Nome>.mp4`, mais o LEIA-ME com a trilha de cada short.
- Confira byte a byte a FINAL contra a vK.
- Rode `registrar.py add` das trilhas.
- Registre no `CLAUDE.md` do projeto (ou na memória do Claude Code) as versões finais, as trilhas e o que mudou.
- Drive ou envio externo: só com ok explícito da pessoa.
- Se a cópia falhar por arquivo aberto no player, tente de novo em alguns segundos.

## Regras de texto, cor, som e imagem

**Texto e rosto:**
- **Nenhum texto ou ícone na frente da boca ou do rosto.** O motor protege o rosto com a câmera virtual. Confira nas folhas, inclusive o rosto das pessoas do B-roll; se cair em cima, use `pos="cima"`.
- **Sem recorte da pessoa.** Use fundo expandido mais câmera.
- **Destaque lento e suave:**
  - 0,75 s, curva suave;
  - nunca atravessa corte: volta 1 quadro antes;
  - o corte vizinho sempre troca o enquadramento.
- **Caixa de frase:**
  - maiúscula só no começo de frase e no nome do produto (ex.: "Beneficios en Vida");
  - alerta em CAPS.
- **Sem palavra solta:**
  - palavra curta leve sozinha numa linha sobe para a linha vizinha ou vira prefixo leve da chave ("to protect");
  - no bloco lateral, palavra curta em negrito cresce (desenho aprovado).
- **Listas:** um item por linha, entrando um a um.
- **Nada de borda a borda:** pilha ≤ 760 px; linha única comprida vira 2 linhas equilibradas.
- **Nome do produto nunca partido em duas linhas** e nunca no bloco lateral estreito.
- **Termo-chave = maior linha** do lock-up. Na pilha, o apoio fica ≤ 0,85 da chave.
- **Ícone encaixado** como uma palavra do lock-up. A chave não encolhe por causa dele.

**Cor:**
- **Roupa onde o azul não lê** (ex.: blusa rosa): termo-chave BRANCO. Azul royal, aura e faixa não servem.

**Som:**
- **SFX de letra = kit**, um clique por linha:
  - alternando `t_snap1`, `t_mouse` e `t_enter`;
  - `forte` em linha grande ou chave, `leve` nas pequenas;
  - sem shimmer (soa como címbalo).
- **Pop do ícone:** só `popup_c_Bubbly` a −38, sozinho (tira o clique de letra ±0,18 s).
- **Trilha:**
  - cinematográfica/emocional, uma diferente por short;
  - −15 dB em relação à referência;
  - o gancho não pode ficar sem música;
  - a trilha não some antes do CTA.
- **Referência nomeada pela pessoa** (ex.: "os mesmos SFX do edit premium"): copie os arquivos e os níveis dela; não invente.

**Imagem e corte:**
- **Jump cut:** nenhum corte com o mesmo enquadramento dos dois lados. Use leve punch-in (1,15) no quadro exato do corte.
- **B-roll fiel ao público** (no caso americano de seguros):
  - obra real nos EUA;
  - operário, não estudante;
  - família americana;
  - empresário de terno;
  - paciente 40+.
  - Detalhes em `receitas/azul-com-telas-3d/references/broll.md`.
- **Tela de aparelho em branco no B-roll:** troque a tela no próprio clipe (`receitas/azul-com-telas-3d/motor/extras/tela_fone.py`) em vez de trocar o plano.

## Armadilhas técnicas

**Render e filas:**
- **Duas filas de render ao mesmo tempo corrompem os trechos.** Uma fila por vez.
- **TaskStop não mata o loop do bash no Windows.** Use `taskkill /PID <bash> /T /F`.

**Câmera:**
- **Troca instantânea de câmera é degrau (dur < 0,01).** Uma rampa de 1 ms cai entre quadros e pisca.
- **Motion blur nunca amostra através de corte, punch ou troca seca.**
- **Punch de corte precisa do tempo EXATO do corte** (`D.corte(t)`). 0,4 ms depois = 1 quadro velho = piscada.

**Código e logs:**
- **Comentário no meio da linha engole o resto da chamada.** Comentário sempre em linha própria.
- **Log no Windows:**
  - o Python grava "até" em cp1252;
  - o `fecha.sh` lê a saída de cada short com `PYTHONIOENCODING=utf-8`;
  - o grep usa `at.{1,2}`.

**Blender e 3D:**
- **`SECO=1` não chama o Blender.** Serve para a validação a seco. Still de cena com 3D sai sem `SECO`.
- **Mudar o tamanho de um ícone 3D cria um parâmetro novo**, e o Blender rerenderiza o ícone.

**Mix:**
- **loudnorm de 1 passada fica em −15,4 em vídeo curto.** Use 2 passadas.
- **`inicio_auto` com a mediana traz o clímax cedo.** Use o percentil 85 do envelope suavizado.

**Arquivos:**
- **Arquivo da FINAL aberto num player:** PermissionError. Tente de novo.

## Referências (leia a da etapa)

| Arquivo | Conteúdo |
|---|---|
| `receitas/azul-com-telas-3d/references/identidade-e-letreiros.md` | paleta, fontes, tipologias, todas as regras de texto, animação, safe zone |
| `receitas/azul-com-telas-3d/references/camera-e-fundo-expandido.md` | placas de fundo expandido, câmera virtual, destaque, cortes e jump cut |
| `receitas/azul-com-telas-3d/references/telas-3d-blender.md` | tela azul 3D, ícones, transição persiana, Blender headless e cache |
| `receitas/azul-com-telas-3d/references/audio.md` | escolha e edit da trilha na Epidemic, mix, níveis de SFX, master, cadeia de voz |
| `receitas/azul-com-telas-3d/references/broll.md` | Pexels pelo navegador, preferências do público, checagens, troca de tela |
| `receitas/azul-com-telas-3d/references/qa-e-entrega.md` | todos os gates com comando e critério, entrega e LEIA-ME |
| `receitas/azul-com-telas-3d/references/estagio1-polidos.md` | corte por forma de onda, respiração, cor S-Log3, POLIDOS |
| `receitas/azul-com-telas-3d/references/estudo-ex1-ex2.md` | estudo quadro a quadro das 2 referências que originaram o estilo |
| `receitas/azul-com-telas-3d/versao-servidor-linux/SKILL-servidor.md` | uso em máquina sem NVIDIA |
