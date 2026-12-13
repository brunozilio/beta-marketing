#!/usr/bin/env python3
"""vtools: transforma um video em imagens com timecode + dados, para o agente "assistir" lendo as imagens.
Saidas em $OUT (padrao ./estudo). Precisa de ffmpeg/ffprobe no PATH; transcribe precisa de faster-whisper.
Tempos aceitam segundos (83.5) ou mm:ss(.ms) (1:23.5).

  info   VIDEO                               fps nativo, resolucao, duracao
  sheet  VIDEO [passo=2] [ini] [fim]          folhas de contato 5x4 (1 quadro a cada <passo> s) -> sheets/
  strip  VIDEO nome ini dur [fps] [cols=6] [larg=320]
                                              TODOS os quadros do trecho numa grade, cada um com timecode
                                              + n do quadro -> strips/<nome>.jpg ; dur "10q" = 10 quadros ;
                                              fps vazio ("") = nativo
  still  VIDEO t1 [t2 ...]                    prints em resolucao cheia -> prints/
  frames VIDEO ini dur                        cada quadro do trecho como arquivo solto -> frames/ (dur "10q" ok)
  cuts   VIDEO [limiar=9]                     cortes (scdet) + ritmo -> <video>.cortes.json
  cor    VIDEO t x0,y0,x1,y1                  cor (hex, mediana) de uma regiao; coordenadas em fracao 0-1
  transcribe VIDEO [idioma=auto]              fala com tempo por palavra (faster-whisper) -> <video>.transcricao.json
"""
import json, os, re, shutil, subprocess, sys
from fractions import Fraction
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = Path(os.environ.get("OUT", "estudo"))
FONTES = ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
          os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "consola.ttf")]

def sec(x):
    s = 0.0
    for p in str(x).split(":"):
        s = s * 60 + float(p)
    return s

def hw():
    if shutil.which("nvidia-smi"):
        return ["-hwaccel", "cuda"]
    if sys.platform == "darwin":
        return ["-hwaccel", "videotoolbox"]
    return []

def ff(args):
    """Roda o ffmpeg decodificando na GPU; se falhar, repete na CPU."""
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    r = subprocess.run(base + hw() + args, capture_output=True)
    if r.returncode and hw():
        r = subprocess.run(base + args, capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode(errors="replace"))
    return r

def rotulo(texto, tam):
    fonte = next((f for f in FONTES if Path(f).exists()), None)
    arq = ":fontfile='" + fonte.replace(":", "\\:") + "'" if fonte else ""
    return f"drawtext=text='{texto}':x=5:y=5:fontsize={tam}:fontcolor=yellow:box=1:boxcolor=black@0.75{arq}"

def probe(v):
    j = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate,avg_frame_rate:format=duration", "-of", "json", v],
        capture_output=True, text=True, check=True).stdout)
    s = j["streams"][0]
    fps = s["r_frame_rate"]
    if Fraction(fps) > 121 and s.get("avg_frame_rate", "0/0") != "0/0":  # celular com fps variavel
        fps = s["avg_frame_rate"]
    return {"fps": fps, "fps_decimal": round(float(Fraction(fps)), 3), "largura": s["width"],
            "altura": s["height"], "duracao_s": round(float(j["format"]["duration"]), 3)}

def sheet(v, passo="2", ini=None, fim=None):
    od = OUT / "sheets"
    od.mkdir(parents=True, exist_ok=True)
    taxa = 1 / Fraction(str(passo))
    corte = []
    if ini is not None:
        corte += ["-ss", str(sec(ini))]
    if fim is not None:
        corte += ["-t", str(sec(fim) - sec(ini or 0))]
    lab = rotulo(r"%{pts\:hms}", 18)
    vf = f"fps={taxa.numerator}/{taxa.denominator},scale=384:-2,{lab},tile=5x4:padding=4:color=black"
    nome = Path(v).stem + (f"_{sec(ini):g}s" if ini is not None else "")
    ff(corte + ["-copyts", "-i", v, "-an", "-vf", vf, "-q:v", "3", str(od / f"{nome}_%03d.jpg")])
    print(od, "->", len(list(od.glob(f"{nome}_*.jpg"))), "folhas (20 quadros cada)")

def quadros(v, dur, fps=None):
    """dur em segundos ou "Nq" (N quadros) -> (segundos, n de quadros, fps)"""
    if not fps or fps in ("0", "nativo"):
        fps = probe(v)["fps"]
    if str(dur).endswith("q"):
        n = int(str(dur)[:-1])
        return float(n / Fraction(fps)) + 0.0005, n, fps
    dur = sec(dur)
    return dur, max(1, round(dur * Fraction(fps))), fps

def strip(v, nome, ini, dur, fps=None, cols="6", larg="320"):
    dur, n, fps = quadros(v, dur, fps)
    cols = int(cols)
    linhas = -(-n // cols)
    if n > 90:
        print(f"aviso: {n} quadros numa tira so; divida em trechos menores para ler melhor", file=sys.stderr)
    od = OUT / "strips"
    od.mkdir(parents=True, exist_ok=True)
    lab = rotulo(r"%{pts\:hms} f%{eif\:n\:d}", 15)
    vf = f"fps={fps},select='lt(n,{n})',scale={larg}:-2,{lab},tile={cols}x{linhas}:padding=3:color=black"
    out = od / f"{nome}.jpg"
    ff(["-ss", str(sec(ini)), "-t", f"{dur:.4f}", "-copyts", "-i", v, "-an", "-vf", vf,
        "-frames:v", "1", "-q:v", "3", str(out)])
    print(out, f"({n} quadros a {fps} fps)")

def still(v, *ts):
    od = OUT / "prints"
    od.mkdir(parents=True, exist_ok=True)
    for t in map(sec, ts):
        m, s = divmod(t, 60)
        out = od / f"{Path(v).stem}_{int(m):02d}m{s:06.3f}s.jpg"
        ff(["-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-q:v", "2", str(out)])
        print(out)

def frames(v, ini, dur):
    ini = sec(ini)
    _, n, _ = quadros(v, dur)
    od = OUT / "frames" / f"{Path(v).stem}_{ini:.3f}s"
    od.mkdir(parents=True, exist_ok=True)
    ff(["-ss", f"{ini:.3f}", "-i", v, "-an", "-fps_mode", "passthrough", "-frames:v", str(n),
        "-q:v", "2", str(od / "%05d.jpg")])
    print(od, "->", len(list(od.glob("*.jpg"))), "quadros")

def cuts(v, limiar="9"):
    d = probe(v)["duracao_s"]
    r = ff(["-i", v, "-an", "-vf", f"scale=320:-2,scdet=threshold={limiar}:sc_pass=0,metadata=print:file=-",
            "-f", "null", "-"])
    ts = [float(x) for x in re.findall(r"lavfi\.scd\.time=([\d.]+)", r.stdout.decode(errors="replace"))]
    b = [0.0] + ts + [d]
    planos = sorted(y - x for x, y in zip(b, b[1:]) if y - x > 0.04)
    res = {"duracao_s": d, "cortes": len(ts), "cortes_por_min": round(len(ts) / (d / 60), 1),
           "plano_medio_s": round(sum(planos) / len(planos), 2),
           "plano_mediano_s": round(planos[len(planos) // 2], 2),
           "cortes_em_cada_minuto": [sum(int(t // 60) == m for t in ts) for m in range(int(d // 60) + 1)],
           "tempos_dos_cortes": ts}
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{Path(v).stem}.cortes.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(out, {k: res[k] for k in ("cortes", "cortes_por_min", "plano_medio_s", "plano_mediano_s")})

def cor(v, t, caixa):
    x0, y0, x1, y1 = map(float, caixa.split(","))
    vf = f"crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},scale=48:48:flags=area,format=rgb24"
    px = ff(["-ss", f"{sec(t):.3f}", "-i", v, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"]).stdout
    trios = [px[i:i + 3] for i in range(0, len(px) - 2, 3)]
    med = [sorted(p[c] for p in trios)[len(trios) // 2] for c in range(3)]
    print("#%02X%02X%02X" % tuple(med), "(mediana da regiao)")

def transcribe(v, idioma="auto"):
    import site
    pastas = getattr(site, "getsitepackages", lambda: [])() + [site.getusersitepackages()]
    for sp in pastas:
        for sub in ("cublas", "cudnn"):
            d = os.path.join(sp, "nvidia", sub, "bin")
            if os.path.isdir(d):
                if hasattr(os, "add_dll_directory"):
                    os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    import ctranslate2
    from faster_whisper import WhisperModel
    gpu = ctranslate2.get_cuda_device_count() > 0
    m = WhisperModel("large-v3" if gpu else "medium", device="cuda" if gpu else "cpu",
                     compute_type="float16" if gpu else "int8")
    segs, info = m.transcribe(v, language=None if idioma == "auto" else idioma, word_timestamps=True)
    print("idioma:", info.language, "| GPU" if gpu else "| CPU", flush=True)
    res = []
    for s in segs:
        res.append({"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(),
                    "palavras": [{"p": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2)}
                                 for w in s.words]})
        print(f"{s.start:8.2f}  {s.text.strip()}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{Path(v).stem}.transcricao.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out)

CMDS = {"info": lambda v: print(json.dumps(probe(v), indent=1)), "sheet": sheet, "strip": strip, "still": still,
        "frames": frames, "cuts": cuts, "cor": cor, "transcribe": transcribe}

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in CMDS:
        sys.exit(__doc__)
    CMDS[sys.argv[1]](*sys.argv[2:])
