# Caminhos e variáveis (porta para o `motion`)

Tudo de um reel fica em `<work>/<tag>/`: `scenes.py`, `anno.json`, `track_sam.json`, `words.json`, `plate_g.mp4`,
`voice.wav`, `mix.wav`, `job.json`, `reel.ecproj`, `build.log`, `<tag>_final.mp4`. Ambiente:

| Variável | O que é | Padrão |
|---|---|---|
| `LEE_WORK` | a raiz de trabalho que contém `<tag>/` (design3.py) | a pasta dos scripts |
| `LEE_FPS` | fps da comp e da placa | 25 |
| `LEE_FONTS` / `LEE_LICENSED_FONTS=1` | pasta com as fontes licenciadas, e usar elas | `../fonts` (gratuitas parecidas; a pasta não vem com a receita) |
| `motion`, `FFMPEG` | binários para build.sh / render.sh | do PATH |
| `LEE_SRC` | pasta do bruto da palestra (`Cam A/`, `Cam B/`, `ZOOM0007/`, `REELS/`) para cut_reels.py, plate4k.py, shots_grid.py, audio_lee.py, audio_conform.py | obrigatória |
| `ADSPRO_REELS` | pasta `RENDERS/REELS` do projeto ADS PRO (`MIX/SFX`, `MIX/MUSIC`, `EDIT/`) para audio_post.py e para audio_lee.py / audio_conform.py, que o importam | obrigatória |
| `ADSPRO_SFX` / `LEE_MUSIC` | SFX e trilhas baixadas para audio_lee.py / audio_conform.py | `$ADSPRO_REELS/MIX/SFX` / `~/Downloads` |

Os scripts de corte, placa, áudio e sincronia leem as pastas dessas variáveis e param com aviso se faltar uma. A
transcrição usa a GPU quando há CUDA e cai para a CPU nos outros casos (Mac incluído).
