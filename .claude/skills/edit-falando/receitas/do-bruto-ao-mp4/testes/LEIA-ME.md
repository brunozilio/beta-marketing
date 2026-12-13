# Teste de regressão do podcast

Monta um podcast sintético com gabarito a partir de dois brutos reais de pessoas diferentes falando:
2 câmeras fechadas, 1 aberta com tarja, 1 microfone por pessoa com vazamento de -18 dB,
câmeras desencontradas (+1,3 s, -0,8 s, +2,0 s), fala sobreposta e silêncios.

```
KIT="$HOME/.edit-falando/kit"
"$KIT" py gerar_podcast_sintetico.py BRUTO_PESSOA_A.mp4 BRUTO_PESSOA_B.mov PASTA_SAIDA
# rode a receita de podcast num projeto com os arquivos de PASTA_SAIDA e depois:
"$KIT" py medir_falantes.py PASTA_DO_PROJETO PASTA_SAIDA/gabarito.json "A=id_pessoa_a,B=id_pessoa_b" [deslocamento]
```
`deslocamento` = quanto a referência do projeto começa antes do gravador (ex.: 2.0 quando só o `wide.mp4` entra).

Resultado medido (M1 Pro):
| Cenário | Sincronia | Quem fala (turnos de uma pessoa) |
|---|---|---|
| 3 câmeras + 2 microfones | exata ao centésimo | 100% (sobreposição: 72% com os dois) |
| só o plano aberto, sem microfone | n/a | 98,1% |
| 3 câmeras, sem microfone | exata ao centésimo | 99,1% |

Cadeia inteira (ingerir → cortes renderizados e conferidos) em 147 s para 84 s de material.
Conferência: sincronia imagem x som de no máximo 11 ms por plano; loudness -14,7 a -14,9 LUFS.
