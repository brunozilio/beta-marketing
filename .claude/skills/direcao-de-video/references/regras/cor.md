# Regras: cor (R78 a R86)

Parte de `.claude/skills/direcao-de-video/references/regras-de-ouro.md`. Looks aprovados por cliente e câmera estão na
ficha do cliente (skill de marca ou memória do Claude Code) e os LUTs em `acervo/luts/`.

---

**R78. Ordem fixa: técnica, exposição, balanço de branco, look, acabamento.**
1) Conversão técnica log → Rec.709 (CST); 2) exposição por cena, todas no mesmo nível; 3) balanço de branco pelos neutros
reais (camiseta, louça, parede clara), medido (R−G e B−G ≈ 0) e conferido; 4) só então LUT e look; 5) glow, halation e grão
por último.

**R79. Log fica técnico até a pessoa escolher o look.**
Conversão pura (S-Gamut3.Cine/S-Log3 → Rec.709 gamma 2.4) sem LUT de look até a escolha; nunca exportar log chapado.
Rec.709 "sem preset" também leva trabalho de cor (casar câmeras, película, glow e grão); clipe já em 709 aprovado fica
intacto. LUT fixo de S-Log3 que posteriza: usar a gestão de cor do DaVinci + deband.

**R80. Cor se aprova em prints, nunca em render inteiro.**
Primeiro exposição e altas (sem glow, sem grão); depois glow e grão com crop a 100%. Mandar 4 a 5 variantes e uma grade A|B
do mesmo instante, com a versão atual na 1ª linha e a pele B/A medida; perguntar e só renderizar com o ok. Nunca
re-renderizar cor sem prints.

**R81. Casar câmeras pela pele, nunca pelo quadro inteiro.**
Caixas de pele (testa e bochechas) em instantes sincronizados, comparadas em log (stops) e na imagem graduada (B/A de luma,
R/G, B/G); alvo ±5% de luma e ±4% de cor; conferir o matiz, não só a saturação (fundo frio deixa a pele laranja); casar
também a roupa quando a cor dela importa. Medir os rostos das duas pessoas nos scopes antes de mexer na exposição.

**R82. Cor nova se refaz do log; pele só no matiz de pele.**
Nunca empilhar modelo ajustado sobre LUT pronta: refazer do log, com denoise de croma (`hqdn3d` ANTES da LUT) e grão leve.
Ajuste de pele só no matiz e croma da pele (Oklab), protegendo neutros e lábios (croma alto não mexe): ganho RGB global
deixa a cena magenta e puxar o matiz sem limite deixa os lábios laranja.

**R83. Altas: comprimir na luma e escalar o RGB pela razão.**
Nunca roll-off por canal (descolore as áreas claras e parece MAIS estourado). Quando a pessoa repete "estourado", mover
cerca de 1 stop, não 1/4. "Um pouco mais claro" numa frase sobre altas fala do resto da imagem, não do rosto. Janela nunca
abaixo do rosto que ela ilumina (vira placa cinza). Máscara de janela deixa contorno em quem se mexe: preferir ombro de luma
no log.

**R84. Não confiar no metadado: medir.**
Anamórfica sem metadado: medir um objeto redondo na parede por câmera (altura/largura 1,31 a 1,35 = 1.33x) e desespremer.
FX3 gravada em pé (display-matrix rotation=90) é 9:16 real: forçar 16:9 esmaga e PARECE anamórfico. Osmo Action em D-Log M
vem marcada bt709. Sony FX3/FX30/FX3A em S-Log3 vêm marcadas full range: alimentar o LUT com code/1023 (cubo sem remap de
entrada sai chapado) e converter o range com `zscale` antes do LUT no ffmpeg. Câmera B que "estoura a pele" pode ser véu de
luz na lente (pretos levantados), não clipping.

**R85. O LUT é da pessoa e da câmera daquela gravação.**
Usar `acervo/luts/<cliente>/<Pessoa>_<versão>_<câmera>.cube` só naquele material; nunca o LUT de uma pessoa em outra. LUT novo
ganha nome novo a cada versão (o DaVinci guarda cache). No ffmpeg, caminho de cubo relativo no Windows (o ":" de `C:` quebra
o filtergraph); concat com copy perde as tags de cor (reaplicar `hevc_metadata`).

**R86. Looks aprovados que viram ponto de partida.**
Depoimento em log: "SEP V2" (50% Leica L-Log→709 + 50% Kodak 2383, −0,7 stop, curva densa; pretos 0 a 2%, altas até ~0,92)
por prints. Rec.709 antigo: "Película" (Kodak 2383 a 50 a 65% + toe, ombro de luma, glow ~5%, grão leve). Vlog: padrão
+30%. Cada filme gerado tem alvo de cor próprio; a gradação da pós não pode estragar a cor do motor.
