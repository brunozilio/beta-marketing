# API do roteiro.py (resumo para não abrir o motor)

Não leia `motor/letreiros.py`, `motor/cenas.py` nem `motor/documentos.py`: tudo o que o roteiro usa está aqui. O modelo comentado é `exemplo_roteiro.py`. Tempo de tudo = segundos do vídeo cortado (início da palavra em `palavras.txt`). Cores prontas: `from motor import BRANCO, ACENTO` (dourado); em cena de mesa, `C.CARVAO` e `C.OURO`.

```python
import letreiros as L
import cenas as C
import documentos as D          # só se for mudar o texto de um documento
from motor import BRANCO, ACENTO
```

## Câmera (L)

| Chamada | O que faz |
|---|---|
| `L.plano_base(o=0.5, deriva=0.03, salto=0.12, z=1.0)` | PLANO pronto do `cortes.json`. `o` = posição do rosto na largura (número, lista por plano ou `{plano: o}`); ignorado no vertical |
| `L.pan(PLANO, t, o=None, z=None, dur=1.0)` | pan lateral (`o`, dur 0,9 a 1,2) ou empurrão (`z` = zoom atual + 0,08 a 0,12, dur ~0,7). Devolve o PLANO novo; não atravessa corte |
| `L.iniciar(PLANO)` | obrigatório depois do PLANO, antes de qualquer letreiro |
| `L.rosto(t)` | `(x, y, largura, altura)` do rosto na saída 1080x1920 |
| `L.espaco_lados(t)` | px livres `(esq, dir)` entre a cabeça e as bordas |

## Letreiros (L)

| Chamada | O que faz |
|---|---|
| `L.leg_auto(t0, t1, max_palavras=3)` | legenda corrida automática da fala |
| `L.leg([(t, 'texto'), ...], fim)` | legenda escrita à mão (grafia certa, junções suas) |
| `L.forte(t0, t1, 'txt', estilo='bold', tam=150, cor=BRANCO, y=None)` | palavra que carrega o sentido; estilo `'bold'`, `'light'` ou `'serif'` |
| `L.bloco(t_ref, x, y0, [(t, 'txt', estilo, tam[, cor]), ...], fim)` | lock-up lateral; `x` = `L.ZE_X` (bloco à esquerda, câmera o=0.70), `L.ZD_X` (à direita, o=0.30) ou `None` (lado com espaço) |
| `L.heroi(t_ref, t_peq, 'linha pequena', t_grande, 'palavra', fim, entra=170, tam=250, y_base=None)` | serifa dourada ao lado do rosto entrando atrás da cabeça (plano aberto, o=0.82 a 0.87) |
| `L.capa(t_ref, t_peq, 'linha pequena' ou None, t_grande, 'palavra', fim, tam=300, sobe_y=0.0, lado='esq')` | serifa grande atrás da cabeça na altura da testa (plano fechado e vertical); alterne `lado` |
| `TECLADO = L.digita(t0, t1, '30%', tam=190, y=None, x=540)` | número digitado (som de tecla automático); mais de um: `TECLADO += L.digita(...)` |
| `L.peq(t0, t1, 'txt', y, tam=72)` | texto pequeno centralizado |
| `L.nome(t0, t1, 'Nome', cargo=None, empresa=None)` | lower third, a única coisa abaixo da boca |
| `L.ZE_X, L.ZD_X, L.ZW` | 70, 640 e 380: começo das zonas laterais e largura útil |

Zona segura: y de 240 a 1340 (exceto `L.nome`). Tamanhos de referência: legenda e `light` 56 a 72, `bold` 110 a 160, `serif` 120 a 300.

## Telas cheias (C), lista `CENAS`

| Chamada | O que faz |
|---|---|
| `C.CenaClipe(t0, t1, 'broll/nome.mp4', inicio=0.0, zoom=(1.0, 1.04), x=0.5)` | B-roll em tela cheia com a legenda por cima; clipe a 1,0x |
| `C.Cena(t0, t1, cam_kfs, [camadas], [textos])` | mesa vista de cima com documentos |
| `C.Camada(('doc', 'recibo') ou ('png', 'nome'), pose, marca_texto=[('marca', t0, dur)], z=0)` | um documento ou um PNG com fundo transparente (de `assets/` do projeto) |
| `C.pose_kf([(t, (x, y, rot_graus, escala, opac), ease), ...])` | pose animada da camada; ease `'lin'`, `'io'`, `'out'` |
| `camada.marca_mundo(t, 'marca')` | `(x, y)` de uma marca do documento na mesa, para mirar a câmera |
| `cam_kfs = [(t, (x, y, zoom), ease), ...]` | câmera da mesa: centro e zoom (mesa de 1520 x 2720 px; no exemplo, zoom de 0,90 a 1,27) |
| `C.TextoCena(t0, t1, 'txt', estilo, tam, x, y, alinh='centro', cor=C.CARVAO, anim='sobe')` | texto sobre a mesa; estilo `'bold'`, `'light'` ou `'serif'` |

## Documentos (D)

Modelos e marcas de cada um (para `marca_texto` e `marca_mundo`):

| Modelo | Marcas | Parâmetros de texto |
|---|---|---|
| `recibo` | data, numero, valor, descricao, assinatura | `marca, numero, data, pagador, valor, descricao, desfocar_valor=True` |
| `contrato` | titulo, partes, clausula, prazo, assinatura | `marca, contratante, prazo, clausula` |
| `conversa` | msg1 a msg4 | `contato, mensagens=[...], hora` |
| `planilha` | titulo, destaque, total, grafico | `titulo, linhas=[(rotulo, valor_a, valor_b)], destaque, moeda` |
| `carta` | data, assunto, trecho, assinatura | `marca, data, assunto, destinatario, corpo, trecho, assinatura` |

Texto próprio: `DOCUMENTOS = {'meu': lambda: D.recibo(valor='R$ 2.300,00')}` e `('doc', 'meu')`. Marca sempre fictícia (padrão "Empresa Exemplo"); nunca imitar banco, app ou jornal real.

## Variáveis que o roteiro define

| Variável | Valor |
|---|---|
| `PLANO` | câmera (acima) |
| `TECLADO` | lista do `L.digita` (ou `[]`) |
| `TIQUES` | instantes de tique por caractere de número (`[]` se não usar) |
| `SONS_EXTRA` | `[(vaga, t), (vaga, t, ajuste_db), (vaga, t, ajuste_db, 'inicio'|'pico'|'fim'|'estalo')]`; vagas `boom`, `riser`, `notif`, `papel` |
| `TRILHA`, `TRILHA_DB` | `'musica/trilha.wav'` ou `None`; `-10.0` |
| `DOCUMENTOS` | opcional (acima) |
| `CENAS` | lista de telas cheias (pode ser `[]`) |

Últimas linhas, sempre:
```python
CENAS = [...]
ELEMENTOS, SONS = L.finalizar([(c.t0, c.t1, getattr(c, 'manter_legenda', False)) for c in CENAS])
```
