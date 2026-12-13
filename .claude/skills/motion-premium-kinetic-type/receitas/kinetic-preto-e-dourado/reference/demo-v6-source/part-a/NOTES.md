# Demo v6, parte A: notas de referência

Comp principal **PART_A** em `part.ecproj`: 1920x1080, 60 fps, 9.60 s (576 quadros), sem áudio.
Tempo local = timeline − 0.00 (a part-a começa em 0, então os tempos daqui valem também na timeline).
Render de quadro cheio custa ~1 a 3 s, então 60 fps é viável.

## Arquivos
- `gerar.jsx`: as 4 cenas e a montagem do PART_A. `part_lib.jsx`: rig de câmera, digitação, cursor, sequências Blender com time remap, pílula que segue a câmera.
- Usa sem alterar `receitas/kinetic-preto-e-dourado/engine/lib.jsx` + `receitas/kinetic-preto-e-dourado/engine/lib_v3b.jsx` + `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/layout.jsx` (type/lit/ink, glassPill, stageLight/Dark, dust, finish, qc).
- `run.sh` gera `part.ecproj` (+ `gerar.log` com o QC de margem/sobreposição). `prep.py` gera `work/_prep.jsx` (caixas de alfa das sequências, AVAIL, WORDS).
- `qc.sh` renderiza os quadros de QC (`--max-side 960`) em `qc/` e monta `contact.jpg` com `receitas/kinetic-preto-e-dourado/templates/contact.py`.

## Cenas (precomps com a duração da parte, cortadas por in/out no PART_A)
| t local | comp | tema | o que acontece |
|---|---|---|---|
| 0.00–2.70 | A1_HOOK | claro | SF_01. Cursor dourado pisca sozinho e digita "Você sabia que" (Newsreader). Enter, depois "este vídeo" (Host Grotesk 800) + "foi feito" (Newsreader), cada palavra na sua fala. A câmera abre colada (dolly 1000→1600, órbita −14°→−2°) e termina num whip para a direita. |
| 2.70–5.08 | A2_LOGOS | escuro | SF_02B. O kicker continua a frase: "feito" já está na tela no corte, depois "inteiro" (2.72) e "pelo" (3.18) com o cursor. A sequência Blender `logo_claude` monta em 3.36 e "Claude" sobe com mola em 3.42; "e" em 3.92; `logo_grok` + "GrokBOT" em 4.32. Câmera colada no kicker, punch-in no Claude, pan para o GrokBOT, recuo para o lockup e push-in rápido através dele. Light sweep nos dois logos. |
| 5.08–7.87 | A3_COMPUTADOR | claro | SF_03B. O cursor digita "Nenhum editor." (câmera bem perto), Enter, "Nem mesmo um", Enter, "computador" (6.68–7.04). Backspace de "tador" em 7.30–7.58: as letras apagadas viram fantasmas que sobem e desfocam. O iPhone (sequência Blender girando) entra pela direita com mola pesada em 7.30, com um rack focus leve. Whip para a direita. |
| 7.87–9.60 | A4_CELULAR | escuro | SF_04B. "Pelo" (7.92) e "celular," (8.04) entram com desfoque; o iPhone de frente (sequência 30→60). A pílula de vidro visionOS nasce com mola em 8.66, e "você manda ele fazer." é digitado nela com cursor branco (8.70–9.47). O botão dourado afunda 6% em 9.46 (enviar) com pulso de brilho. Push na pílula e whip de saída 9.44–9.60, para a part-b entrar saindo de um whip. |

Os cortes claro↔escuro caem no pico de cada chicote de câmera (2.70, 5.08, 7.87) e o motion blur (shutter 270°) esconde a emenda. DOF e motion blur estão ligados em todas as cenas, com vidro desfocado no primeiro plano.

## Eventos SFX (t_local | tipo | descrição)
Principais (~2/s, os que importam):
```
0.80 | key         | começa a digitação "Você sabia que" (rajada 0.80–1.70)
1.80 | enter       | cursor desce para a linha 2 e digita "este" (rajada "este vídeo foi feito" 1.80–2.60)
2.54 | whoosh      | whip de câmera para a direita (pico em 2.68)
2.70 | sub         | CORTE SECO claro→escuro, câmera chega desacelerando do whip
2.72 | key         | "inteiro" / 3.18 "pelo" digitados no kicker (rajadas curtas)
3.36 | glass       | logo Claude 3D monta (sequência Blender)
3.42 | swish       | "Claude" sobe com mola + punch-in da câmera (3.42–3.72)
3.92 | pop         | "e" (Newsreader), leve
4.30 | glass       | logo GrokBOT 3D monta
4.32 | swish       | "GrokBOT" com mola + pan da câmera para ele (4.22–4.56)
4.56 | whoosh_soft | câmera recua e enquadra o lockup inteiro
4.74 | chime       | light sweep atravessa o logo GrokBOT (o do Claude passa em 3.84)
4.95 | whoosh      | push-in rápido através do lockup (pico em 5.06)
5.08 | sub         | CORTE SECO escuro→claro
5.16 | key         | "Nenhum editor." digitado (rajada 5.16–5.65)
5.95 | whoosh_soft | dolly-out (5.95–6.20)
6.08 | enter       | linha 2 "Nem mesmo um" (rajada 6.08–6.55)
6.68 | enter       | linha 3, "computador" digitado rápido (6.68–7.04)
7.30 | backspace   | apaga "tador": 7.30, 7.37, 7.44, 7.51, 7.58
7.30 | whoosh_soft | iPhone 3D entra pela direita
7.64 | haptic      | iPhone assenta (overshoot da mola)
7.72 | whoosh      | whip para a direita (pico em 7.83)
7.87 | sub         | CORTE SECO claro→escuro
7.92 | swish       | "Pelo celular," entra (Pelo 7.92 · celular 8.04)
8.66 | glass       | pílula de vidro nasce com mola
8.70 | key         | "você manda ele fazer." digitado na pílula (rajada 8.70–9.47)
9.44 | whoosh      | whip de saída para a part-b (pico em 9.56–9.60)
9.46 | tap         | botão dourado de enviar afunda e volta (+ haptic)
```
Teclas individuais, se quiser um clique por letra (cada letra a 0.035–0.045 s):
- 0.80 Você · 1.22 sabia · 1.56 que · 1.80 este · 2.00 vídeo · 2.28 foi · 2.46 feito
- 2.72 inteiro · 3.18 pelo · 5.16 Nenhum · 5.40 editor. · 6.08 Nem · 6.22 mesmo · 6.48 um · 6.68 computador
- 8.70 você · 8.90 manda · 9.12 ele · 9.26 fazer.

## Armadilhas do rig (valem para toda parte)
- A câmera nasce orientada para o ponto de interesse padrão (centro da comp); parentada ao pivô, ela inclina ~31° e
  tudo sai deslocado para cima e para a esquerda. Zere `orientation` e `pointOfInterest` depois do parent.
- O `layer.parent` compensa também a escala (o rig nasce a 86% e os filhos ficam a 116%): use `adopt()`, que restaura
  posição e escala.
- Vidro de primeiro plano nunca em cima de palavra ou botão.
- Motion blur ligado também nas camadas das precomps e na comp principal, não só dentro das cenas.
- Fantasmas do backspace com pouca deriva lateral, para não escorregarem para baixo de outro objeto.
- O QC automático de margem >= 120 px e de sobreposição de textos (`qc()`/`qcObj()` na pose de repouso de cada cena)
  precisa dar ok em todas as cenas; a folha de contato inclui o meio dos movimentos e os picos de whip.

## Observações
- O iPhone entra em 7.30 (no backspace de "computador"), antes da palavra "celular" (8.04). É a composição do style frame SF_03B, onde o celular "toma o lugar" do computador; o texto continua obedecendo a regra de só aparecer quando é dito.
- O kicker "feito inteiro pelo" repete "feito" da cena clara, de propósito: é a frase que evolui atravessando o corte.
- Nos whips o texto fica ilegível por 2–3 quadros. É intencional (o corte se esconde no blur).
- Durante os movimentos grandes, o iPhone pode sangrar pela borda do quadro; nas poses de repouso ele fica dentro.
- A pílula e o texto dela são camadas 2D (o vidro fosco precisa de uma camada de ajuste com máscara). Elas acompanham a câmera por um null 2D que segue um âncora 3D via `toComp`, com escala pela profundidade.
