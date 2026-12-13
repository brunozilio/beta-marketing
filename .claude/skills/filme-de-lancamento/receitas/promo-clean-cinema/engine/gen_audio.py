#!/usr/bin/env python3
"""filme-de-lancamento: gera e prepara o áudio no ElevenLabs (voz v4, SFX, trilha). Tudo gerado, nada de banco de SFX.

Chave: ELEVENLABS_API_KEY do cofre global. Rode sempre assim (nunca imprima a chave):
    K=$(vault get global ELEVENLABS_API_KEY) $PY gen_audio.py <cmd> ...
(PY = o Python do projeto, .venv/bin/python, que tem requests, librosa, faster_whisper, soundfile.)

Comandos (rodar dentro da pasta do projeto):
    vo      audio/vo_lines.json [--voice ID] [--tag p] [--only 2,5]   -> audio/vo/p00.mp3 ...
    vocheck audio/vo                                                  -> duração, F0 e transcrição de cada take
    voproc  [--tempo 1.05]                                            -> audio/vo_proc/pNN.wav + audio/vo_words.json
    gap     audio/vo/p02b.mp3 0.5 1.3                                 -> maior silêncio entre 0,5 e 1,3 s (ex.: "iá")
    sfx     audio/sfx_list.json                                       -> audio/sfx/<nome>.mp3
    music   [--bed 52] [--pulse 22] [--resolve 14] [--key D]          -> audio/music/{bed,pulse,resolve}.mp3
"""
import os, sys, json, argparse, subprocess, glob, concurrent.futures as cf
import requests

VOICE = os.environ.get("ELEVENLABS_VOICE_ID", "")      # voz aprovada no lançamento MAGI-2 (pt-BR, grave, F0 ~100 Hz); id da conta, não vem com a skill
VOICE_ALT = os.environ.get("ELEVENLABS_VOICE_ALT_ID", "")  # voz "deep and clean" (mais aguda, F0 ~135 Hz; testada e descartada)
API = "https://api.elevenlabs.io/v1"

def key():
    k = os.environ.get("K") or os.environ.get("ELEVENLABS_API_KEY")
    if not k: sys.exit("sem chave: K=$(vault get global ELEVENLABS_API_KEY) ...")
    return k

def tts(lines, i, text, voice, out, seed=4242, ctx=True):
    if not voice: sys.exit("sem voz: defina ELEVENLABS_VOICE_ID (id da voz no ElevenLabs) ou passe --voice ID")
    body = {"text": text, "model_id": "eleven_v4", "language_code": "pt",
            "voice_settings": {"stability": 0.55, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True, "speed": 1.0},
            "seed": seed}
    if ctx:   # contexto das falas vizinhas: entonação contínua entre linhas geradas separadas
        if i: body["previous_text"] = " ".join(lines[:i])[-300:]
        if i < len(lines) - 1: body["next_text"] = " ".join(lines[i + 1:])[:300]
    r = requests.post(f"{API}/text-to-speech/{voice}?output_format=mp3_44100_192", headers={"xi-api-key": key()}, json=body, timeout=180)
    if r.status_code != 200: return f"{out} ERRO {r.status_code} {r.text[:200]}"
    open(out, "wb").write(r.content); return f"{out} ok"

def whisper():
    from faster_whisper import WhisperModel
    return WhisperModel("small", device="cpu", compute_type="int8")

def cmd_vo(a):
    lines = json.load(open(a.file)); os.makedirs("audio/vo", exist_ok=True)
    idx = [int(x) for x in a.only.split(",")] if a.only else range(len(lines))
    jobs = [(lines, i, lines[i], a.voice, f"audio/vo/{a.tag}{i:02d}{a.suffix}.mp3", a.seed) for i in idx]
    with cf.ThreadPoolExecutor(5) as ex:
        for r in ex.map(lambda j: tts(*j), jobs): print(r)

def cmd_vocheck(a):
    import librosa, numpy as np
    m = whisper()
    for f in sorted(glob.glob(f"{a.dir}/*.mp3") + glob.glob(f"{a.dir}/*.wav")):
        y, sr = librosa.load(f, sr=16000); t, _ = librosa.effects.trim(y, top_db=40)
        f0, v, _ = librosa.pyin(t, fmin=60, fmax=300, sr=sr, frame_length=1024); ff = f0[v & ~np.isnan(f0)]
        txt = " ".join(s.text for s in m.transcribe(y, language="pt")[0]).strip()
        print(f"{os.path.basename(f):12s} {len(t)/sr:5.2f}s F0 {np.median(ff) if len(ff) else 0:4.0f}Hz | {txt}")

def cmd_voproc(a):
    """Corta silêncio (deixa 30 ms antes / 80 ms depois), aperta 5 % (atempo, tom igual), 48 kHz mono, e tira
    o tempo de cada palavra com Whisper (precisão ~±100 ms: o texto entra 0-200 ms antes da fala, como na ref)."""
    import soundfile as sf, librosa
    os.makedirs("audio/vo_proc", exist_ok=True)
    src = sorted(f for f in glob.glob("audio/vo/p[0-9][0-9].mp3"))
    for f in src:
        n = os.path.basename(f)[:3]
        af = (f"silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,areverse,"
              f"silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse,atempo={a.tempo}")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", af, "-ar", "48000", "-ac", "1", f"audio/vo_proc/{n}.wav"], check=True)
    m = whisper(); out = {}
    for f in sorted(glob.glob("audio/vo_proc/p[0-9][0-9].wav")):
        y, sr = sf.read(f); y16 = librosa.resample(y.astype("float32"), orig_sr=sr, target_sr=16000)
        segs, _ = m.transcribe(y16, language="pt", word_timestamps=True)
        w = [{"w": x.word.strip(), "s": round(x.start, 3), "e": round(x.end, 3)} for s in segs for x in s.words]
        k = os.path.basename(f)[:3]; out[k] = {"dur": round(len(y) / sr, 3), "words": w}
        print(k, round(len(y) / sr, 2), " ".join(f"{x['w']}@{x['s']:.2f}" for x in w))
    json.dump(out, open("audio/vo_words.json", "w"), ensure_ascii=False, indent=1)
    print("total de fala:", round(sum(v["dur"] for v in out.values()), 2), "s")

def cmd_gap(a):
    """Maior silêncio (energia < −35 dB do pico) dentro da janela. 'IA' soletrado dá ~120 ms; 'iá' fluido ~0."""
    import librosa, numpy as np
    y, sr = librosa.load(a.file, sr=16000)
    seg = y[int(a.t0 * sr):int(a.t1 * sr)]
    e = librosa.feature.rms(y=seg, frame_length=320, hop_length=80)[0]
    thr = e.max() * 10 ** (-35 / 20); low = e < thr
    best = cur = 0
    for v in low:
        cur = cur + 1 if v else 0; best = max(best, cur)
    print(f"{a.file}: maior pausa {best * 80 / sr * 1000:.0f} ms")

def cmd_sfx(a):
    S = json.load(open(a.file)); os.makedirs("audio/sfx", exist_ok=True)
    def gen(item):
        n, (txt, d) = item
        r = requests.post(f"{API}/sound-generation?output_format=mp3_44100_192", headers={"xi-api-key": key()},
                          json={"text": txt, "duration_seconds": max(0.5, d), "prompt_influence": 0.6, "model_id": "eleven_text_to_sound_v2"}, timeout=180)
        if r.status_code != 200: return f"{n} ERRO {r.status_code} {r.text[:150]}"
        open(f"audio/sfx/{n}.mp3", "wb").write(r.content); return f"{n} ok"
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(gen, S.items()): print(r)

def cmd_music(a):
    """Três camadas separadas, montadas no mix (não um score único: os acentos dele brigam com os booms do corte).
    Duração mínima de seção no music_v1 é 3 s."""
    k = a.key
    jobs = {
        "bed": (f"Minimal cinematic ambient drone pad, one single sustained warm chord in {k}, slowly evolving analog synth texture, soft tape hiss, very subtle felt piano notes every few seconds, melancholic but hopeful, no drums, no percussion, no beat, no melody lead, no vocals, steady level, film trailer underscore", a.bed),
        "resolve": (f"Warm sustained low chord in {k} major swelling in, deep sub bass, lush slow strings and soft brass pad, emotional resolution, majestic and intimate, no drums, no percussion, no vocals, long natural fade at the end", a.resolve),
        "pulse": (f"Soft low analog synth pulse in {k}, steady eighth notes at 92 bpm, muted and warm, hopeful, very minimal, no drums, no vocals, no melody", a.pulse)}
    os.makedirs("audio/music", exist_ok=True)
    def gen(item):
        n, (p, sec) = item
        r = requests.post(f"{API}/music?output_format=mp3_44100_192", headers={"xi-api-key": key()},
                          json={"prompt": p, "music_length_ms": int(sec * 1000), "model_id": "music_v1", "force_instrumental": True}, timeout=600)
        if r.status_code != 200: return f"{n} ERRO {r.status_code} {r.text[:200]}"
        open(f"audio/music/{n}.mp3", "wb").write(r.content); return f"{n} ok"
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(gen, jobs.items()): print(r)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("vo"); p.add_argument("file"); p.add_argument("--voice", default=VOICE); p.add_argument("--tag", default="p")
    p.add_argument("--suffix", default=""); p.add_argument("--only"); p.add_argument("--seed", type=int, default=4242); p.set_defaults(f=cmd_vo)
    p = sp.add_parser("vocheck"); p.add_argument("dir", nargs="?", default="audio/vo"); p.set_defaults(f=cmd_vocheck)
    p = sp.add_parser("voproc"); p.add_argument("--tempo", type=float, default=1.05); p.set_defaults(f=cmd_voproc)
    p = sp.add_parser("gap"); p.add_argument("file"); p.add_argument("t0", type=float); p.add_argument("t1", type=float); p.set_defaults(f=cmd_gap)
    p = sp.add_parser("sfx"); p.add_argument("file"); p.set_defaults(f=cmd_sfx)
    p = sp.add_parser("music"); p.add_argument("--bed", type=float, default=52); p.add_argument("--pulse", type=float, default=22)
    p.add_argument("--resolve", type=float, default=14); p.add_argument("--key", default="D"); p.set_defaults(f=cmd_music)
    a = ap.parse_args(); a.f(a)
