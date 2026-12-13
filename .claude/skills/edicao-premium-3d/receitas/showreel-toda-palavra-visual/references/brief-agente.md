# Pedido para subagente (storyboard de um vídeo)

Num lote, cada storyboard vai para um subagente, delegado com a ferramenta Agent (para continuar a mesma conversa com ele,
SendMessage). O orquestrador:
- prepara a mídia (`novo_projeto.sh`), as placas (`alinhar_placa.py`) e as trilhas;
- roda a fila de render;
- faz o QA final.

O agente só escreve o storyboard, as cenas Blender (pela trava) e itera por stills. Adapte o modelo abaixo e mande como o prompt da delegação.

```
Você vai criar o STORYBOARD EM CÓDIGO do vídeo <ID> no estilo "showreel premium 3D".
A skill está em <SKILL> (.claude/skills/edicao-premium-3d) e a área de trabalho em <HOME> (mídia em <MEDIA>/<ID>).

LEIA ANTES (obrigatório):
- <SKILL>/receitas/showreel-toda-palavra-visual.md e, em <SKILL>/receitas/showreel-toda-palavra-visual/references/: estilo-e-regras.md, motor-api.md, blender.md
- o modelo: <HOME>/projetos_exemplo/C017A/ (scenes.js + corpo*.js + cta.js) e o protótipo C005/scenes.js (a régua)
- <MEDIA>/<ID>/audio/palavras.txt (índice, início, fim, palavra)

O vídeo já está cortado, com cor e voz prontas: NÃO mexa no corte nem no áudio.
<Pedidos específicos da pessoa para este vídeo, ex.: "demonstrar literalmente X na frase Y", LOG só em a–b, voz afinando…>

FAÇA:
1. PLANO no topo do scenes.js (tempo → frase → ideia ligada ao SIGNIFICADO → técnica); variedade, sem repetir truque seguido.
2. scenes.js em <HOME>/projects/<ID>/: setupRoom, setPlateFn p3d:1 (câmera 3D + luz alt/altMix), setPostFn, FONTS, FONTS3D,
   MUSIC {drop, quiet, end}. Efeitos (sfx/impact/flash/fast/caHit) FORA dos builds.
3. Heróis Blender: ≤ 6 sequências ≤ 72 quadros; teste 1 quadro; render SÓ por `bash <HOME>/blender/b3d.sh`; bbox_seq.py depois.
   Símbolo da marca = simbolo_kit.py (6 pílulas de vidro), NUNCA cubo.
4. Stills: `cd <HOME>/motor && node run.mjs <ID> stills t1,t2,… <pasta dos stills>` + `python <HOME>/scripts/folha.py <pasta dos stills> 12`.
   Máximo ~40 por rodada. Itere até: nada no rosto, herói com ≥ 30 px de folga do cabelo, legenda nunca sobre herói,
   nada estourando a tela, entradas e saídas no tempo da fala. (Sem recorte ainda, o objeto de trás cobre a pessoa: normal.)
5. `node run.mjs <ID> cues` → "palavras sem visual: []".
6. NÃO renderize o vídeo (o orquestrador faz). NÃO rode `fazer.sh`/`fila.sh`.

RESPONDA no recado final com: plano por cena, lista de sequências Blender (pasta, quadros, início), o MUSIC, logRange (se usou) e ressalvas.
```

Depois que o agente entregar, o orquestrador:
1. confere stills próprios nos pontos críticos;
2. roda `node run.mjs <ID> mapa` e `python scripts/roto_hd.py <ID>`;
3. enfileira na `fila.sh` e faz o QA (`qa-e-entrega.md`).
