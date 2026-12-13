# Ficha de cenas: <nome do projeto>   (preencha ANTES de escrever o gerar.jsx; uma tabela por PARTE)

Paleta: <black_gold | white_blue | palettes/<nova>.jsx>   acento = UMA cor, com parcimônia (cursor, 1 palavra de acento por cena, vazamentos/flares, botão)
Formato: 1920x1080, comps a 30 fps (ou 60 e exportado a 30), total <s>. Áudio: <arquivo de VO ou da gravação>, json de palavras: <caminho> ({w,s,e} em s da timeline)
Gravação (se houver apresentador): <caminho>, caixa do rosto por cena (x0,y0,x1,y1 em px da tela) -> NENHUM overlay entra nessa caixa; exposição e pele intocadas.
Partes (render uma por vez): part-a <t0–t1>, part-b <t0–t1> ...   FIM = fim da última palavra falada (+ até 0,1 s), sem segurar nem congelar.

| # | t início–fim (timeline) | tema claro/escuro | texto na tela (exato, palavra por palavra) | entrada de cada elemento (typeOn+cursor / wordIn queda / wordIn mola+desfoque) | palavras herói / acento (fonte) | movimento da câmera 3D (chaves de pos/rot/dist, sai em chicote?) | vidros e assets (quadros da sequência glass, z) | eventos de SFX (t | tipo) |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.00–2.70 | claro | "Você sabia que / este vídeo foi feito" | kicker typeOn 0,045 s/letra; palavras wordIn dx46 dz40 + typeOn 0,035 | este vídeo = Host Grotesk 800 158px; foi feito = Newsreader Italic 170 | dolly 1000→1600, órbita -14°→-2°, chicote para a direita nos últimos 0,2 s | vidro PP f30 z-500, vidro fundo f10 z4200 | 0.80 tecla… |

Fontes (fixas): impacto Host Grotesk ExtraBold 800 (type(..,{w:800})); acento Newsreader Italic (serif:true, w 360-380, opsz 72); apoio Inter Tight 500-600 (w:600, small:true); mono/dados: Geist Mono ou JetBrains Mono.
Tamanhos (escala do demo): kicker serifado 64-92, título 128-196, apoio 54, palavra herói sozinha ≤200. Margens ≥120 px, zero sobreposição (qc() precisa imprimir ok).
Style frames por cena (mostre a folha, espere o ok, depois renderize): quadro herói + 2 quadros no meio do movimento + quadro do corte.
