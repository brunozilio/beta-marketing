---
name: melhoria-continua-edicao
description: Transforma cada revisão de vídeo em lição gravada, separando o que vale só para aquele vídeo do que vale sempre, propondo a regra concreta com número e checagem no arquivo da skill usada, mostrando o diff à pessoa e gravando só com o aceite, mais a checagem nova na QA. Use a cada aprovação, pedido de ajuste ou correção de uma pessoa ("aprovado", "ajusta isso", "a música tá alta de novo", "a partir de agora faz assim", "grava isso na skill"), antes da próxima versão, e ao reler as lições antes de um vídeo novo.
---

# Melhoria contínua da edição

Toda revisão é treino. Rode esta skill a cada decisão sobre uma versão (aprovação ou pedido de ajuste) e a cada correção
de uma pessoa na conversa. Não é opcional e vem ANTES da próxima versão ou da entrega (R101).

## 1. Ler a revisão
- Cada nota: tempo ou trecho, tipo (corte e ritmo, texto e legenda, câmera, som, cor), lugar na tela, texto, quem
  escreveu.
- O que mudou nesta versão e o pedido original.
- As lições já gravadas (passo 3): o erro já estava escrito? Então a lição era fraca: reescreva mais concreta, com número
  e checagem. Confira também `references/erros-que-nao-voltam.md`.

## 2. Separar cada nota
- **Só deste vídeo** ("tira o 'it's a' em 0:02"): corrija na próxima versão e não grave nada.
- **Vale sempre**, gosto ou regra de quem revisa ou do cliente ("o glow estoura", "a câmera precisa orbitar"): vira lição.
- **Aprovação sem notas**: também vira lição. Anote o que funcionou (música, ritmo, look, duração).

## 3. Propor e gravar cada lição

Regra nova só entra com o aceite da pessoa (R111). Nunca no meio de um pedido: proponha ao fechar a versão.

1. **Onde.**
   - Lição de método ou de receita: no arquivo da skill usada, `.claude/skills/<skill>/SKILL.md`, seção
     `## Lições das revisões` (crie no fim se faltar). Se o `SKILL.md` passaria de 500 linhas, grave em
     `.claude/skills/<skill>/references/licoes-das-revisoes.md` e deixe no `SKILL.md` uma linha apontando para ele.
   - Gosto de quem revisa ou regra de um cliente: na skill de marca do cliente; sem skill de marca, na memória do Claude
     Code ou no `CLAUDE.md` do projeto, escrita como fato ("A pessoa quer a trilha mais baixa nos reels do cliente").
     Regra de um cliente nunca vai para outro (R109).
   - Lição que muda o manual (regra de ouro, erro que não pode voltar, contradição resolvida): também em
     `.claude/skills/direcao-de-video/references/` (`regras-de-ouro.md`, `erros-que-nao-voltam.md`,
     `contradicoes-resolvidas.md`). Esses arquivos têm cópias idênticas em outras skills: grave a mesma mudança em todas
     as cópias. Regra ou erro novo ganha o próximo número livre no fim; nunca renumere (R01, C01 e os números de erro são
     citados por outras skills).
2. **Como escrever.** Uma linha por regra, no presente, mais nova embaixo, sem data e sem relato:
   `- <regra concreta, com número>; conferir: <como checar>`
   Ruim: "glow melhor". Bom: "glow 2 com intensidade ≤ 0,25; conferir: no quadro da palavra grande, nenhuma mancha branca
   no rosto". Junte com uma linha antiga parecida em vez de repetir.
3. **Mostrar e pedir o aceite.** Mostre à pessoa o diff (arquivo, linha de antes e linha de depois) e pergunte se grava:
   na conversa principal, com AskUserQuestion; rodando como subagente, pare e devolva no recado final um bloco
   `APROVAÇÃO:` com o arquivo e o diff proposto, para quem te chamou perguntar.
4. **Gravar.** Com o aceite, edite o arquivo com Edit e mostre o diff aplicado. Sem o aceite, não grave; a nota vale só
   para o vídeo atual.
5. **Se a lição muda um padrão do script** (`build_ec.jsx`, `design3.py`, render, QA), proponha também a mudança no
   script, com o mesmo aceite: o próximo vídeo tem de sair certo sem ninguém lembrar. Na lição, escreva
   "(já no `arquivo`)". Se for teste que quem revisa ainda não aprovou, escreva "(em teste)" e NÃO mude o padrão.
6. **Se a QA podia ter pego**, proponha a checagem na QA da skill (olhar quadro a quadro cada corte, palavra faltando na
   retranscrição), para o erro falhar antes da revisão.
7. Nunca grave senha, token nem dado privado.

## 4. Confirmar
- Releia as linhas gravadas: concretas, com número, sem duplicata.
- Na entrega da próxima versão, diga em uma linha qual lição ficou gravada e onde.

## 5. Antes de todo vídeo novo
Leia `## Lições das revisões` da skill que vai usar e a ficha do cliente. Nunca repita o erro de uma lição.

## Arquivos desta skill

- `references/erros-que-nao-voltam.md`: erros numerados com a regra que os evita e a checagem de QA que os pega
- `references/regras-de-ouro.md`: ordem de prioridade, as 15 regras que mais derrubam vídeo e a lista curta R01 a R135
- `references/regras/qa-e-entrega.md`: detalhe das regras de QA e entrega (R87 a R100)
- `references/regras/fluxo-aprovacao-comunicacao.md`: detalhe das regras de fluxo, aprovação e comunicação (R101 a R116)
- `references/prova-do-editor.md`: prova com gabarito para conferir se um editor (ou agente) aprendeu as regras
