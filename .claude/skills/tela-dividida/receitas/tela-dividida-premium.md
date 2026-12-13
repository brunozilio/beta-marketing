# Tela dividida premium

Vídeo 1080x1920 para Instagram. Embaixo, o avatar falando, a 1,0x, quadro a quadro. Em cima, motion
gráfico que **mostra** o assunto de cada frase. A cabeça recortada atravessa a linha da emenda e tudo
de cima passa por trás dela. A legenda fica no peito. As regras gerais estão em `.claude/skills/tela-dividida/SKILL.md`;
aqui estão os comandos.

Nesta receita, `T` = `.claude/skills/tela-dividida/receitas/tela-dividida-premium` (scripts, `references/`, `assets/`
e `exemplos/` partem daí). Exemplo aprovado, quando houver: `$T/exemplos/<exemplo-avatar>/` (folha de quadros) e
`$T/assets/template/scene/cenas.js` (o código dele); `assets/` e `exemplos/` não vêm com a skill, ver
`$T/ARQUIVOS-FALTANDO.md`. Antes da primeira vez numa máquina: `$T/references/instalacao.md` e
`python3 $T/scripts/verificar.py`.

## As regras que não se negociam (e por quê)

1. **Em cima é gráfico, não texto.** A legenda já carrega a fala: frase em cima vira texto repetido. Só
   números, rótulos de 1 a 3 palavras em mono e uma palavra de impacto rara.
2. **Cada vídeo diferente do anterior.** Um perfil que posta todo dia não pode ter a mesma cara todo dia.
   O `$T/scripts/sortear_estilo.py` sorteia estilo de cor e tipo (sem repetir os últimos 3), fio condutor e
   transição (diferentes do vídeo anterior) e a variante de cada cena (diferente da última vez daquele tipo),
   e guarda o histórico no arquivo da variável `TELA_DIVIDIDA_HIST`. Trilha nunca entre as últimas 10.
   Siga o plano sorteado; se ele forçar um estilo, o resto continua variando.
3. **Padrão das referências** (`$T/references/padrao-motion.md`): troca na batida, cor
   chapada, física (passa do ponto e volta, amassa e estica), borrão de movimento forte, um fio condutor
   que nasce de trás da cabeça e costura as cenas, interface refeita em componentes (nunca print cru).
4. **Fontes e cores só dos estilos fechados** (`$T/assets/estilos.json`). Nunca Sora, Manrope, Instrument Serif
   nem degradê com brilho: dão "cara de IA". Cor sempre por papel (COR.escuro, COR.claro,
   COR.acento, COR.sec, COR.extra, COR.tinta) e fonte por função (NUM, TIT, UI, MONO): é isso que deixa
   o mesmo código sair em qualquer estilo.
5. **Recorte limpo no fundo claro.** A cabeça sobre creme/branco denuncia qualquer halo. Use o caminho
   de `$T/references/recorte.md`; o microfone entra no recorte.

## Fluxo

**1. Material.** Roteiro (ou tema) e o vídeo do avatar. Se precisar gerar, `$T/references/heygen.md`
(MCP do HeyGen, crédito do plano; a API cobra à parte). Uma pasta por vídeo, fora da skill.

**2. Projeto.**
```bash
python3 $T/scripts/novo_projeto.py --video avatar.mp4 --projeto DIR --perfil @perfil
```
Extrai os quadros, transcreve palavra por palavra (`dados/palavras.js`), mede a voz (`dados/env.js`),
acha o rosto e cria `dados/projeto.json` + `scene/` (modelo) + `assets/`.

**3. Cenas pelo sentido de cada frase.** Leia `dados/palavras.json`, quebre a fala em trechos de 3 a 6 s
e classifique cada um: `numero`, `comparacao`, `processo`, `ferramenta`, `pessoa`, `abstrato`, `atencao`
(o que cada um vira está em `$T/references/biblioteca-cenas.md`). Depois:
```bash
python3 $T/scripts/sortear_estilo.py --projeto DIR --cenas pessoa,atencao,comparacao,numero,processo,abstrato,abstrato
```
Sai `plano.json` (estilo, fio, transição, variante de cada cena) e `scene/estilo.js`.

**4. Trilha** (`$T/references/audio.md`): pelo MCP da Epidemic (sem ele, peça a trilha à pessoa), uma faixa instrumental que não esteja em
`trilhas_proibidas`, editada para a duração exata, em `out/trilha.wav`. Meça a batida (o roteiro visual
anda nela) e registre: `python3 $T/scripts/sortear_estilo.py --registrar-trilha DIR <id>`.

**5. Recorte** (rode enquanto escreve as cenas, leva ~40 min no Mac):
```bash
python3 $T/scripts/roto.py --projeto DIR --mic "x0,y0,x1,y1"     # olhe um quadro para achar a caixa do microfone
python3 $T/scripts/refinar_recorte.py --projeto DIR
```

**6. Escrever `scene/cenas.js`.** Reescreva o arquivo do exemplo para este roteiro. Uma `scene(a, b, cores)`
por trecho, com as cores chapadas trocando na batida; cada cena tem `u(t)` (desenho) e `bola(t)` (onde
o fio condutor está). Use os blocos do exemplo como peças (retrato em meio-tom, equalizador, cartões
virando, interface com cursor, grade em onda, esteira, editor de curvas, camadas 3D, implosão) e crie
as variantes que faltarem seguindo a biblioteca. Tempos presos à palavra: entrada 1 a 2 quadros antes da
sílaba. Preencha em `dados/projeto.json`: `secoes`, `enquadramento` (troca A/B em cada corte de cena),
`flashes` e `rapidos` (janelas com 16 subquadros: trocas de cena, pulos do fio, viradas, contadores).

**7. Revisar por quadros antes de renderizar.**
```bash
node $T/scripts/render.mjs --projeto DIR --stills 0.5,2,4,... --out DIR/out/stills
```
Monte uma folha (um quadro a cada ~1,4 s) e confira a lista do fim. Corrigir aqui custa segundos;
depois do render custa 30 minutos. Mostre a folha à pessoa e espere o ok antes do render (AskUserQuestion na conversa
principal; como subagente, bloco `APROVAÇÃO:` com o caminho completo da folha).

**8. Som.** Eventos em `dados/sfx.json` (formato e níveis em `$T/references/audio.md`; só amostras reais, nunca os
sintetizados `quique`/`tique`), depois `python3 $T/scripts/mix.py --projeto DIR`.

**9. Render e conferência.**
```bash
python3 $T/scripts/renderizar.py --projeto DIR --nome v1
```
Confira: contagem de quadros = `quadros` do projeto, áudio do mesmo tamanho do vídeo, -14 LUFS,
uma folha de quadros do arquivo final. Só então entregue, com o caminho completo do arquivo, e peça a aprovação da
pessoa.

## Lista de conferência

- Nada em cima repete a fala; texto só em número, rótulo mono ou uma palavra de impacto.
- O fio condutor nasce e mergulha atrás da cabeça a cada troca; nada aparece do nada.
- Contraste: nada claro sobre `claro`, nada escuro sobre `escuro` (o sorteio já reprova paletas ruins,
  mas confira as cenas novas).
- Bola/fio por cima das cenas (o núcleo cuida), cursor só dentro da cena dele.
- Imagens desenhadas em canvas (meio-tom, pixelado) só depois do quadro carregar (`DEPOIS.push`).
- Nenhuma linha atravessando o rosto: a emenda fica atrás da cabeça e não tem brilho vazando.
- Recorte da cabeça sem halo, sem cadeira/capuz colado, microfone incluído.
- Legenda abaixo do queixo e acima de y 1480 (interface do Instagram); círculos de avatar mostram o rosto inteiro.
- Trilha audível: ~10 dB abaixo da voz (a -20 dB ela some).
- Avatar a 1,0x: nunca esticar ou repetir quadro; 25 fps se a fonte for 25.
- Ícones 3D com alfa (PNG), nunca JPG com `screen` (aparece um quadrado).

## Onde está cada coisa

| Arquivo | Para quê |
|---|---|
| `$T/references/padrao-motion.md` | O que as 5 referências fazem, medido; ritmo, física, letras, borrão |
| `$T/references/biblioteca-cenas.md` | Tipo de frase → variantes de cena → como desenhar cada uma |
| `$T/references/recorte.md` | SAM 2, microfone, fundo claro, a camada da pessoa, o que não serve |
| `$T/references/audio.md` | Epidemic pelo MCP, batida, níveis, eventos de efeito |
| `$T/references/heygen.md` | Gerar o avatar pelo MCP do HeyGen |
| `$T/references/armadilhas.md` | Sintomas, causas e consertos |
| `$T/references/instalacao.md` | Mac e Windows: dependências, SAM 2, Playwright, FFmpeg |
| `$T/ARQUIVOS-FALTANDO.md` | `assets/` (estilos, modelo de cena, fontes, ícones, SFX, referências) e `exemplos/`, que não vêm com a skill |
