# O modelo não escuta: esta é a conferência do som.
# python medir_audio.py <audio ou video> [tempos de batida separados por vírgula]
import re
import subprocess
import sys

import numpy as np

SR = 48000
f = sys.argv[1]
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("LUFS", re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r)[-1], "LRA", re.findall(r"LRA:\s+(\d+\.\d+) LU", r)[-1], "pico dBFS", re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", r)[-1])
if len(sys.argv) > 2:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, dtype=np.float32)

    def db(a):
        return round(float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)), 1)

    print("RMS em janelas de 40 ms, de -80 ms a +240 ms. Batida boa sobe 6 dB ou mais logo depois do tempo.")
    for t in map(float, sys.argv[2].split(",")):
        print(t, [db(x[int((t + k * .04) * SR):int((t + (k + 1) * .04) * SR)]) for k in range(-2, 6)])
