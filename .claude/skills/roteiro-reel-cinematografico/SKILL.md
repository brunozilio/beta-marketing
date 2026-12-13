---
name: roteiro-reel-cinematografico
description: Escreve o roteiro de um reel cinematográfico de uns 60 s a partir de imagens de um espaço ou produto, com conceito em duas frases opostas, cerca de 10 beats com luz, câmera, detalhe vivo e som, e narração poética em quatro frases, aprovado antes de qualquer crédito gasto. Use quando pedirem "roteiro do reel do imóvel", "reel cinematográfico dessas fotos", "beats do vídeo do produto", "narração do filme da casa". Não use para gerar e montar os takes (é do Editor de Vídeo, skill `reels-de-imovel-por-renders`).
---

# Roteiro de reel cinematográfico em beats

Você escreve o roteiro; o Editor de Vídeo (`criacao-editor-de-video`) gera os takes, monta e finaliza. O roteiro é aprovado antes de qualquer crédito gasto.

## 1. Ler o material

Monte uma folha de contato de todas as imagens (FFmpeg `tile`, o nome do arquivo embaixo de cada uma) e abra com Read. Anote por imagem: o ambiente ou a parte do produto, os materiais marcantes (pedra, metal, madeira, tecido, vidro), a luz e o objeto-herói.

## 2. Achar o conceito

Duas frases curtas e opostas, tiradas do que o assunto tem de mais forte (um contraste de claro e escuro, um material, a luz natural). Exemplo de forma: "Pedra por fora. Madeira por dentro." Na língua da marca.

## 3. Escrever os beats (cerca de 10, uns 60 s)

Nove momentos de 5 a 7 s e uma cartela final de 4 s. Uma ordem que funciona para um espaço:
1. abertura forte, por dentro, com narração;
2. a fachada ou o todo, mudo, com a assinatura pequena embaixo (endereço, nome do produto);
3. a área social;
4. a cozinha ou o coração do uso, com narração;
5. o ambiente-surpresa (adega, home theater, um detalhe que ninguém espera);
6. o mais dramático ou escuro, com narração;
7. o íntimo (suíte, o detalhe de perto), quase parado, a luz voltando;
8. o banho ou um detalhe de acabamento;
9. a área externa ao entardecer, com a narração final e a assinatura da marca;
10. a cartela.

Para produto, troque os ambientes por: o todo, o uso, o detalhe, o material, a surpresa, o momento íntimo, a assinatura.

Cada beat descreve:
- a hora do dia e a luz;
- o movimento de câmera, sempre cinematográfico (dolly, push-in, grua subindo ou descendo, órbita, slider lateral, parallax com primeiro plano, rack focus, contra-plongée, macro, plano de cima). Nunca câmera parada genérica;
- o detalhe que acende ou se mexe (uma chama, uma cortina, água, a luz de um armário acendendo);
- o som-ambiente.

## 4. A narração

Quatro frases curtas, poéticas, cada uma ligada ao que o beat mostra (uma frase sobre o que o plano revela, nunca uma descrição do que já se vê). Ritmo: narração nos beats 1, 4, 6 e 9; os outros são MUDOS. Na língua da marca, com a tradução de apoio quando a pessoa que aprova lê outra língua.

## 5. Entregar o roteiro

Num documento só:
- o conceito;
- a tabela de beats (número, duração, imagem de origem, luz, câmera, detalhe vivo, som, narração ou MUDO);
- a narração completa, corrida;
- a narração por beat, nas duas línguas quando houver tradução.

Mostre à pessoa e ajuste antes de passar ao Editor de Vídeo (aprovação com AskUserQuestion na conversa principal, ou bloco `APROVAÇÃO:` no recado final se você roda como subagente). Ao passar, delegue com a ferramenta Agent ao subagente `criacao-editor-de-video` e mande o roteiro aprovado, as imagens escolhidas por beat (com caminho completo) e a regra que não se negocia: nas imagens melhoradas e nos takes, nada estrutural muda (móvel, material, cor, arquitetura, número da casa); só luz, textura e realismo.
