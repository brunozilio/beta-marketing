# Som

O modelo não escuta. Tudo aqui é medição: forma de onda, espectrograma e nível. A decisão final sobre música é da pessoa, e a entrega precisa dizer isso.

## Trilha

Escolha a trilha antes do storyboard. Os tempos das cenas foram feitos em 88 BPM.

1. Busque no MCP do Epidemic com `bpm` 88, bateria seca e entrada forte. Baixe as finalistas com stems. Outro BPM pede refazer os tempos de cena e de efeito.
2. Compare com o vídeo de referência da pessoa por espectro e ritmo: `ffmpeg -i arquivo -lavfi showspectrumpic=s=1600x420:legend=0:scale=log:fscale=log -y espec.png` nos dois, e `batidas.py` nos dois.
3. Grave em `audio/trilha/trilha_full.wav`, `trilha_drums.wav` e demais stems.
4. Nunca repita faixa de outro filme: confira as já usadas na ficha do projeto.

## Grade

```bash
python <receita>/scripts/batidas.py audio/trilha/trilha_full.wav --bpm 88
python <receita>/scripts/batidas.py audio/trilha/trilha_drums.wav --bpm 88 --ini 100 --fim 112
```

Procure três coisas: a seção densa, a seção com vazio de grave e a entrada forte (salto grande de nível).

Edite `sec` em `mix.py`, com blocos `(início no filme, fim no filme, ponto na faixa)`. Um quarto campo tira o reforço de chimbal do bloco, para o vazio de grave. Blocos cortam em número inteiro de batidas, com emenda de 6 ms. **A entrada forte precisa cair no clarão final:** no aprovado, ela estava em 26,245 s da faixa e chegava 0,33 s atrasada antes da medição.

Os ataques da bateria mostram onde bater na imagem. Letras do GIF caíram em semicolcheias reais (29,727, 29,897, 30,068) e a reação no tempo forte (31,6).

## Efeitos

Kit em `audio/sfx/` do projeto (FLAC; ativo que não vem com a receita, ver `receitas/promo-de-produto.md` da skill): `whip1-5`, `impacto1-2`, `sub1-2`, `glitch1-2`, `clique`, `tecla1-2`, `caneta`. Para ampliar, busque no Epidemic.

**Ataque lento:** `impacto2` tem pico em 0,5 s, `impacto1` em 0,16 s, os subs entre 0,12 e 0,17 s. Parecem no lugar pela grade, mas chegam atrasados. Para batida seca use uma amostra real de bumbo com ataque curto (banco, Epidemic ou ElevenLabs) e deixe o impacto só como corpo, adiantado 0,05 a 0,1 s. A função `bumbo()` de `mix.py` sintetiza o som por código, o que é proibido (R68 em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`, C12 em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`): troque as chamadas dela por `coloca` com a amostra real.

Em `coloca`, `fade` vale para as duas pontas: fade longo mata o ataque. Em batida, use `fade=.001`.

## Mapa de som do filme

| Momento | Som |
|---|---|
| Slam do título | ruído largo, glitch, impacto |
| Digitação | teclas com ritmo de gente, nunca regulares nem acima de 20 por segundo |
| Clique | clique alto, impacto curto, 36 teclas em leque para os pixels |
| Riscos | caneta recortada por traço |
| Reveal | glitch, corpo de impacto, sub |
| Logo travado | clique grave e impacto curto em cada corte |
| GIF | bumbo nas letras, chicote no mergulho, bumbo forte na reação, cliques na parede, trilha repetindo semicolcheia |
| Vazio | só melodia, teclas e anel |
| Mural | chicote em cada giro |
| Clarão | sub, bumbo, impacto, tom curto; a trilha sai em varredura até o silêncio |

Orçamento: efeito só com evento na tela. Nada de sino mágico, shimmer ou riser em todo corte.

## Conferência

```bash
python audio/mix.py
python <receita>/scripts/medir_audio.py audio/mix.wav 29.727,31.6,42.867
```

- -14,0 LUFS, pico até -1 dBFS.
- Cada batida importante sobe 6 dB ou mais na janela do tempo. Se não subiu, não existe: foi assim que os impactos mortos do GIF apareceram.
- Fim sem clique: os últimos 50 ms perto de zero.
