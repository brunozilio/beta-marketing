# Armadilhas

| Sintoma | Causa | Conserto |
|---|---|---|
| Texto repetido | Frase em cima igual à legenda | Em cima só gráfico (`biblioteca-cenas.md`) |
| Cara de "feito por IA" | Fonte genérica, degradê com brilho, vidro, orbe | Só os estilos fechados de `estilos.json` |
| Legenda some na tela cheia | Campo claro, de acento ou azul atrás da legenda (o destaque azul do perfil some no azul) | O núcleo ajusta as cores da legenda na tela cheia pelo campo; se o `td stills` ainda avisar, mude o `campo` da cena. Imagem escura atrás da legenda: `"cheia": ["de", "ate", "clara"]` |
| Rótulo invisível depois de trocar a cor | Troca de escuro para claro dentro do mesmo bloco | O plano só troca escuro por `sec` (o mesmo lado); para virar de claro para escuro, nova cena |
| Acento sumindo no campo (limão no claro, laranja no cobalto) | Acento do estilo com pouco contraste naquele campo | Os blocos trocam sozinhos para a próxima cor do estilo que lê (contraste e matiz, também nas cores que o bloco ainda vai atravessar) |
| `ERRO NO PLANO` no `td cenas` | Texto longo, campo obrigatório faltando, palavra que não está na fala, tipos fora da ordem do sorteio | A mensagem diz o campo e a fala do trecho; corrija o `cenas.json` (sorteie de novo se mudou os tipos) |
| `cenas.json não é um JSON válido` | Vírgula sobrando no fim da lista, aspas simples, comentário | A mensagem diz linha e coluna; JSON só aceita aspas duplas e nada de comentário |
| Rótulo colado na moldura do @ | Texto do bloco no canto de cima | Os blocos deixam o canto livre; rótulo extra vai embaixo |
| Número estourando a largura na tela cheia | Valor longo ("R$ 1.250") com a ampliação de 8 % | O corpo da letra se ajusta à largura (as galerias passam com textos no limite) |
| Barras e número invisíveis | Forma clara sobre campo claro | Cor por papel; o sorteio reprova paleta sem contraste |
| Número da tela diferente do falado | Valor escrito à mão errado | O `td cenas` procura o valor na fala da cena e acusa se não achar |
| Legenda sobre a testa ou o cabelo (vertical com rosto grande) | Emenda reta, com a cabeça abaixo da emenda e a legenda logo abaixo dela | A cabeça atravessa a emenda nos dois modos e a legenda vai abaixo do queixo, entre as linhas vermelhas (y 1340 e 1480); o núcleo confere o queixo em cada plano |
| `AVISO ... encosta nele` no stills | A pessoa chegou perto demais da câmera naquele plano e nem abrindo nem subindo o plano o queixo cabe | Gravar a um braço de distância; ou tirar o trecho |
| Cabeça cortada reta na emenda num trecho | Recorte leve sem rosto ali (virou de lado, saiu do quadro): de propósito, com rampa de 6 quadros | Normal; se for o vídeo todo, rode `td recorte` (o render do rápido roda sozinho se faltar) |
| Borda mole ou halo escuro no cabelo (recorte leve) | Máscara do MediaPipe em baixa resolução | Borda firme, 1,5 px para dentro (3 px no cabelo), alfa suavizado; para fio de cabelo fino, premium |
| Contorno marrom em volta do cabelo, borda lisa de "capacete" | Contorno quente fino somado à cor trazida de dentro da cabeça | Sem contorno por padrão e cor da própria gravação na borda |
| Sombra suja ao lado do rosto acima da emenda (ombro, cadeira, fundo) | A máscara da pessoa inteira subia acima da emenda | Acima da emenda só cabeça e pescoço (elipse do rosto + coluna do pescoço) |
| Close gigante colado no gráfico (cabeça subindo 500 px, olhos acima da emenda) | Gravação em pé com rosto grande presa em escala 1 para não ter faixa | A escala diminui até as regras duras caberem e as laterais recebem a extensão do fundo; se não couber, o `td novo` para |
| Faixa preta do lado da pessoa | Escala menor que a largura do quadro | O núcleo preenche as laterais com a extensão do fundo (borda da gravação esticada, desfocada e escurecida) sempre que escala x largura do vídeo fica abaixo de 1080 |
| Linha atravessando o rosto | Brilho na emenda vazando para baixo (premium) | Emenda sem brilho e atrás da cabeça recortada |
| Halo e mancha ao lado da cabeça no fundo claro | Borda do SAM, cadeira colada (premium) | `td recorte --lado-justo ...` e conferir ampliado |
| Microfone sumiu do recorte | O SAM separa o microfone (premium) | `td recorte --mic "x0,y0,x1,y1"` |
| Trilha inaudível no celular | Trilha baixa demais com ducking forte | -25 LUFS antes do ducking suave (o `td mix` já faz) |
| Vídeo termina quadros antes | Áudio mais curto que o vídeo | O mix completa até o último quadro e o render usa a duração exata |
| Retrato em meio-tom vazio | Desenho no canvas antes do quadro carregar | `DEPOIS.push(() => ...)` (os blocos já fazem) |
| Fio escondido atrás dos cartões | Elemento criado depois do fio | O núcleo reanexa o fio no fim |
| Cursor aparecendo em outra cena | Cursor fora da cena | Cursor dentro de `parte(...).r` |
| Ícone com quadrado em volta | JPG com fundo preto | PNG com alfa (`assets/icones`) |
| Palavras grudadas na linha | Espaço com a fonte do pai | Fonte aplicada no contêiner da linha também |
| Tempo do REC errado | Timecode fixo em 25 fps | O núcleo usa o fps real do vídeo |
| Gravação travando | Esticar clipe ou converter fps repetindo quadro | Render na cadência da fonte, quadro exato |
| Palavra cortada no fim do bruto | `--fim` no meio da fala ao sugerir o corte | O `td cortar` avisa; ajuste o último "manter" |
| Transcrição sem pontuação e com tempos adiantados | Lista de termos solta no contexto do modelo | O `td novo --termos` monta uma frase pontuada; passe só os termos |
| Contagem de quadros errada | `tmix` reiniciando no meio | `-reinit_filter 0` (já no render) e o `td render` confere |
| Render que não termina | Duas edições renderizando ao mesmo tempo | Uma por vez; `--pedacos 2` em máquina de 8 GB |
