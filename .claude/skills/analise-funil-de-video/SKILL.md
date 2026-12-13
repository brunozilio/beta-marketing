---
name: analise-funil-de-video
description: Analisa o funil de retenção de um vídeo de campanha comparando um período bom e um em queda, segmento a segmento de 5 em 5 segundos, aponta as zonas onde a saída cresceu e propõe uma correção de criativo por zona. Use quando a conversão de uma campanha de vídeo cair, quando perguntarem "por que as pessoas não chegam no botão", "onde o vídeo perde gente", "análise de retenção do VSL" ou antes de escalar uma campanha de vídeo de resultado marginal.
---

# Funil do vídeo

## Quando usar

- A conversão de uma campanha de vídeo caiu de uma semana para outra.
- O aumento de verba está parado esperando criativo melhor.
- É preciso entender por que as pessoas não chegam ao botão ou não clicam.
- Antes de escalar uma campanha de vídeo de resultado marginal.

## Passo a passo

1. **Acesso.** A ferramenta de análise do player precisa estar conectada (MCP ou API). Credencial só em variável de
   ambiente ou na configuração do MCP, nunca colada no chat. Confira o tipo de credencial que a ferramenta pede antes de testar, e faça uma chamada
   pequena primeiro.
2. **Dois períodos.** Um período saudável (conversão ou retenção mais alta) e um em queda. Cada um com mais de uns 50
   visitantes, senão não compare.
3. **Métricas por segmento**, para cada período: visitantes e únicos, taxa de play, retenção a cada 5 segundos, cliques no
   botão (se houver) e conclusão.
4. **Saída por segmento:** para cada intervalo de 5 segundos, quem chegou até ali e quem saiu entre ele e o anterior.
5. **Compare segmento a segmento** e marque as zonas em que a saída cresceu no período ruim. Exemplo: 0 a 15 s, 30% de
   saída no período bom contra 50% no ruim; zona problema: o gancho.
6. **Público.** Se a origem do tráfego mudou (público quente antes, frio agora), os períodos não são comparáveis um a um.
   Diga isso ou compare com um período bom mais recente.
7. **Relatório com tempos:**
   - zona 1 (0 a 15 s): saída de X% contra Y%; gancho provavelmente fraco;
   - zona 2 (20 a 35 s): saída de X%; é onde entra a explicação ou a proposta de valor;
   - fim: só X% chegam ao fim; o botão talvez apareça tarde.
8. **Correção por zona:**
   - saída forte de 0 a 15 s: gancho mais forte, impacto visual mais rápido, cortar a introdução lenta;
   - saída forte de 20 a 35 s: trazer prova (depoimento, resultado, número com origem) mais cedo, cortar enchimento;
   - pouca gente no fim: botão mais cedo ou mais visível.

## Cuidados

- Os intervalos da ferramenta são arredondados (mais ou menos 5 s). Aponte a zona, não o segundo exato; o momento exato do
  botão é do Diretor de Criativo (subagente `trafego-diretor-de-criativo`) e de quem monta o vídeo.
- Número não diz o porquê. Saída de 40% aos 10 s pode ser gancho fraco ou público errado: interprete com o Copywriter e o
  Diretor de Criativo (subagentes `trafego-copywriter` e `trafego-diretor-de-criativo`) e teste a correção.
- Pergunte em que segundo o botão aparece antes de culpar o vídeo pela falta de clique.
- Conclusão baixa não é sempre criativo fraco: vídeo longo tem conclusão menor. Compare com o próprio histórico.
- A análise do player é do vídeo inteiro, não por anúncio. Para comparar anúncios, use os dados da plataforma de anúncios.

## Pronto quando

O relatório aponta as zonas de saída com a comparação em porcentagem entre os períodos e traz uma correção de criativo
para cada zona.
