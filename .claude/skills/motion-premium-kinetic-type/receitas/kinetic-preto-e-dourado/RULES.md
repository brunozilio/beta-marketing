# Regras duras: todo vídeo feito com esta receita

1. **Style frames primeiro**: monte o projeto, renderize uma folha de quadros-chave cena por cena (`engine/frames.sh`,
   com tempos no meio dos movimentos e das entradas), mostre e espere a aprovação (AskUserQuestion na conversa
   principal; como subagente, bloco `APROVAÇÃO:` no recado final). Nenhum render de vídeo antes disso.
2. Exportação final: 30 fps HEVC, libx265 -crf 18 -tag:v hvc1 -pix_fmt yuv420p, áudio AAC, -movflags +faststart
   (`engine/export.sh` faz exatamente isso).
3. Gravação de apresentador: NADA sobre o rosto. Overlays entram rápido (mola ou queda em até 0,3 s) e SAEM (saída
   rápida ou corte seco), nunca ficam parados nem derivam para o rosto. Texto atrás da pessoa só pelo matte do
   recorte; onde o texto cruza a pessoa, só um contorno fino.
4. O vídeo termina na última fala: sem quadro congelado, sem cartela segurada depois da fala; a música CORTA com a
   imagem (sem cauda longa de fade).
5. Mantenha a exposição e a pele da gravação original (nenhuma cor que mude a pele; no máximo um tom muito sutil no
   fundo pelo matte).
6. NADA de cartões de interface, caixas ou painéis de vidro, retângulos com cara de HTML, pílulas como rótulo, nem
   brilho ou light sweep atravessando texto. A pílula visionOS e o CC Light Sweep do demo só entram se a pessoa pedir.
7. Texto com contorno: UM traço externo só (sem traço duplo, sem interno + externo, sem halo de glow).
8. Tipo sempre com textura: `type()` -> `lit()` (degradê + bisel + sombra) no escuro, `ink()` no claro, mais o grão do
   `finish()`. Nunca preenchimento chapado nem brilho de HTML. Tipo pequeno continua pequeno (escala do demo).
9. Palavra por palavra: cada palavra entra no seu tempo falado (1 a 5 quadros antes), por `typeOn` (letra a letra,
   ~0,035 a 0,045 s, com cursor) ou `wordIn` (queda/deslize + fade de 0,1 a 0,14 s + desfoque limpando, mola `SP`
   opcional). Nada aparece antes de ser dito.
10. Câmera sempre viva: `rigCam` com chaves `KF` + deriva `DR`, profundidade de campo ligada (abertura 110 a 120),
    motion blur ligado na camada, na comp da cena e na camada da precomp dentro da MAIN (obturador 270°, fase -135,
    32 amostras). Cortes secos caem no pico dos chicotes.
11. Renderize UMA parte por vez (a máquina de referência tem ~15 GB de RAM). Render que pode passar de ~20 min roda em
    segundo plano (Bash em segundo plano, com log), acompanhado pelo fim do log.
12. Nunca edite os originais em `reference/`: copie.
13. Nunca palavra solta: nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that...)
    sozinha numa linha, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao
    lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática nunca isola palavra curta.
    Exceção: termo-chave de destaque grande e colorido. Antes de renderizar, rode uma checagem automática em todos os
    letreiros e só renderize com zero.
