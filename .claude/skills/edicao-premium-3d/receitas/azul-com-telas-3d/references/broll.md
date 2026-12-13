# B-roll

## Preferências do público (exemplo: seguros para o público americano)

Escolha o stock que mostra LITERALMENTE o alvo da frase:

| Frase sobre… | Use | Evite |
|---|---|---|
| construtor / "build for others" | obra REAL nos EUA: equipe de capacete e cinto, estrutura de madeira, casas americanas ao fundo, aérea de casa sendo construída, close de pistola de pregos | cara arrumando a própria casa (parece DIY) |
| estresse no trabalho | operário (macacão, capacete), trabalhador braçal | rapaz de escritório com cara de estudante |
| família | família americana branca, sofá, sorrindo | — |
| dono de negócio | empresário maduro de terno, confiante, com cara de dono de negócio | barista jovem / café |
| doença / consulta | homem 40+ sendo atendido (pressão, consulta) | paciente jovem que não é o público |
| lista falada ("homes, buildings, solid structures") | UMA imagem por item, em corte rápido | um plano só para a lista inteira |

O texto sobre o B-roll nunca fica em cima de rosto. Se a pessoa da imagem está onde a pilha fica:
- `pos="cima"`;
- ou `y_base` maior para descer a pilha.

Ponha o ícone da cena numa área vazia (ex.: na parede).

## Pexels sem chave de API (Claude in Chrome)

1. **Busca:** página de busca de vídeos do Pexels com `?orientation=portrait`. Retrato evita crop mole; horizontal 4K também serve, com crop central.
2. **IDs e miniaturas** pela ferramenta de JavaScript do Claude in Chrome (`javascript_tool`):
   ```js
   (() => { const out = [], seen = new Set();
     for (const a of document.querySelectorAll('a[href^="/video/"]')) {
       const m = a.getAttribute('href').match(/-(\d+)\/$/); if (!m || seen.has(m[1])) continue;
       const art = a.closest('article') || a.parentElement; const img = (art && art.querySelector('img')) || a.querySelector('img');
       seen.add(m[1]); out.push([m[1], img ? (img.currentSrc || img.src || '').split('?')[0] : '']); }
     return JSON.stringify(out); })()
   ```
   Rode várias buscas num `browser_batch`.
3. **Folha de contato** por necessidade: baixe as miniaturas `...jpeg?auto=compress&w=360`, monte uma grade com o id e a orientação, e escolha olhando.
4. **Download:** `curl -L -A "Mozilla/5.0" -o broll/<NN_Nome>/PEXELS_<id>_<slug>.mp4 <link de download do vídeo>`.
5. **ffprobe:** confira resolução, fps, duração e rotação. O `cenas.Broll` já lê a rotação.
6. **Folha 9:16 de cada clipe** (4 quadros no recorte vertical) antes de usar: conteúdo, nitidez e onde ficam os rostos em relação ao texto.

A licença Pexels permite uso comercial sem atribuição. Registre em `broll/broll.json` e `CATALOGO_BROLL.md`: id, página, autor, trecho útil, conteúdo.

## Troca de tela de aparelho (`receitas/azul-com-telas-3d/motor/extras/tela_fone.py`)

Para quando o plano é bom mas a tela está em branco ou errada (ex.: "mesmo plano, com um número de telefone na tela").
Melhor que gerar outra imagem, porque mantém o movimento real.

1. **Rastreio:** componente CLARO dentro da moldura preta, que contém o centro da tela → `minAreaRect` → 4 cantos por quadro, suavizados no tempo (gauss σ 1,2 quadro).
2. **Interface** desenhada em PIL (Segoe UI + Segoe MDL2 para os glifos quando existem; fora do Windows a Inter do acervo substitui a Segoe UI e os ícones MDL2 ficam de fora se `segmdl2.ttf` não estiver em `acervo/fontes`):
   - discador genérico com o número fictício `(555) 123-4567` (DDD 555 não existe);
   - os últimos dígitos digitados no tempo da fala, com a tecla acendendo;
   - barra de status com hora, sinal, wi-fi e bateria DENTRO da "orelha" ao lado do notch.
3. **Aplicação:** `saída = UI × pixel original`. O branco da UI reproduz o pixel original, então reflexo, granulação e luz continuam. Notch e barrinha (escuros) ficam fora da máscara e continuam os originais. Borda com erosão de 1 px + feather 0,9.
4. **Encode:** com a mesma matriz de cor do original (bt709 nos dois sentidos) e `crf 12`.
5. **Texto do B-roll em `pos="cima"`**, para não cobrir a tela.

Adapte a UI ao que a frase pede: número novo, conta bancária, endereço, app de seguro. O rastreio e a aplicação valem para qualquer tela clara.
