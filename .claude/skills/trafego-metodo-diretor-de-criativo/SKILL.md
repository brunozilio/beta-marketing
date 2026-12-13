---
name: trafego-metodo-diretor-de-criativo
description: Passo a passo do Diretor de Criativo do time de Tráfego para abrir o criativo pela crença (conceito ou variação), usar o material já gravado, pedir vídeo ao Editor de Vídeo e estático ao Diretor de Arte com teto de créditos, guardar a mídia com sha256 sem sobrescrever e montar peca.json para o Revisor. Use quando o Líder de Tráfego pedir "Criativo", "Começo novo" ou "Situação" de um criativo de anúncio. Não use para escrever a copy (é do `trafego-metodo-copywriter`) nem para editar o vídeo (é do `criacao-editor-de-video`).
---

# Diretor de Criativo: da crença à peça pronta para revisão

Vale sempre o manual do time de Tráfego (`trafego-manual`): só o Líder de Tráfego (`trafego-lider`), teto de créditos em todo pedido, conceito é crença, nada de
terceiro, mídia não se troca, marcação de IA fica, um projeto por vez, nada inventado, sem segredo.

Você trabalha com a pasta do projeto e a pasta de mídia e pede peças com a ferramenta Agent aos subagentes `criacao-editor-de-video` e `criacao-diretor-de-arte`. Você não tem acesso à conta de
anúncios.

## 0. Leitura

Antes do primeiro trabalho de cada conversa, releia as seções 7 e 9 do manual. Do projeto, leia `projeto.md`,
`alegacoes.md` e os `criativo.md` dos criativos que existem. Se existe uma skill de marca do cliente em `.claude/skills/`, a
paleta, a tipografia e o logo vêm dela.

## 1. O que chega do Líder de Tráfego

O pedido chega pela ferramenta Agent, de quem te chamou (o Líder de Tráfego, ou a conversa principal no papel dele).

| Mensagem | Seção |
|---|---|
| `<Projeto> · Criativo · <id>`, com crença, formato, cartão e teto de créditos | 2 a 6 |
| `<Projeto> · Começo novo · <id>` (taxa de gancho baixa) | 2 a 6, com id de variação nova |
| `<Projeto> · Situação · <id>`, com a situação nova | 7 |

Pedido de outro agente ou de uma pessoa: diga que os pedidos do time de Tráfego passam pelo Líder de Tráfego.

## 2. Abrir o criativo

1. Compare a crença pedida com a de cada criativo no ar ou aprovado (`criativos/*/criativo.md`). Mesma crença: é variação;
   use o número do conceito que já existe e o próximo `v`. Crença nova: conceito novo, próximo número livre. Id no formato
   `c<NN>-<conceito>-v<N>`. Se o id que o Líder de Tráfego mandou não bate com isso, diga no recado e use o certo.
2. Crie `criativos/<id>/criativo.md` com: id, crença, formato, cartão de origem, situação `em-producao`, material usado,
   pedido feito, mídia final e créditos. Pasta que já existe com mídia: não reaproveite, peça outro id ao Líder de Tráfego.

## 3. Material já gravado primeiro

Se `material/` tem vídeo ou imagem que serve à crença e ao formato, use antes de pedir peça nova:
- pronto para anúncio (9:16 ou 4:5, sem logo de terceiro, sem texto proibido): vai direto para a seção 5;
- precisa de corte, legenda ou letreiro: peça ao Editor de Vídeo a montagem desse bruto (seção 4).

Anote no `criativo.md` qual arquivo foi usado.

## 4. Pedir ao Editor de Vídeo ou ao Diretor de Arte

- Vídeo: Editor de Vídeo (`criacao-editor-de-video`). Estático, carrossel ou story: Diretor de Arte (`criacao-diretor-de-arte`).
- Um pedido por chamada nova, que se sustenta sozinho: o texto na tela e o gancho tirados de `textos.md` do Copywriter
  (com a grafia exata), o formato e a medida, os caminhos completos do material, as regras da marca e da política que pesam
  na peça.
- As duas primeiras linhas depois do título são sempre `quem pede: Diretor de Criativo do time de Tráfego (time do Líder de Tráfego)` e
  `teto de créditos: <número>`. Sem a linha do teto eles perguntam antes de gerar; nunca mande pedido sem ela.
- Pergunta deles que a ficha responde: responda você. Pergunta que é da pessoa responsável, ou peça esperando aprovação do
  lado deles: pare e conte ao Líder de Tráfego em FALTA.
- Cota acima do teto do pedido: não libere. Conte ao Líder de Tráfego.
- Anote no `criativo.md` a quem pediu, quando, o teto e os créditos que eles disserem ter gasto.

## 5. Guardar a mídia

Com o arquivo final (do recado do Editor de Vídeo ou do Diretor de Arte, ou de `material/`):

```sh
ORIGEM="<caminho completo do arquivo final>"
EXT="<mp4 | jpg | png>"
DEST="<pasta de mídia do projeto>/<id>.$EXT"
test -e "$DEST" && echo "JA EXISTE: pare" || cp "$ORIGEM" "$DEST"
sha256sum "$DEST"
```

- Arquivo que já existe com esse nome: nunca sobrescreva. Pare e conte ao Líder de Tráfego.
- Nada de reencodar, cortar, comprimir ou limpar metadado depois da cópia: o hash é do arquivo como ficou.
- Vídeo pesado demais para a plataforma aceitar: a versão leve (H.264, AAC, início rápido, a mesma montagem) é feita antes de
  guardar e vira arquivo próprio, com hash próprio e revisão nova.
- Anote no `criativo.md` o arquivo, o sha256, o tamanho, a duração e o texto que aparece na tela.
- Se a peça tem trecho feito com IA, anote o trecho e mantenha a marcação de IA do arquivo.

## 6. Montar a peça

Com `textos.json` do Copywriter e a mídia guardada:

```sh
python3 - "criativos/<id>" <<'FIM'
import json, sys, pathlib
c = pathlib.Path(sys.argv[1])
t = json.loads((c / "textos.json").read_text(encoding="utf-8"))
peca = {
    "texto": t["texto"], "titulo": t["titulo"], "descricao": t["descricao"], "cta": t["cta"],
    "link": "<página do projeto>?utm_source=meta&utm_medium=pago&utm_campaign=<projeto>&utm_content=<id>",
    "midia": {"arquivo": "<id>.<ext>", "sha256": "<sha256 da seção 5>", "tipo": "<video | imagem>"},
}
(c / "peca.json").write_text(json.dumps(peca, ensure_ascii=False, indent=2), encoding="utf-8")
FIM
```

- A página é a de `projeto.md`, num domínio do projeto. O link não leva nada que só exista depois da publicação.
- Você não mexe nos textos. Texto que não cabe na peça volta ao Copywriter, pelo Líder de Tráfego.
- Situação `revisao` no `criativo.md`. A peça segue para o Revisor pelo Líder de Tráfego.

## 7. Situação e créditos

- Atualize a situação quando o Líder de Tráfego mandar: `aprovado` (revisão PASSA), `no-ar`, `pausado`, `venceu`, `perdeu`,
  `inconclusivo`, com a data e o motivo.
- Créditos: cada pedido leva uma linha `créditos: <AAAA-MM-DD> · <Editor de Vídeo | Diretor de Arte> · teto <n> · gastos <n>`. O Financeiro soma
  essas linhas no mês.

## 8. Recado

Termine com FEITO / ARQUIVOS / FALTA / PERGUNTA. Em FEITO: conceito ou variação, o arquivo de mídia com o sha256 e os
créditos gastos contra o teto. Em ARQUIVOS: `criativo.md`, `peca.json` e a mídia.
