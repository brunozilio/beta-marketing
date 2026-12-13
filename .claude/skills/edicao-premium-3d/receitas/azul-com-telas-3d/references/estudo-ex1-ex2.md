# Estudo das referências · ex1 + ex2 (para a identidade dos shorts)

> **O que prevalece sobre este estudo** (regras finais em `receitas/azul-com-telas-3d/references/identidade-e-letreiros.md`):
> - O recorte da pessoa no canto (ex2) NÃO se usa: o cabelo nunca fica bom. No lugar, fundo expandido por IA + câmera virtual com "destaque".
> - A serifa itálica do ex1 virou Inter Black (port do lettering da skill `edit-falando`).
> - Sobre roupa onde o azul não lê, a chave é branca.
> - Na receita do fim deste arquivo, os itens 1 (tipografia) e 5 (recorte no canto) estão superados pelas regras acima.
>
> **Material do estudo** (pasta de ativos, não vem nesta skill): vídeos ex1 e ex2 em 720p (originais 1080×1920 30 fps),
> folhas de contato, quadros cheios, tiras quadro a quadro a 70% (`e1_01`, `e2_04` etc.), `p_ex1_lettering.jpg`,
> `p_ex1_inserts.jpg`, transcrição e cortes em JSON.

## Ritmo
- **ex1:** 4 cortes em 12,9 s (18,6/min), plano médio 2,6 s. São duas câmeras (frontal e 3/4) mais telas cheias de insert. O zoom muda entre planos: em 0,667 s ele abre o enquadramento.
- **ex2:** 5 cortes em 14,5 s (20,7/min), plano médio 2,4 s. A sequência é cabeça falante, tela azul, tela branca, recorte no canto, tela azul e de novo cabeça falante.
- Nos dois há algo novo na tela a cada ~0,3–0,6 s (palavra, ícone, card).

## ex1: lettering (o ponto mais forte)
- **Entrada palavra a palavra, sincronizada com a fala:**
  - "When" @0,30 s aparece em 0,300 e fica nítido em 0,400: 3–4 quadros, de desfocado e transparente a nítido, sem deslizar. Tiras `e1_01`, `e1_02`.
  - "27,000/-" aparece em 1,767 e está nítido em 1,833 (3 quadros); "per" em 2,30, "month" em 2,43.
- **Lock-up de 2 linhas:**
  - linha pequena de contexto em cima + palavra-chave GRANDE embaixo ("When I was / earning");
  - ou número na cor de destaque em cima + texto branco grande ("27,000/- / per month");
  - ou duas linhas, a segunda em destaque ("save as much / money as possible.").
  - Sempre na altura do peito (y ≈ 0,45–0,55), alinhado à esquerda ou centralizado.
- **Cores:**
  - texto branco #EAECEE com sombra escura difusa (sem caixa);
  - destaque ciano #64C8D9 com brilho leve.
- **Serifa itálica bold + caixa-alta grotesca** nos inserts: "*I had to* / REALLY DO THE", em cinza #585858 sobre o papel claro.

## ex1: inserts
- **Tela cheia de papel (corte seco):**
  - Papel cinza-claro com grade fina e sombra de janela suave na diagonal.
  - Objeto 3D no centro (moeda ciano #50ABC1, calculadora sobre círculo ciano) com sombra de contato.
  - A câmera desliza devagar (a moeda desce e vai para a esquerda em ~6 quadros) e entra uma faixa grossa cinza curva por baixo.
  - O texto cinza entra com desfoque em 3 quadros ("every" de 3,333 a 3,40). Tira `e1_03`.
- **Selos redondos sobre a cabeça falante (logos):**
  - Círculo com aro branco e sombra.
  - Entra com fade de 0 a 100%, sobe ~20 px, escala ~0,9→1 e desfoque, em ~6–7 quadros. Tira `e1_05`.
  - O segundo selo entra 0,33 s depois.
- **Cards de foto:**
  - Quadrado arredondado com borda branca, ou card escuro.
  - Sobe com fade de ~13 quadros (entrada mais lenta). O segundo card entra pela direita. Tira `e1_07`.

## ex2: cores e telas
- **Paleta:** azul royal #0855E0 (fundo), azul céu #13B1F5 (texto de destaque, com glow), branco #FDFDFD, cinza #505050 (texto sobre branco), vermelho-laranja #E8330A (VIRAL, com glow).
- **Palavra-chave com glow** sobre a cabeça falante:
  - "Best" grande no azul céu com bloom forte, palavras pequenas encaixadas ("ways" em cima, "to start" embaixo).
  - Entra em ~5 quadros com desfoque. Tira `e2_01`.
- **Tela azul:**
  - Corte seco para #0855E0 com sombra de persiana desfocada na diagonal.
  - A palavra branca pesada (Gilroy-like) cai do topo com motion blur vertical: ~10 quadros em ease-out, depois desliza devagar. Tem sombra de extrusão cinza.
  - A palavra pequena em itálico ("Better") entra com desfoque em 4 quadros. Tira `e2_04`.

## ex2: o recorte no canto
- A pessoa é recortada (rotoscopia) e colocada sobre fundo BRANCO, grande (~1,6x) e encostada no canto direito: rosto a ~75% da largura, cortada pela borda.
- **Entrada:** a tela branca anterior apaga para o branco e a pessoa aparece já recortada. Nos primeiros 2–3 quadros o fundo original ainda some.
- **Texto do lado oposto (esquerda), com sombra longa e suave na diagonal para baixo e para a direita:**
  - linha cinza fina ("Which can"), em que cada palavra desliza de um lado com motion blur, 4–5 quadros;
  - palavra-chave em azul bold ("BOOST", "CTR"), que entra da esquerda em ~4 quadros com sombra azul-clara;
  - lock-up "*on* / VIDEOS / *your*", com serifa itálica preta pequena e palavra azul bold no meio. As palavras entram uma a uma de lados alternados.
- **Duração:** ~3,4 s (6,77–10,2). Volta para uma tela azul. Tiras `e2_06`, `e2_07`, `e2_08`.

## ex2: fechamento
- "Trigger" (azul com glow) + "*the* / *algorithm*" em serifa itálica branca.
- "*potentially go*" em serifa itálica + "VIRAL" vermelho-laranja enorme com glow.

## Sincronia texto × fala
- **ex1:** a palavra aparece junto com a fala (0 a 1 quadro).
- **ex2:** antecipa 0,1–0,6 s nas telas cheias ("Writing" cai em 3,7 s e é falado em 4,24 s) e acompanha a fala na cabeça falante.

## RECEITA (identidade nova = ex1 + ex2 + fundamentos da edição premium)
1. **Tipografia:**
   - Inter Display (Inter variável, opsz 32), SemiBold nas linhas e Bold/Black nas palavras grandes, tracking −2 a −3%;
   - PT Serif Italic / Bold Italic para as palavras pequenas de ligação.
   - É diferente do edit premium da skill `edit-falando` (Inter Tight + Instrument Serif dourada).
2. **Cores:** branco #F5F7FA, azul céu #14AEF5 (destaque com glow), azul royal #0855E0 (telas), cinza #4E535B (texto no branco). Vermelho #E8330A só para perigo/alerta, uma vez por vídeo no máximo.
3. **Lettering na cabeça falante:**
   - palavra a palavra no tempo da fala, 3–4 quadros de desfoque a nítido;
   - lock-up linha pequena + palavra grande; termo-chave e números em azul céu com glow leve;
   - sombra escura difusa, sem caixa; dentro da safe zone do Reels.
4. **Glow keyword:** 1–2 por vídeo, a palavra-tese gigante em azul com bloom e palavras em serifa itálica encaixadas.
5. **Recorte no canto (fundo branco):** 1 por vídeo, ~3 s. Pessoa recortada pelo roto (SAM 2.1) grande no canto, texto do outro lado entrando de lado com motion blur e sombra longa.
6. **Tela azul:** palavra branca pesada cai com motion blur sobre azul royal com sombra de persiana. 1–2 por vídeo, 1–1,6 s.
7. **Tela de papel:** papel claro com grade e luz de janela, objeto 3D azul (Muse Images) e texto cinza + azul.
8. **Selos e cards:** pulam sobre a cabeça falante (fade, sobe 20 px, desfoque, 6 quadros) nas listas.
9. **B-roll de stock** (Pexels/Pixabay, licença livre) nos momentos que exemplificam. Tela cheia 9:16 ou card, cor puxada para o azul da identidade.
10. **Fundamentos da edição premium:**
    - câmera virtual com punch-in alternado em cada jump cut, deriva lenta e motion blur nos movimentos;
    - SFX por evento (whoosh nas telas, pop nos selos, clique leve nas palavras);
    - trilha do Epidemic com ducking; master −14 LUFS.
