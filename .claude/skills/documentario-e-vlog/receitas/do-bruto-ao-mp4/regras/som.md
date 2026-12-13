# Som

- **Final em −14 LUFS** integrado, pico verdadeiro −1,5 dBTP (normalização em duas passadas). O `conferir.py` de cada receita mede.
- **Trilha** a −12 dB debaixo da voz, com ducking. Trilha pelo conector da Epidemic (ou Artlist); escolher a trilha **antes** de montar, porque ela dita o ritmo.
- **Efeitos sonoros** com o **transiente** (não o pico de volume) no quadro exato do evento. Bem baixos: ~−46 dB nas linhas pequenas e −29 dB nas fortes, com a voz em −14 LUFS.
- Padrão validado no edit falando:
  - entrada de letreiro: alternar 3 cliques sem repetir seguido;
  - cada pan de câmera: whoosh a 35% (−9 dB), pico no meio do movimento;
  - início do clipe: flash carregando a 40% (−8 dB) em 0 s;
  - fim: whoosh agudo terminando no último quadro;
  - número digitado: um toque de teclado por caractere, a 30%.
  - Comece já baixo: os sons de letreiro aprovados ficam 30%, 15% e 30% abaixo do primeiro nível e os outros efeitos 20% abaixo.
- Buraco de ~15 dB meio segundo antes de um corte grande e um impacto na palavra mais forte (gramática da mesa de provas).
- Nenhum efeito sintetizado em código (regra R68 em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`): todo SFX é arquivo real com o nome da vaga (`../sfx/LEIA-ME.md`). Mistura com `amix=normalize=0` + `alimiter`.
