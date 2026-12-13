# Regras: áudio (R63 a R77)

Parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Os níveis de cada receita
estão na skill dela e não se copiam entre receitas (ver C16 e C17 em
`.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`).

---

**R63. Loudness de entrega.**
Vertical e social: −14 LUFS integrado em loudnorm de 2 passadas, true peak até −1 dBTP medido no arquivo final (mirar
−1,2 a −1,5, ou −2, porque o AAC sobe o pico). Depoimento 16:9 de cliente que pede assim: −16 LUFS, TP −1,5. Vídeo
pronto de outro editor entra na faixa −14 a −15 LUFS e TP até −1 (acima disso, limitador com oversampling e vídeo
copiado). Medir com `ffmpeg -i x.mp4 -af ebur128=peak=true -f null -`.

**R64. A voz sempre na frente; a trilha se mede contra a voz.**
Trilha e SFX sempre abaixo da voz, com ducking estável (nada de "sobe e desce"). Medir a cama em relação à voz medida, não
em LUFS absoluto: receita Lee `BED_REL=21` (21 dB abaixo da voz); edit falando ~16 dB abaixo durante a fala; receita azul
(`edicao-premium-3d`) ~13 dB; tela dividida ~10 dB (mais baixo some no celular). Começar mais baixo do que parece.

**R65. Trilha nova a cada vídeo, nunca repetida.**
Antes de escolher, `registrar.py check <ids>`; depois de entregar, `registrar.py add` (`acervo/trilhas-registro/`).
Vale também entre vídeos da mesma marca (um corte novo do mesmo filme pode manter a trilha). Perfil que posta todo dia: trilha
fora das últimas 10.

**R66. Trilha presente no gancho e até o último quadro, sem buraco.**
Pedir a edição do Epidemic 15 s mais longa que o vídeo e escolher o início para o corpo acabar no fim; o final da música
cai nos últimos ~3 s. Pausa dramática da faixa nunca antes do CTA (`preferenceRegions AVOID`). Intro longa e quieta deixa
o gancho sem música: subir a intro até +10 dB até o corpo segurar 2 s. Música contínua: encaixar o vídeo na faixa, nunca
pular trechos da música. Conferir o nível nos primeiros 3 a 10 s contra o vídeo aprovado.

**R67. Gênero pelo tom; escolher antes de montar.**
Gratidão e emoção: trilha sentimental (piano solo ou cordas suaves, ~70 bpm, sem bateria). Lote de conteúdo de perfil:
variar o gênero (no máximo 1 épico). Vlog: comercial com letra. Tutorial e explicativo: música bem baixa. Escolher a trilha
ANTES de montar (ela dita o ritmo) e medir BPM, drop, respiro e final. Na entrega, dizer por que escolheu e que não ouviu
(o agente mede, não ouve).

**R68. Nenhum som sintetizado por código.**
Nada de sino, sub boom, zumbido ou beep gerado com numpy ou oscilador, nem trilha sintetizada. Todo SFX é arquivo real: o
banco da receita (`assets/sfx*` das skills, `acervo/sfx-biblioteca/`), Epidemic Sound ou geração de som do ElevenLabs
(para o que nenhum banco tem). Antes da mix, procurar osciladores e geradores nos scripts de áudio e falhar se achar; dizer
"zero SFX sintetizado" no brief de todo delegado.

**R69. Referência nomeada: copiar os arquivos e os níveis dela.**
Quando a pessoa nomeia uma receita ("igual ao", "como no edit premium"), usar os mesmos arquivos e níveis, sem
inventar som novo. Na agência, SFX só do banco das receitas, nunca SFX "padrão" gerado.

**R70. Um SFX por evento visual, no quadro exato.**
O transiente (o estalo, não o pico de volume) cai no quadro do evento (alinhar pelo `hit_ms` do índice da biblioteca,
`.claude/skills/som-do-video/references/biblioteca-de-sfx.md`). Todo
letreiro tem som: 3 cliques alternando sem repetir seguido (`t_snap1`, `t_mouse`, `t_enter`). Nunca o mesmo som duas vezes
seguidas; nunca 4 sons empilhados no mesmo evento; boom nas palavras atrás da cabeça (pelo menos metade, nunca duas
seguidas); whoosh com pico no meio de cada pan; efeito final terminando no último quadro. "Som sem evento e evento sem som
soam amadores."

**R71. SFX baixos desde a primeira versão.**
Comece já baixo: os sons de letreiro aprovados ficam 30%, 15% e 30% abaixo do primeiro nível e os outros efeitos 20%
abaixo. Partida com a voz a −14 LUFS: ~−46 dB nas linhas pequenas e ~−29 dB nas fortes (receita: forte −29,2, leve −46,1, pico RMS de 1 ms);
cortes de live "bem baixinho" (key −36, 1ª palavra −52). Na dúvida, mais baixo.

**R72. Cadeia de voz.**
Voz ainda não tratada: cadeia "Locutor rádio": Voice Isolation 100 +
Dialogue Leveler na voz já cortada (no Linux: `isolate_audio` do ElevenLabs ou demucs + `acompressor`/`dynaudnorm`),
preset `3_Locutor_radio` (grave 120 Hz +4, médio 320 Hz −3, presença 5 kHz +3, ar 12 kHz +2, de-esser, compressor 4:1 +
6:1) e loudnorm em 2 passadas. Voz já polida ou de receita com cadeia própria (Lee: ganho fixo da lapela a −16 LUFS,
nunca loudnorm dinâmico num corte) fica como a receita manda. Nunca realce automático de voz por IA; nada de compressão a mais que
esmague a voz.

**R73. Voz sintética.**
ElevenLabs `eleven_v4` (o v3 soa sem variação). Voz aprovada não se regenera: corrige no mix. Roteiro de voz em grafia
fonética ("IA" = "iá", números por extenso, sigla como se fala), tela em grafia normal. O v4 sai quase sem pausa: abrir 0,25
a 0,4 s entre blocos com ffmpeg, nunca regenerar por isso. Nunca pitch shift ou formant shift para mudar idade ou timbre.

**R74. Conferir todo áudio gerado antes de mostrar.**
Transcrever (Scribe com eventos de áudio): só sobe o que transcreve igual ao pedido (o SFX gerado às vezes FALA o prompt);
ouvir pronúncia de siglas e nomes; o take de vídeo gerado com "sound effects only" vem com cama musical baixa: avisar e não
usar o som do take sem conferir.

**R75. Ajuste só de som nunca renderiza o vídeo de novo.**
Refazer mix e mux da última versão (segundos), com vídeo copiado; trocar só a trilha reaproveita voz e SFX idênticos.

**R76. Spotting pela ação.**
O som cai no golpe da ação, não no deslocamento do corte. Antes de usar um SFX, contar quantos golpes ele tem (arquivo de
vários golpes se recorta). Depois de QUALQUER mudança de montagem, refazer o spotting.

**R77. Prévia e cópia de revisão com áudio decente.**
AAC de pelo menos 192 kbps (a 128k os cliques sobem o pico de −1,9 para +0,3 dBTP); medir o pico da cópia reencodada e
limitar a −1,5 dBTP antes de subir.
