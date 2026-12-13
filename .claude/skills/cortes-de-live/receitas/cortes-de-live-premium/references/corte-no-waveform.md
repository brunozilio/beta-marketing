# Corte no waveform (bases sem palavra comida)

O Whisper erra as bordas das palavras em 50–150 ms (marca o fim cedo, o início às vezes adiantado). Por isso **nenhum corte usa o tempo do Whisper direto**: ele só diz QUAL palavra; o envelope de energia diz ONDE cortar.

## Arquivos

| arquivo | o que é |
| --- | --- |
| `src/audio48k.wav` | áudio mono 48 kHz da live (gerado no passo 1) |
| `palavras_janelas.json` | palavras retranscritas SÓ nas janelas dos cortes, **sem VAD** (`retranscrever.py`): é o que o corte usa |
| `plano_cortes.py` | `PAUSA`, `REMOVER`, `SHORTS` (formato no exemplo que o `novo_projeto.py` cria) |
| `cortes.json` | saída: pedaços `[ini, fim]` de hook / pausa / conteúdo por short, em segundos da live, já em quadro inteiro |

## O que o `cortar.py` faz (já implementado)

- Envelope RMS de 15 ms a cada 2,5 ms; limiar local = piso + 28% (fala − piso), medido numa janela de 2 s ao redor.
- **SAÍDA:** primeiro trecho silencioso (≥ 0,10 s abaixo do limiar) depois de 60% da última palavra, até antes do meio da palavra seguinte. Sem silêncio → menor vale (AVISO).
- **ENTRADA:** último silêncio (≥ 0,06 s) antes do ataque da 1ª palavra, numa janela que começa a 60% da palavra anterior e vai até +0,15 s depois do início marcado. Sem silêncio → menor vale (AVISO).
- **Respiros e pausas internas** ≥ 0,22 s com vale real são removidos (folga de 60 ms antes e 40 ms depois); protege palavra fraca (não corta no miolo de palavra).
- `REMOVER` tira trechos à mão (vício, tropeço, "okay", estalo).
- Ajuste a **quadro inteiro (30 fps)**: entrada para trás, saída para frente, só se o quadro continuar em silêncio.
- Imprime `AVISO` (entrada/saída sem silêncio, entrada > 0,35 s antes da palavra, saída > 0,6 s depois) e `ENERGIA SEM PALAVRA` (som de fala sem palavra atribuída = "ãh", respiro, gaguejo, sobra de frase).

Trecho com borda que precisa ser fixada à mão: `(ini_1a, ini_ultima, entrada_fixa, saida_fixa)`: use `None` no lado que fica automático. Exemplo: `(1050.46, 1056.98, 1050.8000, None)`.

## Ferramentas para OLHAR

- `wav.py plot <nome> <ini> <fim> [marcas...]` → `wave/<nome>.png`: forma de onda com as palavras, envelope em dB com o limiar, espectrograma. Marcas verdes = onde você pretende cortar.
- `risco.py` → lista bordas em que o nível no corte está perto do limiar ou há pico de fala nos 25 ms do lado de fora. `qa_lista.py risco.txt` desenha só essas em `qa/risco_NN.png` (12 por folha).
- `qa_bordas.py <prefixo>` → todas as bordas de um short (verde = o que fica, linha vermelha = corte).
- `conferir_emendas.py <mp4> en [ini:dur ...]` → retranscreve janelas do arquivo renderizado **sem initial_prompt** (com prompt o Whisper alucina e "conserta" o erro que você quer achar).

Leia os PNGs com a ferramenta Read. No espectrograma: fala = faixas horizontais (formantes); sibilante/fricativa (s, z, f, ch) = mancha clara acima de 4 kHz: **a cauda dela conta como palavra**.

## Checklist das notas do cliente (rodar em TODO short, antes de mandar a base e antes do final)

1. **Nada de sobra da frase anterior no começo** (ex.: o fim de um "right?"). Meça os primeiros 0,5 s de TODO pedaço; se houver fala antes da 1ª palavra, entre no vale depois dela. O Whisper pode chamar a sobra de outra coisa ("They're", "All right"): confie no espectrograma (entonação subindo = "right?").
2. **Tirar tropeços e recomeços** ("eh", "a sing… single dime"). No espectrograma: sílaba repetida, ou "s" duplicado com pausa no meio. Corte do vale antes do tropeço até o ataque da palavra repetida, mantendo o sentido ("split a | single dime"). Se o trecho aparece duas vezes (gancho + fim em loop), corrija nas duas.
3. **Nunca comer o fim da palavra** (ex.: saída no meio do "-ster" de "monster" ou do "-ces" de "finances"). Fricativa e sibilante final e cauda de vogal vão até o envelope cair de verdade (abaixo do limiar por ≥ 40 ms). Na dúvida, estenda a saída e deixe a fade de 10 ms trabalhar.
4. **Bordão do falante é sagrado** (ex.: "Refinance your finances"): cada sílaba inteira.
5. **Conferência depois de renderizar:** `conferir_emendas.py` no início, nas emendas e no fim + espectrograma de cada borda de risco.

## Render da base (`render_bases.py`)

Cada pedaço é cortado em **quadro exato** (`N = round(dur*30)`) e o áudio em **amostra exata** (`N*1600` a 48 kHz), com fade de 10 ms nas pontas (não estala). A pausa = último quadro do gancho congelado + room tone real da `PAUSA`. Os `assert` garantem quadros e amostras; concatenação sem reencode → `cortes/<nome>_BASE.mp4` (16:9, sem edição). O motor desenha a capa por cima da pausa, então o congelado nunca aparece seco.
