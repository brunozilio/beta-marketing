"""Pico de loudness da trilha (S = janela 3 s, já com o ganho e o trecho que o mix usa) contra a voz integrada.
Régua = o short de referência aprovado (#01). Sinaliza short cuja trilha passa da régua em mais de 3 dB."""
import os, re, sys, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base as B, mix

def ebur(args, pre=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args + ["-af", pre + "ebur128=framelog=info", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    S = [float(v) for v in re.findall(r"S:\s*(-?[\d.]+)", r) if float(v) > -70]
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    return I, S

linhas = []
for n in range(1, 19):
    dur = B.n_quadros(n) / B.FPS
    voz = glob.glob(os.path.join(B.EDIT, "audio", f"{n:02d}_*.wav"))[0]
    tri = glob.glob(os.path.join(mix.MUS, f"{n:02d}_*.wav"))[0]
    d_tri = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tri],
                                 capture_output=True, text=True).stdout)
    ini = mix.inicio_auto(tri, dur, d_tri)
    g = mix.TRILHA_DB + (mix.TRILHA_REF_LUFS - mix.lufs(tri))
    Iv, _ = ebur(["-i", voz])
    Im, S = ebur(["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", tri], f"volume={g:.2f}dB,")
    smax = max(S) if S else -99
    linhas.append((n, ini, g, Iv, Im, smax))
    print(f"#{n:02d} ini {ini:5.1f}s  ganho {g:+5.1f}  voz {Iv:6.1f}  trilha I {Im:6.1f}  S máx {smax:6.1f}  "
          f"(trilha−voz: I {Im - Iv:+5.1f} / pico {smax - Iv:+5.1f})", flush=True)

ref = linhas[0]
print("\nrégua #01: pico trilha−voz", f"{ref[5] - ref[3]:+.1f} dB; média", f"{ref[4] - ref[3]:+.1f} dB")
for n, ini, g, Iv, Im, smax in linhas[1:]:
    dp, dm = (smax - Iv) - (ref[5] - ref[3]), (Im - Iv) - (ref[4] - ref[3])
    if dp > 3 or dm > 3: print(f"  #{n:02d} ACIMA da régua: pico {dp:+.1f} dB, média {dm:+.1f} dB")
print("fim")
