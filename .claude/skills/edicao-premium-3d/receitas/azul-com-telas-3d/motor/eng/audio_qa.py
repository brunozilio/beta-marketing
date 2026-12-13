"""QA de ÁUDIO do arquivo final (06/10, antes da entrega), por short (última versão vK):
  loudness integrado (-14 +-0,5 LUFS) e true peak (<= -1,0 dBTP), pico de amostra (clipping)
  início: sem clique no 1o quadro; fim: termina em fade (sem corte seco)
  trilha: buraco no MEIO do vídeo (janela de 1 s mais de 12 dB abaixo do corpo, com o ganho e o trecho do mix)
  efeitos: nenhum depois do fim, nenhum par colado (< 40 ms) do mesmo som; contagem por tipo
  streams: 1080x1920, 23,976 fps, h264 + aac 48 kHz estéreo, duração = quadros do EDL
uso: python audio_qa.py [NN ...]"""
import os, re, sys, io, glob, json, contextlib, subprocess, importlib.util
import numpy as np
import base as B
import mix

def ultima(n):
    vs = glob.glob(os.path.join(B.pasta(n), f"{n:02d}_*_v*.mp4"))
    return max(vs, key=lambda p: int(re.search(r"_v(\d+)\.mp4$", p).group(1)))

def montar(n):
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.montar()

def pcm(path, sr=48000, ch=1, ss=None, t=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t else []) + \
        ["-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768

def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) if len(x) else -120.0

def checar(n):
    avisos = []
    mp4 = ultima(n)
    dur = B.n_quadros(n) / B.FPS
    # streams
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4],
                                   capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next(s for s in pr["streams"] if s["codec_type"] == "audio")
    if (v["width"], v["height"]) != (1080, 1920): avisos.append(f"resolução {v['width']}x{v['height']}")
    if v["r_frame_rate"] not in ("24000/1001",): avisos.append(f"fps {v['r_frame_rate']}")
    if v["codec_name"] != "h264" or a["codec_name"] != "aac": avisos.append(f"codecs {v['codec_name']}/{a['codec_name']}")
    if int(a["sample_rate"]) != 48000 or int(a["channels"]) != 2: avisos.append(f"áudio {a['sample_rate']} Hz {a['channels']} ch")
    nq = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                             "stream=nb_read_packets", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout.strip())
    if nq != B.n_quadros(n): avisos.append(f"quadros {nq} != EDL {B.n_quadros(n)}")
    # loudness / true peak
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if abs(I + 14) > 0.5: avisos.append(f"loudness {I} LUFS")
    if tp > -1.0: avisos.append(f"true peak {tp} dBTP")
    x = pcm(mp4, ch=2).reshape(-1, 2)
    pico = 20 * np.log10(np.abs(x).max() + 1e-9)
    if pico > -0.3: avisos.append(f"pico de amostra {pico:.2f} dBFS (clipping?)")
    m = x.mean(axis=1)
    ini_db, fim_db = db(m[:int(0.02 * 48000)]), db(m[-int(0.08 * 48000):])
    if ini_db > -30: avisos.append(f"início forte ({ini_db:.0f} dB nos primeiros 20 ms: clique?)")
    if fim_db > -36: avisos.append(f"fim sem fade ({fim_db:.0f} dB nos últimos 80 ms)")
    # trilha: buraco no meio (o trecho e o ganho que o mix usa)
    R = montar(n)
    tri = glob.glob(os.path.join(mix.MUS, f"{n:02d}_*.wav"))[0]
    d_tri = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tri],
                                 capture_output=True, text=True).stdout)
    with contextlib.redirect_stdout(io.StringIO()):
        ini = getattr(R, "trilha_inicio", None)
        if ini is None: ini = mix.inicio_auto(tri, dur, d_tri)
    pre = os.path.join(B.pasta(n), "trilha_pre.wav")           # a trilha que entra no mix (introdução levantada)
    t = pcm(pre, sr=8000) if os.path.exists(pre) else pcm(tri, sr=8000, ss=ini, t=dur)
    env = np.array([db(t[int(s * 8000):int((s + 1) * 8000)]) for s in np.arange(0, dur - 1, 0.5)])
    corpo = np.percentile(env, 75)
    buracos = [round(0.5 * k, 1) for k, e in enumerate(env) if 1.0 <= 0.5 * k <= dur - 2.5 and e < corpo - 12]
    if buracos: avisos.append(f"trilha some no meio em {buracos[:6]} s (corpo {corpo:.0f} dB)")
    # efeitos
    with contextlib.redirect_stdout(io.StringIO()):
        sfx = mix.eventos(R, dur)
    tipos = {}
    for s in sfx: tipos[s[0]] = tipos.get(s[0], 0) + 1
    fora = [round(s[1], 2) for s in sfx if s[1] > dur - 0.05 or s[1] < 0]
    if fora: avisos.append(f"efeito fora do vídeo em {fora}")
    ts = sorted((s[1], s[0]) for s in sfx)
    colados = [round(t1, 2) for (t0, a0), (t1, a1) in zip(ts, ts[1:]) if a0 == a1 and t1 - t0 < 0.04]
    if colados: avisos.append(f"mesmo efeito colado (<40 ms) em {colados[:5]}")
    resumo = (f"#{n:02d} {os.path.basename(mp4)}  I {I:.1f} LUFS  TP {tp:.1f}  pico {pico:.1f}  início {ini_db:.0f} dB  "
              f"fim {fim_db:.0f} dB  trilha desde {ini:.1f}s  efeitos {dict(sorted(tipos.items()))}")
    return resumo, avisos

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or list(range(1, 19))
    for n in ns:
        resumo, avisos = checar(n)
        print(resumo)
        for a in avisos: print("     AVISO", a)
        if not avisos: print("     ok")
        sys.stdout.flush()
