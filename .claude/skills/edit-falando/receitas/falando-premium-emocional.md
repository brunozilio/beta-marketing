# Edit premium de pessoa falando (Windows com GPU NVIDIA, ou Mac Apple Silicon)

> **Regra máxima: corte sempre pela forma de onda.** Nunca pelo timestamp do Whisper ou da transcrição (vem adiantado até ~1 s e come palavras). Cada borda em silêncio real ≥ 80 ms; vale curto dentro de palavra (p/t/k) não é silêncio; olhe ±1 s: se a fala volta logo, a pausa é no meio da frase e a palavra entra; vale entre palavras encadeadas se mede no áudio bruto. Palavra faltando na retranscrição final = erro de corte, nunca entregue. Detalhes na skill `corte-pela-forma-de-onda`.

Pipeline em Python que roda local (Windows com GPU NVIDIA, ou Mac). O Claude escreve só o `roteiro.py` de cada vídeo; o motor faz câmera, letreiros, roto, telas cheias, mixagem e montagem.

`<skill>` = a pasta desta receita, `.claude/skills/edit-falando/receitas/falando-premium-emocional/` (onde estão `motor/` e `referencias/`). No Windows, depois da instalação, use `editpy` (Python do ambiente com CUDA) e a variável `$env:EDIT_SKILL` apontando para essa pasta.

## 0. Instalação (uma vez por máquina)
- O instalador do Windows (`instalar_windows.ps1`, chamado pelo `INSTALAR.bat`) não acompanha esta cópia da receita: peça à pessoa a pasta original da skill antes de instalar. Com ele: PowerShell na pasta → `Set-ExecutionPolicy -Scope Process Bypass` → `.\instalar_windows.ps1`, depois abra um PowerShell novo.
- Conferir: `editpy $env:EDIT_SKILL\motor\verificar.py` precisa terminar em **TUDO PRONTO** (GPU CUDA = OK; no Mac, GPU = Apple Silicon (MPS)).
- Recortes de papel (`assets/props`) e trilha de exemplo ficam fora da skill: veja `receitas/falando-premium-emocional/ASSETS-NO-ACERVO.md` antes do primeiro render.

## 1. Fluxo de um vídeo (rodar tudo DE DENTRO da pasta do projeto)
```
editpy $env:EDIT_SKILL\motor\novo_projeto.py "C:\...\bruto.mp4" "C:\Edits\nome"
cd C:\Edits\nome
editpy $env:EDIT_SKILL\motor\transcrever.py pt "Benefício em Vida, policy, claim, nomes próprios"
editpy $env:EDIT_SKILL\motor\detectar_cortes.py
editpy $env:EDIT_SKILL\motor\rastrear_rosto.py
```
2. **Trilha**: no MCP do Epidemic Sound, buscar trilha emocional cinematográfica sem voz (ex.: "emotional cinematic piano strings hopeful documentary"), editar com `EditRecording` para a duração exata do vídeo (`forceDuration`), baixar WAV em `musica/trilha.wav`. Ápice da trilha perto do pico emocional da fala. **A trilha vai até o fim**: o final da música tem que cair nos últimos ~3 s do vídeo. Algumas edições do Epidemic com `forceDuration` começam o final 10-15 s antes e caem 30 dB. **Receita que funciona:** peça a edição **15 s MAIS LONGA que o vídeo** (`targetDurationMs` = duração + 15000, sem `requiredRegionsAtOffsets`). O `mix.py` corta no fim do vídeo com fade de 1,8 s sob o whoosh final, e a música chega cheia ao fim. Colar só o final da original não resolve: o final dessas faixas é uma cauda longa. Se a parte final ainda cair, use `TRILHA_INICIO = 5.0` no roteiro (começa a faixa mais adiante). O `mix.py` imprime `AVISO TRILHA` quando ela morre cedo.
3. **Roteiro**: rode `editpy $env:EDIT_SKILL\motor\planos.py` para ver cada plano: tempo exato do corte, aberto ou FECHADO, posição e tamanho do rosto, e as falas com tempo. Depois escreva o `roteiro.py` (seção 2) a partir do modelo `<skill>/motor/roteiro_modelo.py`; as funções estão em `<skill>/motor/letreiros.py`.
   - Nos keyframes, use `K = M.CORTES` e `K[n]`. Nunca digite o tempo do corte à mão.
   - Para revisar os stills, `motor\folha_stills.py` monta folhas com a safe zone desenhada.
   - **Assets novos (recortes de papel):**
     - Gere com a ferramenta de edição de imagem conectada por MCP (modelo Muse Images 1.0, quando houver), partindo de um recorte existente sobre verde #00B140, prompt "printed paper cut-out sticker with a thin white paper border...". Sem ferramenta de imagem conectada, diga isso à pessoa e peça o recorte.
     - Depois rode `motor\recorte_verde.py entrada.webp nome --skill`. Ele recorta, preenche buracos, mantém vários objetos e devolve os vãos verdes à transparência. O PNG vai para `assets/props`.
     - Biblioteca (em `assets/props`): envelope_aberto/fechado, oculos, celular_antigo, smartphone, cartao, ramo_natal, mapa_americas, marmitas, estetoscopio, formatura, etiqueta_preco, lupa (lente transparente), casinha, cofrinho.
   - **Pessoa com cabelo volumoso (ex.):** no plano aberto use o=0.80/0.20 em vez de 0.70/0.30. Ponha `L.ZW = 330` logo depois de `L.iniciar`, para o bloco lateral não encostar no cabelo.
4. **Stills de teste** nos momentos-chave e OLHAR cada um: `editpy $env:EDIT_SKILL\motor\render.py quadros 7.6 12.5 25.4 ...` → `teste/q_*.jpg`.
5. **Roto** (só onde há texto atrás da cabeça): `editpy $env:EDIT_SKILL\motor\roto_sam2.py auto`
6. **Render**: `editpy $env:EDIT_SKILL\motor\render.py video` (processos automáticos; gradação na GPU). Refazer só alguns trechos: `--so 1800 2160`.
7. **Mix**: `editpy $env:EDIT_SKILL\motor\mix.py` → `saida/mix.wav`.
8. **Montar**: `editpy $env:EDIT_SKILL\motor\montar.py NOME_v1` → `saida/NOME_v1.mp4`.
9. **Conferir antes de entregar** (obrigatório): `editpy $env:EDIT_SKILL\motor\conferir.py saida\NOME_v1.mp4` e olhar `teste/cortes.jpg` e `teste/folha.jpg`.
10. **Revisão final** (obrigatória): `editpy $env:EDIT_SKILL\motor\revisao.py saida\NOME_v1.mp4` varre TODOS os quadros e tem que dar `RESULTADO: OK`. Ou seja: nenhum JUMP fora de corte, nenhum FLICK (inclusive o quadro errado logo após a troca de câmera), quadros = bruto e áudio presente.
Ajuste só de áudio = refazer passos 7 e 8 (2 min, sem render).

## 2. Como escrever o roteiro.py (regras validadas, não negociar)
Funções em `<skill>/motor/letreiros.py`. Tempos = início da palavra falada (palavras.txt). Conferir grafia de cada palavra: o Whisper erra (trocou "só via" por "Sabia").

**Câmera (`PLANO`)**
- Um keyframe no instante exato de cada corte (`cortes.json`), já parado. **Nunca arredonde o tempo do corte para cima** (corte no quadro 1993 a 23,976 fps = 83,1248 s; escrever 83,125 dá flick de 1 quadro). Use `M.CORTES[k]` no PLANO; o motor também gruda keyframes e telas cheias a menos de 0,6 quadro de um corte, e o `conferir.py` acusa `FLICK`. **Troca de câmera = corte seco**: sem punch-in/zoom de entrada, sem blur, sem flash P&B (ele vê como drop de frame).
- Movimento só: deriva lenta (z 1.00 → 1.03-1.06 no plano, 'lin') e pans laterais 'io' (Easy Ease) de ~1,0-1,2 s entre blocos. Motion blur é automático.
- `o` = posição do rosto: 0.70 (rosto à direita, bloco à esquerda), 0.30 (rosto à esquerda, bloco à direita), 0.82-0.87 (palavra serifada ao lado do rosto), 0.50 em planos fechados.
- O rosto nunca sai do quadro: a trava do motor centraliza quando a cabeça (com orelhas) não cabe. Não force deslocamento em plano fechado.

**Letreiros: texto do começo ao fim, variando (nunca o mesmo tratamento por mais de ~5 s)**
- `L.leg` legenda corrida (base), `L.forte` palavra de sentido, `L.bloco` lock-up lateral (light/bold/serifa, entrelinha óptica automática), `L.digita` número digitado (ex. "5 a 10"), `L.nome` lower third.
- **Safe zone do Reels** (respeite sempre que der), em 1080×1920: topo 250, esquerda 70; até y 1110 a direita vai a 1025; de 1110 a 1500 a direita para em 887 (coluna de curtir/comentar). Texto centralizado abaixo de y 1110 centra em **x 478**, não em 540. O motor já faz isso (`L.cx_seguro`, `L.w_seguro`; `forte`/`peq` aceitam `x=478` para empilhar linhas) e `L.finalizar` imprime `[safe zone]` para texto fora dela. Telas cheias (`TextoCena`): texto entre y 300 e ~660 com x 540, ou x 478 abaixo de 1110. Nome/cargo na faixa 1300-1490. Palavra de `L.capa` em plano MUITO fechado que cai inteira sobre a testa vira só contorno: nesses casos use `L.forte` serifado na frente.
- **Destaque emocional** em Instrument Serif itálica dourada (ACENTO), nomes próprios importantes também.
- **Encaixe (lock-up)**: todo texto de 2+ linhas é uma CAIXA. `L.bloco` (lateral) e `L.pilha` (centralizado, termina em `y_base`) já encaixam por padrão: cada linha ganha o corpo que a faz ocupar a mesma largura, com entrelinha óptica apertada (respiro 0,10 do corpo). Quebre em linhas CURTAS (1-2 palavras: "O seguro / de vida / tradicional") para o corpo ficar grande. Nunca `peq` + `forte` soltos um em cima do outro: use `L.pilha` (ex.: "Benefício em Vida / com as pessoas." colados).
- **Dinamismo tipográfico**: termo-chave (seguro de vida, Benefício em Vida, policy, morte, falecer, câncer, derrame, ataque cardíaco, acidente, dinheiro, família) SEMPRE em bold ou serifa, nunca em light. Na mesma caixa, alterne bold e serifa (ex.: "seguro de vida" bold + "tradicional" serifa); o light fica só para as ligações ("que", "e não", "como um"). Linha pequena de `heroi`/`capa` com termo-chave: `estilo_peq='bold'`.
- **Texto atrás da cabeça: abusar** (cerca de 9 em 2 min). `L.heroi` em plano aberto (palavra ao lado, fim entrando na cabeça). `L.capa` em plano fechado (altura da testa, NUNCA cruzando os olhos, NUNCA centralizada: num canto, alternando `lado='esq'/'dir'`). Por cima da pessoa aparece só o contorno fino (~1 px) da letra: é automático, não engrossar.
- Tipografia: tracking negativo e pares de fontes já estão no motor. Não trocar fontes.

**Regra de cliente (exemplo)**: escrever sempre **"Benefício em Vida"** (B e V maiúsculos, "em" minúsculo) e nunca separar a expressão em blocos/linhas diferentes. Plural: "Benefícios em Vida". Não acrescentar promessa financeira que a pessoa não falou.

**Telas cheias (`CENAS`, opcional)**: mesa de papel off-white quadriculado vista de cima, sombra de persiana, recortes de papel (`assets/props`) e documentos gerados em código (`<skill>/motor/documentos.py`: marca genérica, números fictícios, valor desfocado; nunca imitar marca/jornal real). Entram e saem em corte seco. Usar nos trechos em que a história fica concreta (carta, apólice, documento). Cenas em `<skill>/motor/cenas.py`.

**Sons**: cliques de letra, whoosh de câmera, whoosh das telas cheias, flash no início e whoosh final são automáticos no `mix.py`, nos níveis aprovados. No roteiro só: `TECLADO = L.digita(...)` (teclado real a 30%), `TIQUES` (outros números), `SONS_EXTRA` (impacto grave nas palavras atrás da cabeça, papel, notificação, riser; níveis do exemplo).

## 3. Níveis de áudio aprovados (já no mix.py)
Voz: highpass 70 Hz + compressor 2,5:1. Trilha: o `mix.py` primeiro NORMALIZA a faixa para -15,3 LUFS (volume da trilha aprovada) e depois aplica `TRILHA_DB` (-10 padrão) com ducking. Sem a normalização, uma faixa mixada mais alta entra mais alta e atrapalha a voz (uma faixa a -10,3 LUFS entra 5 dB acima). Final -14 LUFS, pico -1,2 dBTP.
Letras: 3 cliques alternando sem repetir (1º estalo do Snap Mechanism, clique de mouse, enter), estalo no quadro exato da entrada do texto. Best Whoosh no meio de cada pan (-12,9 dB); whoosh do pan, das telas cheias e o final ficam 20% mais baixos que o nível original (já no `mix.py`). Flash charging no início. Acute Whoosh com o fim no último quadro.
Se pedirem ajuste de volume, mexer nas constantes do topo do `mix.py` e refazer 7-8.

## 4. Checklist de entrega
- [ ] `conferir.py` diz "flick nos cortes: nenhum" e `teste/cortes.jpg` sem borrão, duplicação, flick ou P&B.
- [ ] Toda caixa de 2+ linhas encaixada (mesma largura, entrelinha apertada) e termo-chave em bold/serifa.
- [ ] Rosto inteiro em todos os planos; nenhuma palavra cruzando os olhos ou centralizada na cabeça.
- [ ] Nenhum texto abaixo da zona segura (exceto nome); nome não cobre a boca.
- [ ] "Benefício em Vida" com B e V maiúsculos e inteiro, se aparecer.
- [ ] Volume -14 LUFS, pico ≤ -1 dBFS.
- [ ] Grafia de nomes confirmada com o cliente.

## 5. Problemas conhecidos
- Flick na troca de câmera: cortes desalinhados. Rodar `detectar_cortes.py` de novo (ele mede o quadro exato com o mesmo leitor do render).
- Texto atrás sem máscara: rodar `roto_sam2.py auto` depois de mudar o roteiro.
- Memória: cada processo de render usa ~0,5 GB de VRAM com GPU; limite com `$env:EDIT_WORKERS_GPU=8`. Sem GPU: `$env:EDIT_GPU=0`.
- Outra edição renderizando ao mesmo tempo derruba as duas (memória): render uma de cada vez.

Referências de estilo: `receitas/falando-premium-emocional/referencias/` (estudos quadro a quadro do lettering e da mesa de recortes).

## Nunca palavra solta
Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta. Exceção: termo-chave de destaque grande e colorido. ANTES de renderizar, rode uma checagem automática em todos os letreiros e só renderize com zero.

## Corte pela forma de onda e texto colado na cabeça
- **Borda de corte NUNCA pelo timestamp do Whisper** (chega 0,3 a 1,2 s adiantado e come palavras). Decida cada borda olhando o envelope de 10 ms ±1 s: silêncio sustentado ≥ 80 ms; vale de 1 quadro dentro de palavra (oclusão de p/t/k) NÃO é silêncio; se a fala volta em < 1,2 s, transcreva esse pedaço: pausa no meio da frase entra no trecho. Vale entre palavras encadeadas se mede no áudio BRUTO (o Dialogue Leveler enche os vãos). Ferramentas: `.claude/skills/corte-pela-forma-de-onda/scripts/bordas.py` e `onda.py`.
- **Palavra faltando na retranscrição final = erro de corte** até prova em contrário pela forma de onda. Nunca descartar como "erro do Whisper".
- **Tempos dos letreiros = alinhamento forçado (MMS_FA)** na voz final, referenciados pela palavra (`T('and', 5)`), e QA `.claude/skills/versoes-e-entrega/scripts/qa_texto_fala.py` (letreiro entra quando a 1ª palavra é falada) antes dos stills.
- **Bloco lateral COLADO na cabeça:** a coluna fixa ZD_X/ZE_X deixa vão quando o rosto é estreito ou a trava recentraliza o rosto (planos fechados). Calcule o x pela cabeça real (0,62 × rosto, simulando a trava), não pela coluna fixa.
- **`alvos.json` do rastreio usa o índice do plano:** refazer sempre que os cortes mudarem.
