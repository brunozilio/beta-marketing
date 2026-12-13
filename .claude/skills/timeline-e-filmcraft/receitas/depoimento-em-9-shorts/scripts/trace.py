import sys, numpy as np
from build_cuts import rms
from wordtools import words
t, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
r = rms(t); sp = np.percentile(r[int((a - 8) * 100):int((b + 8) * 100)], 80)
row = "".join(" .:-=+*#%@"[min(9, int(v / sp * 10))] for v in r[int(a * 100):int(b * 100)])
print(f"{t} {a}-{b} (1 char = 10ms, '.'<10% speech level)")
for k in range(0, len(row), 100): print(f"{a + k / 100:8.2f} |{row[k:k + 100]}|")
print(" ".join(f"[{x['start']:.2f}]{x['text']}" for x in words(t) if a <= x["start"] <= b))
