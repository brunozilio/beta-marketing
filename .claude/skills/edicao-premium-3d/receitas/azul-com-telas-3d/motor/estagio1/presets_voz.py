# Presets de voz de estudio (sem), aplicados sobre a voz limpa no DaVinci (Voice Isolation + Leveler).
# python presets_voz.py entrada.wav pasta_saida [segundos]
import json, subprocess, sys
P = {
 '1_Natural_limpo':   "highpass=f=80,equalizer=f=300:t=q:w=1.0:g=-1.5,equalizer=f=4000:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,"
                      "acompressor=threshold=-24dB:ratio=2:attack=12:release=180:knee=6:makeup=2dB",
 '2_Podcast_quente':  "highpass=f=70,lowshelf=f=180:g=3:t=q:w=0.7,equalizer=f=350:t=q:w=1.2:g=-2.5,equalizer=f=3500:t=q:w=1.0:g=1.5,"
                      "highshelf=f=10000:g=-1.5:t=q:w=0.7,deesser=i=0.4:m=0.5:f=0.5,"
                      "acompressor=threshold=-22dB:ratio=3:attack=10:release=150:knee=4:makeup=3dB",
 '3_Locutor_radio':   "highpass=f=60,equalizer=f=120:t=q:w=0.9:g=4,equalizer=f=320:t=q:w=1.3:g=-3,equalizer=f=5000:t=q:w=1.0:g=3,"
                      "highshelf=f=12000:g=2:t=q:w=0.7,deesser=i=0.5:m=0.5:f=0.5,"
                      "acompressor=threshold=-26dB:ratio=4:attack=5:release=100:knee=3:makeup=4dB,"
                      "acompressor=threshold=-14dB:ratio=6:attack=2:release=60:knee=2:makeup=1dB",
 '4_Estudio_broadcast': "highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3000:t=q:w=1.0:g=2,highshelf=f=11000:g=3:t=q:w=0.7,"
                      "deesser=i=0.45:m=0.5:f=0.5,asplit=2[d][c];[c]acompressor=threshold=-34dB:ratio=8:attack=3:release=120:makeup=8dB[cc];"
                      "[d][cc]amix=inputs=2:weights='1 0.6':normalize=0,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150:knee=4",
}
src, out = sys.argv[1], sys.argv[2]
dur = ['-t', sys.argv[3]] if len(sys.argv) > 3 else []
def run(af, dst):
    fc = f"[0:a]aresample=48000,{af}"
    meas = subprocess.run(['ffmpeg', '-hide_banner', *dur, '-i', src, '-filter_complex', fc + ",loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *dur, '-i', src, '-filter_complex', fc + "," + ln, *(['-c:a', 'aac', '-b:a', '256k'] if dst.endswith('.m4a') else ['-c:a', 'pcm_s24le']), dst], check=True)
for k, af in P.items():
    run(af, f"{out}/{k}.{'m4a' if dur else 'wav'}"); print(k, flush=True)
