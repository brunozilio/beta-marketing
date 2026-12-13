# Regras: corte e ritmo (R01 a R19)

Parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Cada regra traz o número que
dá para conferir e o porquê. Quando uma receita (skill) ou a ficha do cliente diz outra coisa, vale ela; conflitos já
resolvidos estão em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`.

---

**R01. Corte sempre pela forma de onda, nunca pelo tempo da transcrição.**
A borda se decide no envelope de 10 ms, olhando ±1 s em volta; cada borda cai em silêncio real sustentado de pelo menos
80 ms. O Whisper e o Scribe dizem QUAL palavra; o envelope diz ONDE cortar (eles erram de 0,1 a 1,2 s). Se a fala volta
em menos de 1,2 s, aquilo é pausa no meio da frase: a palavra entra. Limiar de fala: 8 dB acima do ruído de fundo ou 30 dB
abaixo da fala alta, o que for maior.

**R02. Vale curto dentro da palavra não é silêncio.**
A oclusão de p, t, k e b ("hap-pen", "pic-ture", "es-cola", "En-tão") faz um vale de 20 a 40 ms a −64 dB: nunca confiar
em vão menor que 50 ms. O vale entre palavras encadeadas se mede no áudio BRUTO: Dialogue Leveler e niveladores enchem os
vãos. O que se ouve se confere na voz tratada.

**R03. Fim de trecho só depois do silêncio de verdade.**
A borda de saída vai no silêncio DEPOIS da última palavra da frase, não no primeiro silêncio que aparecer: 250 ms seguidos
de silêncio real (quadros de 10 ms, sem média), 100 ms de folga, procurando até a próxima palavra ou 1,5 s. Antes de
gravar a linha do tempo, rodar `.claude/skills/corte-pela-forma-de-onda/scripts/onda.py` 1 s depois do fim de cada trecho e conferir se a voz não volta em até 250 ms.

**R04. Nunca comer o fim da palavra.**
Fricativas e sibilantes finais (s, z, f, ch) e caudas de vogal vão até o envelope ficar abaixo do limiar por 40 ms ou
mais. No espectrograma, harmônico ainda é palavra e mancha acima de 4 kHz é sibilante. Na dúvida, estender a saída e
deixar o fade de 10 ms trabalhar.

**R05. Nada de sobra da frase anterior no começo.**
Ouvir e medir os primeiros 0,5 s de todo trecho; se há fala antes da primeira palavra escolhida, entrar no vale depois
dela. Entonação subindo no espectrograma é um "right?" que o Whisper chamou de outra coisa. Conferir também se o
primeiro quadro do bruto não traz pedaço de palavra.

**R06. Tirar tropeço, recomeço e vício que atrapalha.**
Gaguejo, "a sing… single dime", "um" e "uh" longos, falso começo ("it's a", "I mean") saem do vale antes do tropeço até o
ataque da palavra repetida. Falso começo e tomada repetida: fica sempre a última tomada completa. Se o trecho aparece duas
vezes (gancho e fim em loop), corrigir nas duas. Vício solto ("ééé", "hã", "tipo", "né") sai só quando atrapalha o ritmo.
Em português "um" é artigo: nunca tirar como vício. Gaguejo do falante fica no áudio quando não dá para cortar, mas sai do
letreiro.

**R07. Bordão do falante é sagrado.**
Frase-assinatura sai perfeita, cada sílaba inteira ("Refinance your finances").

**R08. Retranscrever depois de montar; palavra faltando é erro de corte.**
Retranscrever cada trecho sozinho, com Whisper large-v3 SEM `initial_prompt` (com prompt ele "conserta" o erro): a
primeira e a última palavra têm de ser as escolhidas. Palavra faltando na retranscrição final é erro de corte até prova
em contrário pela forma de onda, nunca "erro do Whisper". O `words.json` de alinhamento forçado mostra a palavra mesmo
quando ela não está no áudio: toda palavra "reference-only" se confirma ouvindo o trecho na voz final e no bruto.

**R09. Respiros medidos pelo formato.**
Reels e social: pausa acima de 0,45 s vira respiro de 0,15 s (0,07 s depois da última palavra e 0,08 s antes da
próxima), 0,12 s antes da primeira palavra e 0,6 s depois da última. Emenda sentida entre frases: 0,10 a 0,17 s, medida no
áudio já tratado, nunca 0,25 s ou mais; cortar a cauda que decai (respiro, eco), exceto palavra terminada em s, z, f, x
ou ch. Podcast inteiro respira mais: só encolhe pausa acima de 1,0 s e deixa 0,45 s. Depoimento 16:9 (SEP) mantém pausas
naturais até 0,8 s e encolhe as maiores para 0,4 s. Toda emenda de áudio com micro fade de 10 ms.

**R10. J-cut de 4 quadros em emendas alternadas.**
A voz da frase seguinte entra 4 quadros antes da troca de imagem, só onde a imagem que se estende está em silêncio.

**R11. Ler o roteiro montado inteiro antes de renderizar.**
Começo, meio e fim fazem sentido. Frase que o falante corrige logo em seguida (a mesma ideia dita de novo com outra
palavra): a primeira é erro e sai.

**R12. O short termina quando o falante conclui o raciocínio.**
Ler a transcrição além do último ponto escolhido e fechar só quando a ideia fecha. Para caber no limite (até 90 s nos
cortes de live), cortar no meio, nunca no fim. Se o fecho natural é a frase do gancho, repetir o gancho no fim (loop).
Conferir o fim de TODOS antes de entregar. Pedido de fim exato do cliente vale ("end this video after he says…").

**R13. Fim de reel no vale entre a última palavra e a próxima.**
Corte em quadro inteiro com afade de 50 a 55 ms e NENHUMA sílaba da frase seguinte. Exemplo aprovado: "happy" acaba em
39,58 s, a próxima começa em 39,66 s, corte em 39,64 s. QA de fim em todo reel: envelope dos últimos 0,5 a 0,6 s e
retranscrição dos últimos 3 s; depois da última palavra só pode haver ambiente.

**R14. Abrir direto na fala mais forte.**
O gancho (4 a 10 s) começa na palavra de impacto, sem "so", "and" ou "right?" antes, e chega à revelação na 1ª frase.
Pode vir de depois no material. O cliente também pede para cortar tudo antes da frase de entrada.

**R15. "Encurta" é cortar tangente, não apertar respiro.**
Corte desvios, não micro-pausas (um short de 1:55 vai a 1:13 só tirando desvio).

**R16. Corte e montagem no quadro exato.**
Cortar por índice de quadro, nunca por tempo arredondado (83,125 em vez de 1993/23,976 dá flick de 1 quadro; um tempo
0,4 ms atrasado deixa o 1º quadro com o enquadramento velho). Keyframe de câmera no tempo exato do corte; troca instantânea
é degrau, nunca rampa de 1 ms. `ffmpeg -ss` antes do `-i` pode entregar o quadro anterior: saltar ~2 s antes e usar
`select='gte(n+pre,N)'` com o mesmo leitor do render. Montagem: cada item com N = round(dur·fps) quadros, áudio por
amostra (`apad,atrim=end_sample=…`), conferir quadros e duração de cada item antes do concat e o lip sync no início, no
meio e no fim (pior desvio ≤ 5 ms nos stems; −40 a +60 ms aceitos contra a boca).

**R17. Nunca desacelerar um clipe para o plano durar mais.**
Fonte de 24 fps a 0,3x repete cada quadro 4 vezes e "o frame rate fica travado". Precisa durar: corte para outro plano.
Clipe e B-roll sempre a 1,0x; conferir com `mpdecimate` (quadros únicos / total).

**R18. Render final de outro editor só se corta com três condições.**
(1) o corte cai em silêncio real medido na energia; (2) no ponto de entrada não há letreiro da fala removida nem letreiro
no meio da animação; (3) a câmera ou a pessoa muda no corte. Sem outro ângulo, tirar a frase inteira em vez de criar jump
cut. Depois: retranscrever, comparar e guardar a fonte em `_versao_anterior`.

**R19. Bruto de iPhone: compensar o áudio antes de tudo.**
No `.MOV` o áudio começa de 0,05 a 0,13 s depois do vídeo (0,75 s num clipe); extrair com `-vn` adianta a voz. Ler o
primeiro pts de cada fluxo (`ffprobe` start_time ou `showinfo`/`ashowinfo`), cortar o vídeo por índice e conferir contra o
áudio original extraído com `-copyts` (tem de dar 0 ms) ou boca contra boca. Converter HDR HLG para SDR (zscale + tonemap
hable) e fps variável para constante antes de editar. "Sincronizado" só com a medida.
