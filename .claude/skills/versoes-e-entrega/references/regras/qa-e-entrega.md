# Regras: QA e entrega (R87 a R100)

Parte de `.claude/skills/direcao-de-video/references/regras-de-ouro.md`. As ferramentas de QA de cada receita estão na skill
dela.

---

**R87. QA completo antes de mandar para revisão.**
"Valida todas, confere todas, confere os textos, confere o áudio e só me entrega quando tiver pronto." Além da QA do motor
(sincronia, flashes, LUFS): (1) texto × fala palavra por palavra, incluindo B-roll e 3D, com as regras de caixa e quebra;
(2) folhas de quadros do MP4 FINAL lidas por inteiro (partes 3×2 a 360×640) e os quadros em volta de cada corte; (3) áudio:
LUFS, true peak, nível da música nos primeiros 3 a 10 s contra o vídeo aprovado, buracos de trilha no meio e no fim,
clipping, início e fim; (4) retranscrição das emendas; (5) corrigir, re-renderizar só o que mudou e repetir a QA.

**R88. Rodar as ferramentas de QA da receita até dar OK.**
`conferir.py` ("flick nos cortes: nenhum", olhar `cortes.jpg` e `folha.jpg`), `revisao.py` (`RESULTADO: OK`), `fecha.sh`
(`APROVADO`), `qa_reel.py` (`QA OK`), `qa_video.sh`, `qc.py`, `qc_tecnico.py`/`qc_premium.py`, e as checagens de texto
(`qa_texto`, `qa_solta`, `qa_boca`, `qa_fala`, `qa_texto_fala`, `qa_rampa`), corte (`qa_fim`, `jump_cuts`, `misframe`,
`qa_pan`) e áudio (`audio_qa`, `sync_check`, `verify_sync`). Avisos aceitos pela pessoa estão listados em cada skill;
aviso novo se explica na entrega.

**R89. Prints e style frames antes do render.**
Toda mudança visual: stills dos momentos-chave (cada tratamento de letreiro, texto atrás da cabeça, quadros antes e depois
de cada corte) e esperar o OK quando a pessoa pediu para ver; peça longa de motion puro ou filme com cena gerada: 3 a 4
stills antes do render pesado ("Esse é o caminho visual. Sigo?"). "Não renderize nada" = nem quadros. Reels falado de
rotina não para no meio.

**R90. Nada de "pronto" sem a medida.**
Nunca dizer "pronto", "aprovado" ou "sincronizado" sem a medida que prova. Antes de afirmar que uma nota foi resolvida,
provar ponto a ponto (espectrograma de cada ponto citado, quadro antes e depois). Na entrega, dizer o que foi medido e o que
foi só olhado, cada fallback e o que NÃO foi feito; o agente não ouve o áudio: dizer LUFS da voz e da música, pico e
alinhamentos, e pedir para ouvir antes de postar.

**R91. Quem fez não é quem confere; três voltas e diz o que falta.**
Um revisor independente (outro agente ou subagente) olha o ARQUIVO final antes da entrega; veto vale mais que nota. Depois de
3 voltas sem chegar lá, mandar a melhor versão dizendo o que ainda falta, sem chamar de aprovada. Régua: "isto parece feito
por uma produtora para este cliente, ou parece um template?".

**R92. Entrega em 1080, nunca em 4K.**
1080×1920 vertical e 1920×1080 horizontal, mesmo com fonte 4K (a fonte 4K serve de plate para punch-in nítido).
Intermediário pode ser 4K (polidos, plates). Não oferecer "versão 4K".

**R93. Formato, codec e fps pela receita e pelo fluxo.**
Receitas do kit e ADS PRO: H.264 yuv420p, tags BT.709, `+faststart`, AAC 48 kHz. Fluxo do Editor de Vídeo (clientes): final
HEVC `hvc1` 30 fps constantes pelo `final-export`, com cópia H.264 para portal e Metricool; portal de aprovação só recebe
H.264 (converter CRF 18, áudio copiado). Fps de cada receita: cortes de live 30; edição azul 23,976; edit premium = fps da
fonte; showreel 24; ADS PRO 25; promoclean 25; demo-motion 30 (HEVC); depoimento 16:9 23,976; avatar 25 se a fonte for
25. Conferir com `ffprobe` (codec, tag, pix_fmt, fps, tamanho) antes de mandar.

**R94. Cópia de revisão leve; final em qualidade.**
Cópia de revisão: H.264, 1080 de largura, abaixo de 45 MB (acima, recodificar a ~4,5 Mbps), com o pico medido e limitado
a −1,5 dBTP. No Frame.io e na entrega vai o final em qualidade (o mesmo md5 do aprovado). No portal,
vídeo leve para aprovação e original em alta para agendar.

**R95. Nomes de arquivo.**
Agência em INGLÊS, local e no Drive (`<Falante>_Short_0N_<Title_In_English>.mp4`; finais `<Título>_9x16.mp4`; versão por
nota do cliente com `_v2`). Fluxo do Editor de Vídeo: `<cliente>_<peca>_v<NN>_<formato>_<previa|final>.mp4`, minúsculas, sem acento,
formato com `x` (`9x16`). Nunca sobrescrever uma versão já mandada; a nova substitui no mesmo nome só onde a receita manda
(showreel) e a antiga vai para `_versoes_anteriores`.

**R96. Como o vídeo termina.**
Pessoa falando termina na última fala, sem quadro congelado no rosto e sem cartela segurada; a música termina com a imagem
(ou com fade curto da receita). Segurar o último quadro com o letreiro vivo só onde a receita aprovou (série EPN). Logo e
endereço até o último quadro quando a peça fecha em marca.

**R97. Corrigiu num, corrige em todos; reel antigo se refaz na receita atual.**
O que foi corrigido num vídeo do lote é aplicado em todos antes de entregar ("o que vale para um short vale para os
outros"). Vídeo feito antes de um padrão novo que volta para ajuste é refeito na receita atual (mesmos cortes), nunca
remendado no look velho.

**R98. Uma fila de render por vez.**
Duas filas do mesmo vídeo escrevendo os mesmos arquivos corrompem os trechos; outra edição renderizando ao mesmo tempo
derruba as duas. Nunca disparar render manual de algo que está na fila.

**R99. Licença registrada em cada entrega.**
B-roll com número e página do Pexels ou Mixkit (uso comercial sim; revender o clipe ou sugerir endosso não; nada de pessoa
reconhecível em contexto constrangedor nem marca em destaque), trilha e SFX do Epidemic (licença da conta da agência, só para
produções dela), créditos para a descrição do post.

**R100. Capa e still.**
Capa nasce de um quadro do PRÓPRIO vídeo aprovado tirado em PNG (sem perda), sem espelhar; still de capa limpo (sem texto,
legenda, logo ou perfil) quando o design vai por cima. Antes, conferir por sha256 que o vídeo é a versão aprovada. Uma
revisão por vídeo: nunca a capa de um vídeo na revisão de outro. Reel no portal: só o vídeo como mídia e a capa no campo de
capa (nunca como segunda mídia).
