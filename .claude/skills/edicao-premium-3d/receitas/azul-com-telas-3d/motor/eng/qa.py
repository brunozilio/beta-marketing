"""QA do render final de um short: (1) sincronia da voz contra o vídeo polido (correlação cruzada, ms);
(2) quadros soltos: trechos de 1-4 quadros entre dois cortes secos (piscada de outro take/cena);
(3) duração vídeo x áudio. uso: python qa.py NN arquivo.mp4"""
import sys, subprocess, numpy as np
import base as B

def audio(path, sr=8000, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-t", str(dur)] if dur else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)

def sincronia(n, mp4, sr=8000):
    """atraso (ms) da voz do final em relação ao polido; + = final atrasado"""
    a = audio(B.video(n), sr, 12); b = audio(mp4, sr, 12)
    m = min(len(a), len(b))
    a, b = a[:m] - a[:m].mean(), b[:m] - b[:m].mean()
    f = np.fft.rfft(a, 2 * m); g = np.fft.rfft(b, 2 * m)
    cc = np.fft.irfft(np.conj(f) * g)
    cc = np.concatenate([cc[-m + 1:], cc[:m]])
    lag = int(np.argmax(cc)) - (m - 1)
    return 1000.0 * lag / sr

def piscadas(mp4, w=108, h=192, max_q=4):
    """cortes secos = diferença do quadro anterior muito acima da vizinhança; trechos curtos entre dois cortes"""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True).stdout
    q = np.frombuffer(p, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.r_[0, np.abs(np.diff(q, axis=0)).mean(axis=(1, 2))]
    cortes = []
    for i in range(1, len(d)):
        viz = np.r_[d[max(1, i - 4):i], d[i + 1:i + 5]]
        if d[i] > 12 and d[i] > 3.0 * (np.median(viz) if len(viz) else 0) + 4: cortes.append(i)
    curtos = [(a, b) for a, b in zip(cortes, cortes[1:]) if b - a <= max_q]
    return cortes, curtos, len(q)

def eventos_roteiro(R, max_q=4):
    """sem renderizar: cortes do EDL + bordas de cena + degraus da câmera (salto isolado entre dois quadros).
    Devolve os trechos de 1-4 quadros entre dois eventos (piscadas)."""
    cam, N = R.cam, B.n_quadros(R.n)
    ev = {int(round(c * B.FPS)) for c in cam.cortes[1:-1]}
    for c in R.cenas:                                  # 1o quadro do estado novo = ceil(T*FPS) (ativo: t >= t0 - 1e-6)
        ev |= {int(np.ceil((c.t0 - 1e-6) * B.FPS)), int(np.ceil((c.t1 - 1e-6) * B.FPS))}
    J = [cam.janela(i / B.FPS) for i in range(N)]
    d = [0.0]
    for i in range(1, N):
        (x0, y0, z0), (x1, y1, z1) = J[i - 1], J[i]
        s = B.OW / (B.SW / z1)
        d.append(max(abs(x1 - x0) * s, abs(y1 - y0) * s, abs(z1 / z0 - 1) * 1080))
    for i in range(1, N):
        viz = [d[k] for k in (i - 1, i + 1) if 1 <= k < N]
        if d[i] > 25 and d[i] > 3 * min(viz + [1e9]) + 5: ev.add(i)   # min: 2 degraus colados também contam
    ev = sorted(e for e in ev if 0 < e < N)
    cob = lambda i: any(c.ativo(i / B.FPS) for c in R.cenas)          # coberto por tela cheia = invisível
    return [(a, b) for a, b in zip(ev, ev[1:]) if b - a <= max_q and not all(cob(i) for i in range(a, b))], ev

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "roteiros":
    import importlib.util, os, io, contextlib
    for n in [int(x) for x in sys.argv[2:]]:
        with contextlib.redirect_stdout(io.StringIO()):
            sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
            m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); R = m.montar()
        curtos, ev = eventos_roteiro(R)
        print(f"#{n:02d} eventos {len(ev)}" + ("" if not curtos else " | PISCADAS: " + ", ".join(
            f"{b - a}q em {a / B.FPS:.2f}s" for a, b in curtos)))
    sys.exit()

if __name__ == "__main__":
    n, mp4 = int(sys.argv[1]), sys.argv[2]
    ms = sincronia(n, mp4)
    cortes, curtos, nq = piscadas(mp4)
    print(f"#{n:02d} sincronia voz: {ms:+.1f} ms | quadros {nq} (EDL {B.n_quadros(n)}) | cortes secos {len(cortes)}")
    print("   cortes em:", " ".join(f"{c / B.FPS:.2f}" for c in cortes))
    for a, b in curtos:
        print(f"   ATENÇÃO trecho de {b - a} quadro(s) entre {a / B.FPS:.3f}s e {b / B.FPS:.3f}s")
    ok = abs(ms) <= 21 and not curtos and nq == B.n_quadros(n)
    print("   APROVADO" if ok else "   REVISAR")
