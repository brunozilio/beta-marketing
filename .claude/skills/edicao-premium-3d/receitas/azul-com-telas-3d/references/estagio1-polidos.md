# Estágio 1: POLIDOS (corte, voz e cor)

O estágio 1 transforma os takes brutos em um vídeo limpo por short, sem motion. Quando a pessoa pede "só o estágio 1":
- corrigir e tirar erros;
- tirar respirações e pausas desnecessárias;
- edição polida e cor;
- cortar pela FORMA DE ONDA, nunca pelo tempo da transcrição;
- exportar para "polidos" separados por assunto.

Scripts em `receitas/azul-com-telas-3d/motor/estagio1/`. Copie para `<projeto>/_EDIT/` e rode de lá: os caminhos são
relativos ao `_EDIT`, e o `ROOT` = `<projeto>`.

## Câmera e formato (exemplo de material)

- **FX3 em S-Log3**, marcado como FULL range.
- **Gravada girada:** display-matrix rotation=90, quadro real 2160×3840. Forçar `scale` para 16:9 achata e PARECE anamórfico, mas não é: as proporções do rosto medidas são normais (confira com `squeeze_face.py`).
- **Um clipe = um roteiro** (vários takes + fala do diretor).
- **Cenários** (exemplo): sofá bege com LED ciano, sofá com blusa rosa e LED magenta, bancada com blusa rosa e janela.

## Passo a passo

1. **Áudio e transcrição:**
   - extrair 48 kHz e 16 kHz;
   - `transcribe_all.py` (ElevenLabs Scribe, chave em variável de ambiente) → `transcripts/<clipe>.json`;
   - `wordlist.py` → `wordlists/<clipe>.txt` (idx, início, fim, texto).
2. **Decupagem** (`spec.py`, modelo em `spec_exemplo.py`):
   - cada short = um clipe + `pieces` (faixas de índice de palavra na ordem de exibição);
   - melhor take de cada linha;
   - fora falsos começos, palavras erradas, "okay, keep going", fala do diretor;
   - nota do porquê em `note`.
   - **Regras de decupagem:**
     - sem sobra de palavra no início;
     - tirar o tropeço nas duas aparições;
     - nunca comer fim de palavra ou sibilante;
     - bordão perfeito;
     - o short tem que concluir o raciocínio.
3. **`cut.py`:** todo corte cai em SILÊNCIO real.
   - Regiões de som = energia 6 dB acima do ruído da sala, separadas por ≥ 30 ms de silêncio.
   - Detector de respiração: banda baixa (100–900 Hz) ≥ 6 dB abaixo da alta (2,5–9 kHz), nível entre ruído+6 e fala−24, ≥ 80 ms.
   - Margens surdas da palavra permitidas: s/f/th final até 250 ms; s/h/f inicial até 150 ms.
   - Pausas pela pontuação (`POLICY`, calibrada com `gaps.py`); não remove menos de 0,12 s (vira micro jump cut).
   - Saída: `edl.json` (intervalos f0/f1 em quadros, cortes, flags, total de quadros).
4. **`build_audio.py`:**
   - voz amostra-exata com o vídeo (f×2002 amostras a 48 kHz);
   - fades de 6 ms;
   - respirações que ficam −15 dB;
   - limiter;
   - −16 LUFS → `audio/NN_*.wav`.
5. **Cor (`grade/`), sempre aprovada em PRINTS antes de render:**
   - S-Log3 → 709 pelo CST do DaVinci, com exposição no log por cenário (ex.: −0,9 / −0,8 / −0,4 stop; rosto ~60–63%);
   - opções de 20% LUT + 20% LUT; o look aprovado foi **C = Fuji 3513 20% + La Crème Cream 20%**;
   - depois **+30% de contraste** (S-curve logística, pivô 0,5), igual em todos os takes;
   - `bake.py` assa um `.cube` por cenário (entrada P = code/1023); cópia na pasta de LUTs do Resolve;
   - ffmpeg `lut3d` precisa de caminho RELATIVO para o cube (o `C:` quebra o filtergraph).
6. **`render.py`:**
   - segmentos quadro-exatos com `-ss (f0-0.5)*1001/24000` (PSNR 53 dB contra 27 dB dos vizinhos) e o look assado;
   - concat por stream copy + voz;
   - HEVC Main10 2160×3840 (VideoToolbox no Mac, NVENC com NVIDIA, libx265 no resto);
   - o concat com copy perde as tags de cor → `-bsf:v hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1` (ou `finalize.py`).
7. **Verificação:**
   - `verify.py`: retranscreve cada short e compara com as palavras que deveriam estar, com o tempo e a distância ao corte mais perto;
   - `qa_cuts.py`: energia em toda borda de corte + espectrogramas dos cortes apertados;
   - `qa_frames.py`: quadros.
8. **`make_docs.py`:** `POLIDOS/LEIA-ME.md` + `CUTLIST.md` em português, com nomes de arquivo em inglês quando o cliente é estrangeiro. Depois `finalize.py`: tags, quadros = EDL, áudio = vídeo, loudness.

**Saída:** `POLIDOS/<tema>/NN_<Nome>.mp4` (2160×3840 HEVC 10 bits, BT.709, AAC 320k, −16 LUFS).

Esses arquivos, o `edl.json`, os `transcripts/` e os `audio/NN_*.wav` alimentam o estágio 2 (o motor azul).
