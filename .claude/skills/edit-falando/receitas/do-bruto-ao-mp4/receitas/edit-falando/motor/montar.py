# Junta os trechos renderizados com a mixagem e faz o arquivo final leve para postar. -> saida/<nome>.mp4
#   python <skill>/motor/montar.py NOME_v1                  final H.264 CRF 19 (x264), ~10 a 20 Mb/s
#   python <skill>/motor/montar.py NOME_v1 --videotoolbox   no Mac: codificador da Apple (mais rapido)
#   python <skill>/motor/montar.py NOME_v1 --master         tambem guarda NOME_v1_master.mp4 (qualidade maxima, pesado)
import os, sys, glob, subprocess, argparse, time
import config
import motor as M

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('nome', nargs='?', default='edit_9x16')
    ap.add_argument('--master', action='store_true', help='guarda tambem a versao sem recompressao (CRF 12)')
    ap.add_argument('--videotoolbox', action='store_true', help='Mac: usa h264_videotoolbox no lugar do x264')
    ap.add_argument('--crf', type=int, default=19)
    a = ap.parse_args()

    d = config.caminho('saida', 'trechos')
    esperados = [os.path.join(d, f't{q:05d}.mp4') for q in range(0, M.N_QUADROS, 120)]
    faltam = [os.path.basename(p) for p in esperados if not os.path.exists(p)]
    if faltam:
        raise SystemExit(f'Faltam trechos do render: {", ".join(faltam)}. Rode render.py video (ou --so).')
    mix = config.caminho('saida', 'mix.wav')
    if not os.path.exists(mix):
        raise SystemExit('saida/mix.wav nao existe: rode mix.py antes.')
    lista = os.path.join(d, 'lista.txt')
    with open(lista, 'w', encoding='utf-8') as f:
        for t in esperados: f.write(f"file '{os.path.basename(t)}'\n")
    dur = M.N_QUADROS / M.FPS
    base = [config.FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-i', mix,
            '-map', '0:v', '-map', '1:a']
    audio = ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{dur:.3f}', '-movflags', '+faststart']
    cor = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    t0 = time.time()
    if a.master:
        mst = config.caminho('saida', f'{a.nome}_master.mp4')
        subprocess.run(base + ['-c:v', 'copy'] + audio + [mst], check=True)
        print(mst, '(master)')
    out = config.caminho('saida', f'{a.nome}.mp4')
    if a.videotoolbox and config.ffmpeg_tem('h264_videotoolbox'):
        vid = ['-c:v', 'h264_videotoolbox', '-q:v', '62', '-profile:v', 'high', '-pix_fmt', 'yuv420p']
    else:
        if a.videotoolbox: print('AVISO: h264_videotoolbox nao disponivel; usando x264.')
        vid = ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-maxrate', '30M', '-bufsize', '60M',
               '-profile:v', 'high', '-pix_fmt', 'yuv420p']
    subprocess.run(base + vid + cor + audio + [out], check=True)
    tam = os.path.getsize(out)
    print(f'{out} ({len(esperados)} trechos, {tam / 1e6:.1f} MB, {tam * 8 / dur / 1e6:.1f} Mb/s, '
          f'montado em {time.time() - t0:.0f} s)')

if __name__ == '__main__':
    main()
