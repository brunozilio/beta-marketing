# Demo v6, parte B: notas de referência

Comp principal **PART_B** em `part.ecproj`: 1920x1080, 60 fps, 8.60 s (516 quadros), sem áudio.
Tempo local = timeline − 9.60.
Custo medido de um quadro cheio: 0.8–13 s, conforme a cena (motion blur 32 amostras + DOF + vidro fosco).

## Arquivos
- `gerar.jsx`: as 3 cenas e a montagem do PART_B. `part_lib.jsx`: cópia do lib da part-a (rig de câmera, digitação, cursor, sequências Blender com time remap) com três acréscimos: tremor de impacto na câmera (`shake`), `opk` nos vidros de primeiro plano (somem quando a câmera passa perto) e `pillTyped()` (várias pílulas de vidro por comp, cada uma com âncora 3D, texto digitado e cursor).
- Usa sem alterar `receitas/kinetic-preto-e-dourado/engine/lib.jsx` + `receitas/kinetic-preto-e-dourado/engine/lib_v3b.jsx` + `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/layout.jsx`.
- `run.sh` gera `part.ecproj` (+ `gerar.log` com o QC de margem/sobreposição). `qc.sh` renderiza os quadros de QC (`--max-side 960`) em `qc/` e monta `contact.jpg`.

## Cenas (precomps com a duração da parte, cortadas por in/out no PART_B)
| t local | comp | tema | o que acontece |
|---|---|---|---|
| 0.00–3.16 | B1_AGENTE | claro | SF_05. Entra saindo do whip da part-a. O cursor dourado digita "É um" (câmera colada). Em 0.42 "agente" sobe com mola, o orb 3D (sequência Blender `orb`, girando e desacelerando) pousa vindo do fundo, com tremor de câmera e onda de choque dourada que assenta como órbita. Rack focus para o orb e volta. "É um" é apagado (backspace) e o cursor digita "motion design". Dolly-out com órbita. "totalmente" é digitado, apagado de uma vez (backspace segurado, com fantasmas das letras) e redigitado como "automático." (segundo pulso dourado). A câmera recua até o enquadramento do SF_05 e sai num whip para a direita. |
| 3.16–5.84 | B2_MINUTOS | escuro | SF_06. Câmera colada no lockup: o cursor digita "Ele cria animações". "como" e "esta" entram palavra a palavra (Newsreader). Em 4.90–5.30 a câmera recua e orbita, e o cronômetro chega com mola pesada vindo da direita/fundo no "em" (4.98). "minutos" sobe com mola e tremor em 5.18. O contador corre de 00:00 a 04:12 (5.18–5.58), DENTRO do mostrador (82 px, 222 px de largura numa janela de 397 px). O ponteiro de luz dourado acelera, há um pulso dourado no mostrador e o light sweep atravessa o aro. Whip de saída. |
| 5.84–8.60 | B3_RECURSOS | escuro | Sem style frame próprio, feito com o mesmo kit. Três ícones de vidro cromado (`chip_0/1/2`, dessaturados com toque quente). Cada um tem uma pílula de vidro visionOS embaixo, onde o rótulo é digitado com cursor branco. "motion blur" chega de lado com rastro real de motion blur; "narração" sobe e pulsa como voz; "efeitos sonoros" estoura do fundo e, no "sonoros", solta ondas de som douradas. A câmera vai de um ícone ao outro (truck + órbita), recua para mostrar os três e sai num whip para a part-c. |

DOF e motion blur (shutter 270°, chave ligada nas camadas das precomps e no PART_B) em todas as cenas, com vidro desfocado no primeiro plano e no fundo. O QC automático (margem ≥120 px, zero sobreposição de textos) dá ok nas 3 cenas.

## Eventos SFX (t_local | tipo | descrição)
Principais (~1/s, os que importam):
```
0.00 | whoosh_soft | chegada saindo do whip da part-a (câmera desacelera 0.00–0.30)
0.14 | key         | "É um" digitado (0.14, 0.24–0.32)
0.42 | boom        | "agente" sobe com mola + orb 3D pousa + tremor de câmera
0.50 | shimmer     | onda de choque dourada abre em volta do orb
0.60 | backspace   | apaga "É um": 0.60, 0.64, 0.68, 0.72, 0.76
0.80 | whoosh_soft | dolly-out com órbita (0.40–0.80)
0.94 | key         | "motion design" digitado (rajada 0.94–1.43)
1.76 | key         | "totalmente" digitado (rajada 1.76–2.10)
2.22 | backspace   | backspace segurado apaga "totalmente" (10 letras, 2.22–2.40)
2.44 | key         | "automático." digitado (rajada 2.44–2.78)
2.44 | shimmer     | segundo pulso dourado no orb
2.50 | whoosh_soft | câmera recua para o enquadramento final (2.44–2.92)
3.00 | whoosh      | whip para a direita (pico em 3.16)
3.16 | sub         | CORTE SECO claro→escuro
3.22 | key         | "Ele cria animações" digitado (Ele 3.22 · cria 3.44 · animações 3.72)
4.34 | swish       | "como" entra (+ punch-in leve da câmera)
4.66 | swish       | "esta" entra
4.90 | whoosh      | câmera recua e orbita, revelando o cronômetro (4.90–5.30)
4.98 | glass       | cronômetro chega com mola pesada ("em")
5.18 | hit         | "minutos" sobe com mola + tremor de câmera
5.18 | data        | contador rola 00:00→04:12 (5.18–5.58), ponteiro dourado acelera
5.58 | chime       | contador trava em 04:12 + pulso dourado no mostrador
5.70 | whoosh      | whip para a direita (pico em 5.84)
5.84 | sub         | CORTE SECO (escuro→escuro, carregado pelo whip)
6.02 | swish       | ícone "motion blur" entra de lado com rastro (tremor em 6.14)
6.02 | key         | "motion blur" digitado na pílula (motion 6.02 · blur 6.40)
6.66 | whoosh_soft | truck da câmera para o 2º ícone (6.66–6.94)
6.92 | pop         | ícone "narração" sobe + pílula de vidro; "narração" digitado
7.50 | whoosh_soft | truck para o 3º ícone (7.50–7.78)
7.76 | pop         | ícone "efeitos sonoros" estoura do fundo + pílula; "efeitos" digitado
8.14 | sub         | "sonoros": ondas de som douradas + tremor (key em " sonoros")
8.12 | whoosh_soft | câmera recua e mostra os três ícones (8.12–8.40)
8.44 | whoosh      | whip de saída para a part-c (pico em 8.60)
```
Teclas individuais, se quiser um clique por letra (cada letra a 0.032–0.04 s a partir do início da palavra):
- 0.14 É · 0.24 um · 0.94 motion · 1.26 design · 1.76 totalmente · 2.44 automático.
- 3.22 Ele · 3.44 cria · 3.72 animações · 6.02 motion · 6.40 blur · 6.92 narração · 7.76 efeitos · 8.14 sonoros
- Glass sutil quando cada pílula nasce: 6.00, 6.90, 7.74. Light sweep (shimmer leve, opcional): ícones em 6.27, 7.17 e 8.01; cronômetro em 5.28.

## Armadilhas
- Toda palavra posicionada com `place()` (sem ele o x sai NaN) e toda linha longa com o `maxW` do style frame (sem ele
  passa da margem direita).
- Descendente de uma linha contra acento da linha de baixo (g × á) sobrepõe: abra o espaço entre as linhas.
- Vidros de primeiro plano: a deriva começa no início da cena (nunca em t = 0), ficam em z −450 a −500 e `opk` os
  esconde nos push-ins; senão viram manchas cinza enormes em cima do assunto. Vidro desfocado no canto não pode clarear
  letra.
- Objeto grande (cronômetro) não encosta na borda na pose de repouso.
- Contador trava no valor final antes do repouso: rolando parado, o motion blur mistura dois dígitos.
- Fantasmas do backspace sutis.

## Observações
- B2→B3 é escuro→escuro. O B3 não tem style frame, e os ícones de vidro (renderizados sobre preto) só funcionam no escuro. O corte fica escondido no whip. A part-c abre no claro (SF_07), então a alternância volta na emenda B→C.
- Palavras que não vão para a tela (de propósito, sem repetir legenda): "de" (agente de motion design) e "com" (5.88, cai na chegada do whip do B3). "totalmente" aparece e é apagado (backspace) para dar lugar a "automático.", que fecha no lockup do SF_05.
- O cronômetro nasce no "em" (4.98), 0.2 s antes de "minutos". O contador só anda no "minutos".
- Em 0.00–0.10 e 5.84–6.00 o quadro fica quase vazio (chegada de whip). É intencional: emenda com o blur do corte.
- As pílulas e os textos delas são camadas 2D (o vidro fosco é uma camada de ajuste com máscara). Elas seguem a câmera por um null que acompanha um âncora 3D via `toComp`, como na part-a.
