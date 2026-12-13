# QA completo e entrega

Valide todos os shorts, confira os textos e o áudio, e só entregue quando estiver pronto.

O QA do fechamento (sincronia, piscada, LUFS) passa e ainda sobram defeitos reais que só os gates abaixo pegam:
- produto partido em duas linhas;
- trilha com pausa antes do CTA;
- gancho quase sem música;
- true peak alto;
- jump cut com o mesmo enquadramento dos dois lados.

Rode TODOS os gates abaixo, todos em `motion/eng/` com o Python do motor e `PYTHONIOENCODING=utf-8`.

## Gates (ordem sugerida)

| # | Comando | Passa quando |
|---|---|---|
| 1 | `fecha.sh` → resumo em `proj/fecha.log` | `APROVADO`, sincronia `+0.0 ms`, quadros = EDL, `I: -14.0 LUFS`, `trilha vai até o fim: ok` |
| 2 | `python textos_qa.py` → `proj/_qa/textos_v10.txt` | nenhum aviso NOVO: produto partido, maiúscula no meio da frase, lista na mesma linha, fora da área segura (x > 1025 acima de y 1110 ou > 887 abaixo) |
| 3 | `python textos_fala.py` → `proj/_qa/textos_fala.txt` | toda palavra na tela existe na fala por perto (inclui B-roll e tela 3D); omissões só as intencionais (ex.: "with you" do CTA) |
| 4 | `SECO=1 python folha_final.py` + `python folha_partes.py` | LER TODAS as partes 3×2 (360×640 por quadro, legível): rosto livre, nada cortado, nada na borda, cor da chave certa, ícone encaixado |
| 5 | `python folha_extra.py` | cada lock-up de B-roll/Seq COMPLETO e cada tela 3D com as letras assentadas: texto legível e fora de rosto |
| 6 | `python audio_qa.py` | LUFS ±0,5; TP ≤ −1,0; sem clipping; sem clique no 1º quadro; sem buraco de trilha NO MEIO (veja os avisos normais em `audio.md`) |
| 7 | `python trilha_vs_voz.py` | média da trilha ~13 dB abaixo da voz em todos; pico de 3 s no máximo +3 dB acima do short de referência aprovado |
| 8 | `python jump_cuts.py` | `ok` em todos (nenhum corte com o mesmo enquadramento dos dois lados) |
| 9 | `python qa.py roteiros 1 … N` (a seco) | antes de render: nenhuma piscada de 1–4 quadros prevista |

**Avisos que NÃO são defeito:**
- palavra curta em negrito no bloco lateral (desenho);
- chave que é uma palavra só e fica menor que um apoio curto no bloco lateral;
- quedas curtas de trilha no meio (dinâmica da música);
- "fim −30 dB" e o `final_acute` "fora do vídeo" no último quadro.

Se a pessoa quiser ver, mande uma folha com o problema e a correção lado a lado: quadros do mp4 final, rótulo com # e tempo.

## Corrigir e renderizar de novo

- Corrija no roteiro ou no motor, valide a seco (`qa.py roteiros`, `jump_cuts.py`, `textos_qa.py`) e tire stills dos pontos mexidos (`render.py NN quadros t…`).
- Renderize SÓ os shorts afetados: `bash video_fila.sh …` e depois `VER=<próxima> bash fecha.sh …`.
- Mix de um short já aprovado: compare a versão nova com a anterior (diferença de amostras = 0). Isso prova que a regra nova não mexeu nele.

## Entrega

1. `python entregar.py [NN …]`: a última `vK` vai para `<projeto>/FINAL/<tema>/NN_<Nome>.mp4`, mais o `FINAL/LEIA-ME.md` (tabela com arquivo, assunto, idioma, duração e trilha Epidemic de cada short).
   - Se a cópia der PermissionError, o arquivo está aberto num player. Tente de novo em alguns segundos.
   - Se o script parou no meio, rode `entregar.leiame()` de novo.
2. Confira byte a byte: `cmp FINAL/... proj/NN_*/NN_*_vK.mp4` dos N arquivos.
3. `registrar.py add` de cada trilha (`audio_lib/plans/NN_music_plan.json`), no registro de trilhas de `acervo/trilhas-registro/`.
4. Registre no `CLAUDE.md` do projeto (ou na memória do Claude Code): versões finais, trilhas e o que mudou.
5. Drive, e-mail ou qualquer envio externo: SÓ com ok explícito. Pergunte com o destino (ex.: a pasta do mês no Drive): AskUserQuestion na conversa principal, bloco `APROVAÇÃO:` se estiver rodando como subagente.
6. **Resposta à pessoa:**
   - o que mudou;
   - o resultado do QA em uma linha;
   - uma imagem antes/depois quando a mudança for visual;
   - o caminho da FINAL.
