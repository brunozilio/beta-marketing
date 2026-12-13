# Brief filme-de-lancamento (preencha antes de gerar qualquer coisa)

**Produto / o que anuncia:**
**Formato:** 1:1 1080x1080 (padrão) | 9:16 1080x1920 | 16:9      **Duração alvo:** 45-55 s
**Idioma da voz e do texto:** pt-BR
**Assinatura final:** NOME DO PRODUTO (logo bold) + "já disponível no" + endereço datilografado (ex.: `<site do cliente>`)
**Motor de imagem:** MAGI-2 (padrão; 106 cr/s) | outro: ____
**Orçamento de geração:** ~18-22 planos × 4-6 s ≈ 9-12 mil créditos

## Roteiro (manifesto de 100-130 palavras, 12 falas curtas)
Estrutura que foi aprovada: **problema → virada irônica → "Até agora." → REVELAÇÃO → specs → comparação de preço → "Imagine…" → assinatura**.
Cada frase tem UMA palavra-chave em bold. Números por extenso no texto da voz ("mil e oitenta pê"), em algarismo na tela.

| # | fala (como a voz lê) | na tela (palavra-chave em **bold**) | imagem |
|---|---|---|---|
| p00 | | | |
| p01 | | | |
| … | | | |
| p11 | NOME. Já disponível na plataforma. | logo + url datilografada | fundo céu/nuvens |

## Specs a citar (confira no catálogo / na doc do fornecedor; nada inventado)
- duração máx., resolução, som nativo, nº de referências (imagem/vídeo/áudio), primeiro/último quadro, proporções
- comparação de preço: créditos/s do produto × concorrente (catálogo de preços no repositório do produto, `src/lib/pricing/catalog.ts` na branch producao)

## Atos e cor
1. Problema: P&B de arquivo, cortes muito rápidos (~200/min), flashes creme
2. Virada: cor moderna fria
3. Revelação: silêncio → riser → flash → letra gigante (único momento)
4. Specs: um plano por spec, rajadas com moldura de cantos, janela de proporção, first+last frame
5. Promessa: planos longos (1,5-2,7 s), pessoas, calor; "drop" do acorde grave no plano de público sem texto
6. Assinatura: logo + url até o último quadro
