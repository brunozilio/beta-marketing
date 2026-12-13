# Podcast: episódio inteiro e cortes

> Receita do kit `do-bruto-ao-mp4` (edit-falando). `RAIZ` é o caminho absoluto da pasta `do-bruto-ao-mp4/`, dois níveis acima desta receita. `KIT` = `"$HOME/.edit-falando/kit"` (Windows/PowerShell: `& "$env:USERPROFILE\.edit-falando\kit.cmd"`). `MOTOR` = `"$RAIZ/receitas/podcast/motor"`. Todo comando roda **de dentro da pasta do projeto** (um podcast por pasta, em `KIT pasta-projetos`). Regras: `$RAIZ/regras/podcast.md`.

Dois produtos saem do mesmo material, e a análise (passos 1 a 3) é feita uma vez só:
- **Episódio inteiro** 16:9 com troca de câmera por quem fala, silêncios encolhidos, `.srt` e capítulos.
- **Cortes** 9:16 para Reels/Shorts/TikTok: quem fala enquadrado, legenda palavra por palavra, chamada no topo. Opcional: acabamento premium na receita edit-falando.

## O que perguntar (só o que o material não responde)
1. Onde está o material (pasta ou arquivos) e o que quer: episódio, cortes, ou os dois. Quantos cortes.
2. Nome de cada pessoa (e qual microfone/câmera é de quem, se a pessoa souber). Nomes, marcas e termos com a grafia certa, para o Whisper.
3. Se é cliente: consulte a ficha dele (memória do Claude Code ou `CLAUDE.md` do projeto): regras de grafia, tom, o que não pode ir ao ar.

## 1. Ingerir e sincronizar (segundos a poucos minutos)
```
KIT py "$MOTOR/ingerir.py" "PASTA_OU_ARQUIVOS" [--mic "Nome=arquivo[:canal]"] [--nome "micA=Carlos"] [--ref arquivo]
```
- Lê tudo, separa câmera (vídeo) de microfone (só áudio; WAV com canais diferentes vira um microfone por canal), sincroniza pelo áudio e grava `projeto.json` e `audio/`.
- Leia o resumo: cada câmera com "começa X s antes/depois" e a **confiança da sincronia**. Abaixo de 8 aparece `BAIXA, CONFIRA`: rode de novo com `--ref` no arquivo de melhor áudio, ou confira se aquela câmera tem áudio.
- "os canais do áudio dessa câmera parecem ser microfones diferentes": é lapela gravando direto na câmera. Rode de novo com `--mic "Nome=cam.mp4:0" --mic "Nome=cam.mp4:1"`.
- "imagem útil WxH, o resto é tarja": gravação de Zoom, StreamYard ou similar. Normal; os recortes ficam dentro da imagem.

## 2. Quem fala (1 a 3 min por hora de câmera)
```
KIT py "$MOTOR/falantes.py" [--nomes "Carlos,Ana"]
```
- Com microfone por pessoa: fala pela energia de cada microfone (o nome da pessoa é o do microfone). Sem microfone: pelo movimento dos lábios; `--nomes` dá nome às pessoas da esquerda para a direita no plano aberto.
- Confira o resumo: cada pessoa tem de aparecer em pelo menos uma câmera ("aparece em: camA#0 fechado, wide#1"). "NENHUMA CÂMERA" ou uma câmera fechada ligada à pessoa errada: avise e confira a folha (passo 5) antes de seguir.

## 3. Transcrever (Mac: placa do Mac, ~4 min por hora; PC: NVIDIA)
```
KIT py "$MOTOR/transcrever.py" pt "Nomes, Marcas, termos"
```
Transcreve trecho a trecho já sabendo quem fala (com microfone, do microfone da própria pessoa). Grava `conversa.txt` (para ler: `[mm:ss] Nome: fala`), `palavras.txt` (tempo de cada palavra) e `transcricao.json`.

## Episódio inteiro
**4. Limpar:** `KIT py "$MOTOR/limpar.py"` encolhe pausas acima de 1 s para 0,45 s e tira o antes e o depois.
- Começo e fim do episódio: leia o começo e o fim do `conversa.txt` (papo antes de "valendo", "pode cortar", despedida depois do fim) e use `--de 00:45 --ate 58:10`.
- Trecho que não vai ao ar (pedido da pessoa, papo fora do assunto, erro técnico): `--tirar "12:30-13:10"` (pode repetir).
- Mais enxuto: `--silencio 0.7 --respiro 0.35`. Vícios: `--vicios`.

**5. Plano de câmeras:** `KIT py "$MOTOR/planejar.py"` e depois `KIT py "$MOTOR/render.py" folha`. **Olhe `teste/plano.jpg`** (um quadro por plano, com quem deveria estar falando). Plano errado (pessoa trocada, recorte cortando rosto): corrija antes do render. Saída 4K: `--saida 3840x2160`. Mais cortes: `--turno 0.7 --plano-min 1.4`; mais calmo: `--turno 1.5 --plano-min 2.5`. Aviso de ampliação acima de 2,5x: diga à pessoa que aquele recorte vai ficar mole.

**6. Prévia e render:** `KIT py "$MOTOR/render.py" inteiro NOME --previa 60` para conferir o primeiro minuto; depois sem `--previa`. No Mac, `--videotoolbox` é ~3x mais rápido (arquivo maior). Saem `saida/NOME.mp4` (−14 LUFS) e `saida/NOME.srt`.

**7. Capítulos (YouTube):** escreva `capitulos.json` com tempos do `conversa.txt` (`[{"t": "00:00", "titulo": "..."}, ...]`, um a cada mudança de assunto, mínimo 10 s entre eles) e rode `KIT py "$MOTOR/render.py" capitulos` → `saida/capitulos.txt`, já no tempo do vídeo final.

**8. Conferir (obrigatório):** `KIT py "$MOTOR/conferir.py" saida/NOME.mp4`. Tem de terminar em `OK`. Olhe `teste/folha_NOME.jpg`.

## Cortes
**4. Escolher os cortes:** leia o `conversa.txt` inteiro e escolha os momentos. O que procurar e como julgar: `$RAIZ/regras/podcast.md` (seção Cortes). Escreva `cortes.json`:
```json
[{"id": 1, "titulo": "nome curto", "ini": "12:03.4", "fim": "13:10.0",
  "chamada": "texto do topo, opcional, até ~40 caracteres",
  "tirar": [["12:30.0", "12:41.5"]], "nota": "por que este trecho prende"}]
```
Tempos do `conversa.txt` (início da fala); o fim exato está no `palavras.txt`. `tirar` remove uma divagação no meio.

**5. Conferir os cortes:** `KIT py "$MOTOR/cortes.py" conferir` encaixa início e fim nas palavras e mostra como cada corte começa e termina, a duração depois da limpeza e os avisos (meio de frase, sem ponto final, duração, trecho repetido). Ajuste até não sobrar aviso que importe. Mostre a lista à pessoa (título, duração, primeira frase) antes do render, se ela quiser escolher.

**6. Render:** `KIT py "$MOTOR/cortes.py" render [--ids 1,3] [--vicios] [--cor "#FFD84D"] [--caixa-alta]` → `saida/cortes/<id>_<titulo>.mp4` e `.srt`. Cor da palavra em destaque: a do cliente, se houver; senão o amarelo padrão.

**7. Conferir cada corte:** `KIT py "$MOTOR/conferir.py" saida/cortes/ARQUIVO.mp4 --corte ID` e olhe a folha.

**Premium (opcional):** `KIT py "$MOTOR/cortes.py" premium --ids 2` gera `saida/cortes/2_<titulo>_bruto16x9.mp4` (só quem fala, câmera fechada, sem legenda). Crie uma pasta de projeto nova para ele e siga `../edit-falando/RECEITA.md` desde o passo 1 com esse arquivo (letreiros, texto atrás da cabeça, telas cheias, trilha).

## Continuar de onde parou
A próxima etapa é a do primeiro arquivo que **não** existe: `projeto.json` (1) → `falantes.json` (2) → `conversa.txt` (3) → `edl.json` (4) → `plano.json` (5) → `saida/NOME.mp4` (6). Nos cortes: `cortes.json` → `saida/cortes/`. Render que parou: rode de novo; peças prontas em `cache/` são reaproveitadas.

## Refazer só uma parte
- Mudou nome de pessoa: `falantes.py --nomes` (ou `ingerir.py --nome`) e refaça do 2.
- Errou a grafia: corrija em `transcricao.json` só se for para legenda; o mais simples é rodar o 3 de novo com o termo certo.
- Mudou a limpeza: 4, 5 e 6. Mudou só o plano: 5 e 6.
