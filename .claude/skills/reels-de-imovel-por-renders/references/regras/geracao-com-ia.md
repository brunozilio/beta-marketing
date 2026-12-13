# Regras: geração com IA (R125 a R135)

Fazem parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). O método completo de
filme e cena gerada está em `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia.md`.

---

**R125. Material real primeiro; cena gerada só com pedido e ok.**
Bruto, fotos do cliente, gravação de tela, B-roll livre (Pexels, Mixkit, Wikimedia) e motion feito aqui vêm antes de
qualquer geração. Nos vídeos dos clientes da agência o padrão é sem cena gerada por IA; gera-se só quando o pedido traz
isso ou a pessoa aprova por escrito. Elemento premium (herói 3D de vidro, palco de luz) se gera ou se
modela antes do render, nunca se imita em CSS.

**R126. Geração paga: só pela ferramenta de geração da casa, cotada, com ok e teto.**
Geração de imagem e vídeo só pela ferramenta de geração conectada por MCP (o estúdio de geração da casa; Higgsfield nunca). Sem ela
conectada, dizer isso e pedir à pessoa. Cotar antes pela própria ferramenta, dizer o custo em uma frase e esperar o ok da
pessoa por escrito; teto de 10.000 créditos por tarefa, com o gasto anotado no registro do pedido. Uma chave de
idempotência por tentativa; geração que demora não se reenvia (acompanhar pelo id); no máximo 2 tentativas; pedido de
vídeo não se cancela, então teste é só o que foi pedido. Crédito, preço ou contador nunca na tela.

**R127. Rascunho barato primeiro, alta só com o sim.**
Gerar a versão de rascunho (480p) e mostrar o arquivo antes de pedir a aprovação da alta; a cotação da alta pode passar da
estimativa. Rascunho tem prazo de validade: decidir antes que vença.

**R128. Alteração numa cena gerada é cena regerada, nunca remendo.**
Correção pedida pelo cliente numa cena gerada é take novo do zero, com as referências já aprovadas; nada de modo edit sobre o
take pronto, troca de rosto, recorte, máscara ou zoom para esconder defeito. Erro de take se regenera. Imagem também se
regera do zero em vez de encadear edições (a textura degrada).

**R129. Cena é filme, não frame.**
Toda cena gerada tem câmera com intenção e ação: decupagem em planos com corte seco (insert, close, médio, reação), algo
sempre vivo, uma ação contínua por take e a mesma gente do começo ao fim; nunca abrir no enquadramento exato da referência
nem "animar a foto". Plano de 8 s contínuo e parado reprova (falta dinamismo de câmera). Preferir uma geração longa
com vários planos a takes separados (o objeto muda entre takes).

**R130. Referência manda mais que texto.**
Toda imagem anexada aparece em cena e o que falta é inventado: anexar só o que deve aparecer, com folha própria para o
objeto-chave; não escrever a marca do produto no prompt (o modelo troca pelo famoso): descrever e negar o vizinho. Prompt
validado vai verbatim, inteiro, com a grafia de quem validou, sem cláusula defensiva a mais. Qualquer mudança reescreve o
prompt inteiro num bloco copiável, com os anexos listados antes.

**R131. Fiel ao real do cliente; realismo sempre.**
Casa, obra, produto e pessoa do cliente vêm da foto real (ou de geração que preserva o desenho dela); produto redesenhado
reprova mesmo bonito; mapa ou peça com texto do cliente se recolore por código, nunca se recria por IA. Render nunca entra
cru: vira foto antes. Texto dentro de imagem gerada sai rabisco (mostrar 2 a 5 quadros ou recortar fora); destruição rápida
fica falsa (preferir ação física simples). Rosto real em capa: quadro real + design local; IA nunca redesenha rosto.

**R132. Conferir todo take antes de mostrar.**
Contar as pessoas em todos os planos; achar cortes inventados (detecção de cena); olhar o primeiro e o último quadro de cada
plano; ouvir o espectro (o motor põe pad musical mesmo com "NO MUSIC"); conferir geografia, luz e hora do dia, objetos e
continuidade, letreiros. "Falso", "estático" e "longo" viram número (diferença média entre quadros) antes de virar opinião.
Comparar com a peça de referência do pedido, não só caçar defeito técnico.

**R133. Imagens e assets: Muse primeiro.**
Assets de imagem (capas, stickers, objetos 3D, texturas, recortes de papel, placas de fundo) pelo Meta Muse Images 1.0 na
ferramenta de geração (~10 créditos em 2K); GPT Image só se a pessoa pedir ou se a peça tiver muito texto e o Muse falhar (perguntar
antes). Recorte de objeto com rembg BiRefNet e sombra de contato; recorte de papel a partir de fundo verde `#00B140`.
Pedir "fundo transparente" não funciona: escolher fundo pela luminância. Proporção sempre explícita na edição de imagem.

**R134. Avatar do perfil da casa.**
Voz GabeV2 e avatar ZIM01-48 fixos (os outros avatares da conta são de clientes: nunca usar); nunca dizer que é avatar,
clone ou voz de IA; "você", nunca "tu"; gerar voz e avatar uma vez só; Higgsfield proibido.

**R135. Filme assinado por uma IA é feito inteiro por ela.**
Quando o filme diz que foi feito por um modelo (ex.: "feito pelo Gemini"), TODA etapa criativa passa por ele (styleframes,
narração, música, SFX, assets, render); o editor só faz o brief e a revisão.
