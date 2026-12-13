# Estilo e regras (o QUE fazer)

A régua visual é o `scenes.js` do protótipo v3 `C005`, padrão para todos os vídeos. O exemplo mais completo é o `C017A`.
Os dois ficam nos projetos de exemplo (pasta de ativos). Leia os dois antes do primeiro storyboard.

## A ideia
Toda palavra tem que ser VISUAL, com um elemento de motion graphics: um showreel de motion designer, sem economia. Mas é
**cinema com objetos reais**, não página web.

- **Toda palavra falada aparece** no instante exato da fala, via `Phrase` palavra a palavra.
  - Palavra mostrada de outro jeito (gigante, dentro de UI, numa contagem) leva `cover(i)`.
  - `node run.mjs <ID> cues` tem que dar `palavras sem visual: []`.
- **Cada frase/ideia ganha um "mundo" próprio** ligado ao SIGNIFICADO. Exemplos aprovados:
  - lâminas de vidro empilhando = "cada correção virou regra";
  - íris de lente que caça foco e trava em "técnico";
  - odômetro que trava em "10 anos";
  - bússola em "direção/direcionamento";
  - teclas J-K-L de vidro em "linguagem";
  - ampulheta em "tempo";
  - película 3D com quadros reais em "esse vídeo";
  - parede de vídeos do canal;
  - terminal do Claude Code em vidro;
  - "texto" gigante passando ATRÁS da cabeça quando ele diz "texto passando por trás da cabeça";
  - LOG→cor quando diz "cor bem feita";
  - legenda que voa letra a letra quando diz "legenda".
- **Demonstre literalmente** quando a fala descreve uma técnica de edição.
- **Variedade:** nunca o mesmo truque duas vezes seguidas.
- **Elementos do próprio produto/assunto:** UI do produto, timeline, forma de onda, símbolo/logo oficiais, vídeos reais do canal. Nada de ícone genérico (claquete, tesoura, check de app).

## Nada de cara de HTML
Cards e painéis de vidro chapados, chips/pílulas de UI, mono pequeno, tudo colado na tela, sem profundidade nem luz: isso lê
como página web. O padrão tem:
1. **Câmera 3D de verdade** (`p3d: 1`): push, órbita, rack focus, whip. A profundidade vem do foco e da paralaxe dos objetos.
2. **Luz motivada:** quarto em 3 luzes (`receitas/showreel-toda-palavra-visual/references/placas-e-luz.md`), trocada no ritmo da história. Não deixe o vídeo inteiro numa luz só.
3. **Heróis 3D do Blender** (vidro/cromo), entre a pessoa e o quarto (`L.behind`, z −200…−1500), ACIMA do cabelo.
4. **Menos UI:** no máximo 2 momentos de interface por vídeo, com profundidade (z ≠ 0, paralaxe, DOF), texto grande, sem chips minúsculos.
5. **Transições com a câmera:** whip com motion blur (`fast`), dolly através do foco, troca de luz, **lens flare**. O flare é preferido ao swipe lateral. Flash só leve (≤ 0,16).

## Composição na tela 1080×1920
- **Rosto:** ocupa ~y 830–1600; o topo do cabelo fica em ~600, mas use sempre `hair3(t)`/`hairY(t)`, que segue a câmera.
- **Nada na frente do rosto/boca**, da testa ao queixo. Nem texto, nem objeto, nem UI.
- **Legendas:** faixa y 230–420, lockup de no máximo 2 linhas, largura ≤ 940.
- **Heróis/objetos:** entre a legenda e o cabelo. Podem passar ATRÁS da cabeça (com recorte), nunca na frente da testa.
- **Folga do cabelo ("coroa"):** nunca objeto apoiado ou encostado no topo da cabeça. Deixe ≥ 30 px entre a base do herói e o cabelo no pior quadro do intervalo.
  - Se não couber, **diminua o herói** ou suba a legenda (até y 235).
  - Só encoste de propósito quando a fala pedir (ex.: "esse kit **acopla** tudo", em que o símbolo encaixa atrás do cabelo; suba só se a pessoa pedir).
- **Legenda nunca sobre o herói:** confira nas chegadas, quando o herói vem da profundidade e passa pela faixa da legenda.
- **Safe zone do Reels:** abaixo de y 1110, nada à direita de x 887; base y 1500.
- **Palavra gigante atrás da cabeça:** `giantY(t0, t1, cap*escala, 0.24)` deixa só a base escondida pelo cabelo. Ajuste a largura com `scale = min(1, 940/width)`.
- **Glow/halo nunca atrás da cabeça**, porque marca o contorno do recorte. Glow vai acima do cabelo.
- **`darkBg`** no máximo ~0,78.

## Tipografia (estilos `ST` do `kit.js`)
| Estilo | Uso |
|---|---|
| `cap` / `capL` | Geist 400: legenda base |
| `head` | Geist 300 grande |
| `serif` / `capB` / `headX` | Gambetta itálico com degradê branco→gelo: destaque, palavra-chave |
| `giant` | Newsreader itálico branco→gelo: palavra gigante atrás da cabeça |
| `mono` | só dentro de terminal/UI |

- Termo-chave da frase em `serif`/`headX`. Pode virar o herói 3D.
- **Nunca** letra grossa condensada (Bebas, Clash pesada) em palavra gigante: não é premium.
- **Nunca** sans bold como destaque.
- Uma legenda nunca encosta na próxima no mesmo lugar: `out: before(i)` (some 0,19 s antes da próxima palavra), `odur` 0,13.

## Marca (para outra marca, ver `receitas/showreel-toda-palavra-visual/references/marca.md`)
- Símbolo e logo SEMPRE oficiais (`loadBrand()`, `BRAND.logo`, `Symbol`; no Blender, `simbolo_vidro()`). Nunca recriar.
- **Símbolo 3D:** as 6 pílulas de vidro SEPARADAS com núcleo azul, sempre girando em 3D.
  - Nunca o cubo de vidro com o símbolo dentro: polui, junta tudo numa peça e não é igual ao do site.
- **Paleta:** navy #050915, azul #1A4BFF→#5C8DFF, gelo #8FB0FF, branco. Vermelho (#FF3B4E) só para "problema/erro".
- **Logo oficial no fim, legível.** Se a fala termina colada no fim (ex.: C006), o logo dura ~0,15 s: avise a pessoa e deixe ela decidir.

## Final (CTA)
- **ANÚNCIO** ("clica aqui embaixo"): botão de vidro em cápsula com seta (Blender `cta_botao.py`), cursor clicando, setas laterais descendo, logo oficial com risco de luz.
- **FEED** ("comenta KIT que eu te mando"):
  - painel de comentários estilo rede social, **sem logo do Instagram**;
  - "kit" digitado letra a letra e publicado;
  - "kit" gigante em destaque;
  - logo oficial;
  - painel acima da testa, sem cobri-la.

## Edição "ruim de propósito": NÃO
Quando a fala pede mostrar "qualidade péssima", nunca use fontes feias, Arial com contorno ou emoji: parece que a edição é
ruim. Mostre o "ruim" com o BRUTO em LOG por pouco tempo (só no começo e numa volta) e volte para o premium. A edição é
premium desde o primeiro quadro.

## Voz "afinando"
Quando ele repete uma frase como piada ("Edição de vídeo com o Claude" ×3), a voz sobe de tom a cada repetição. Faça com
`PITCH="0.0:1.35:1.12,1.35:2.6:1.35,2.6:4.1:1.7"` no mix. O visual acompanha: cada repetição sobe, cresce e treme mais.

## Variedade de recursos já usados (para não repetir dentro do vídeo)
- lockup que cresce;
- coro de ecos em profundidade;
- corte seco com punch;
- cor escorrendo;
- flare que leva o LOG embora;
- íris;
- quadros do canal saindo de uma abertura;
- mergulho com rack focus;
- odômetro;
- antecipação escura → drop azul;
- terminal em vidro;
- tira de quadros em arco atrás da cabeça;
- texto gigante atrás da cabeça;
- wipe LOG→cor;
- legenda voando letra a letra;
- lâmina de vidro que refrata e deixa a cor;
- botão de vidro + cursor.
