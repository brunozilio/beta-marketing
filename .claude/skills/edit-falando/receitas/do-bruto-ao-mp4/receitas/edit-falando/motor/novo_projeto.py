# Cria a pasta de um projeto novo e NORMALIZA o video de entrada (.mp4, .mov, .m4v, .mkv).
#   python <skill>/motor/novo_projeto.py "caminho/do/bruto.mov" "caminho/da/pasta_do_projeto" [--fps 30] [--manter-fps]
# O que a normalizacao faz (para video de celular nao dar problema depois):
#   - fps constante (celular grava com fps variavel); acima de 30 fps vira a metade (60 -> 30), salvo --manter-fps
#   - rotacao aplicada (video "deitado" no arquivo com marca de rotacao vira a imagem certa)
#   - audio alinhado com o video (no .MOV do iPhone o audio comeca alguns quadros depois)
#   - HDR (HLG/PQ do iPhone) convertido para SDR, cor bt709
#   - mesma duracao de audio e video; H.264 com quadro-chave a cada 2 s (leitura rapida)
# Saida: pasta_do_projeto/src/bruto.mp4, src/entrada.json (o que foi encontrado e feito), roteiro.py (modelo), video.json
import os, sys, json, shutil, subprocess, argparse, time
from fractions import Fraction

PADROES = [Fraction(24000, 1001), Fraction(24), Fraction(25), Fraction(30000, 1001), Fraction(30),
           Fraction(50), Fraction(60000, 1001), Fraction(60)]
EXTENSOES = ('.mp4', '.mov', '.m4v', '.mkv', '.avi', '.webm', '.mts')

def _frac(s):
    try:
        n, d = s.split('/'); n, d = int(n), int(d)
        return Fraction(n, d) if d else None
    except Exception:
        return None

def sondar(ffprobe, entrada):
    r = subprocess.run([ffprobe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', entrada],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'Nao consegui ler o video: {entrada}\n{r.stderr.strip()[:300]}')
    return json.loads(r.stdout)

def rotacao(v):
    for sd in v.get('side_data_list', []) or []:
        if 'rotation' in sd:
            try: return int(round(float(sd['rotation'])))
            except Exception: pass
    try: return int(v.get('tags', {}).get('rotate', 0))
    except Exception: return 0

def fps_alvo(v, pedido, manter):
    if pedido:
        return Fraction(pedido).limit_denominator(1001)
    avg, rfr = _frac(v.get('avg_frame_rate', '')), _frac(v.get('r_frame_rate', ''))
    media = avg or rfr or Fraction(30)
    # fps variavel (celular): a media cai abaixo do fps nominal quando o aparelho pula quadros;
    # o nominal (r_frame_rate) e a cadencia certa, se for um valor de camera
    if avg and rfr and abs(float(avg) - float(rfr)) > 0.01 * float(rfr) and 20 <= float(rfr) <= 61:
        media = rfr
    if not manter and float(media) > 31:
        media = media / 2
    return min(PADROES, key=lambda p: abs(float(p) - float(media)))

def main():
    ap = argparse.ArgumentParser(description='Cria o projeto e normaliza o video de entrada.')
    ap.add_argument('entrada'); ap.add_argument('pasta')
    ap.add_argument('--fps', help='fps de saida (ex.: 30). Padrao: o do video, e metade se passar de 30')
    ap.add_argument('--manter-fps', action='store_true', help='nao reduz 50/60 fps para 25/30')
    ap.add_argument('--refazer', action='store_true', help='normaliza de novo mesmo se src/bruto.mp4 ja existir')
    a = ap.parse_args()

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    pasta = os.path.abspath(a.pasta)
    os.environ['EDIT_PROJETO'] = pasta
    for d in ('src', 'musica', 'sfx', 'assets', 'broll', 'saida', 'teste', 'roto'):
        os.makedirs(os.path.join(pasta, d), exist_ok=True)
    import config
    FF, FP = config.FF, config.FFPROBE

    entrada = os.path.abspath(a.entrada)
    if not os.path.exists(entrada):
        raise SystemExit(f'Arquivo nao encontrado: {entrada}')
    if os.path.splitext(entrada)[1].lower() not in EXTENSOES:
        print(f'AVISO: extensao {os.path.splitext(entrada)[1]} nao testada; vou tentar mesmo assim.')

    destino = os.path.join(pasta, 'src', 'bruto.mp4')
    info_path = os.path.join(pasta, 'src', 'entrada.json')
    if os.path.exists(destino) and not a.refazer:
        print('src/bruto.mp4 ja existe (use --refazer para normalizar de novo).')
    else:
        p = sondar(FP, entrada)
        vs = [s for s in p['streams'] if s.get('codec_type') == 'video' and
              not (s.get('disposition') or {}).get('attached_pic')]
        aus = [s for s in p['streams'] if s.get('codec_type') == 'audio']
        if not vs: raise SystemExit('O arquivo nao tem video.')
        v = vs[0]; au = aus[0] if aus else None
        rot = rotacao(v)
        w, h = int(v['width']), int(v['height'])
        if abs(rot) % 180 == 90: w, h = h, w
        fps = fps_alvo(v, a.fps, a.manter_fps)
        avg, rfr = _frac(v.get('avg_frame_rate', '')), _frac(v.get('r_frame_rate', ''))
        vfr = bool(avg and rfr and abs(float(avg) - float(rfr)) > 0.01 * float(rfr))
        dur_v = float(v.get('duration') or p['format'].get('duration') or 0)
        v0 = float(v.get('start_time') or 0)
        a0 = float(au.get('start_time') or 0) if au else 0.0
        desloc = a0 - v0                                   # > 0: audio comeca depois do video
        trc = (v.get('color_transfer') or '').lower()
        hdr = trc in ('arib-std-b67', 'smpte2084')
        avisos = []

        vf = ['setpts=PTS-STARTPTS']
        if hdr:
            if config.ffmpeg_tem_filtro('zscale') and config.ffmpeg_tem_filtro('tonemap'):
                vf += ['zscale=t=linear:npl=100', 'format=gbrpf32le', 'zscale=p=bt709',
                       'tonemap=hable:desat=0', 'zscale=t=bt709:m=bt709:r=tv']
            else:
                avisos.append('video HDR e o ffmpeg nao tem zscale/tonemap: as cores podem sair lavadas')
        # largura e altura pares (H.264 4:2:0)
        vf += [f'fps={fps.numerator}/{fps.denominator}', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', 'format=yuv420p']

        cmd = [FF, '-v', 'error', '-nostats', '-y', '-i', entrada]
        if au:
            af = ['asetpts=PTS-STARTPTS']
            if desloc > 0.0005: af.append(f'adelay=delays={int(round(desloc * 1000))}:all=1')
            elif desloc < -0.0005: af += [f'atrim=start={-desloc:.4f}', 'asetpts=PTS-STARTPTS']
            af += ['aresample=48000', 'apad']
            canais = int(au.get('channels') or 2)
            cmd += ['-map', '0:v:0', '-map', '0:a:0', '-af', ','.join(af)]
            if canais > 2: cmd += ['-ac', '2']
        else:
            avisos.append('o video nao tem audio: criei uma faixa muda (sem fala nao ha legenda nem corte)')
            cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-map', '0:v:0', '-map', '1:a:0']
        g = int(round(float(fps) * 2))
        cmd += ['-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', str(g),
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:a', 'aac', '-b:a', '320k', '-t', f'{dur_v:.3f}', '-movflags', '+faststart', destino]
        print(f'Normalizando {os.path.basename(entrada)}: {w}x{h}, {float(avg or 0):.3f} fps'
              f'{" (variavel)" if vfr else ""} -> {float(fps):.3f} fps constante'
              f'{", rotacao " + str(rot) + " graus aplicada" if rot else ""}'
              f'{", HDR para SDR" if hdr else ""}'
              f'{f", audio alinhado ({desloc * 1000:+.0f} ms)" if au and abs(desloc) > 0.0005 else ""}', flush=True)
        t0 = time.time()
        r = subprocess.run(cmd)
        if r.returncode != 0 or not os.path.exists(destino):
            raise SystemExit('A normalizacao falhou (veja a mensagem do ffmpeg acima).')
        dt = time.time() - t0
        info = {'entrada': entrada, 'largura': w, 'altura': h, 'rotacao': rot, 'fps_entrada': str(avg),
                'fps_variavel': vfr, 'fps_saida': str(fps), 'hdr': hdr, 'audio': bool(au),
                'audio_deslocamento_ms': round(desloc * 1000, 1), 'duracao_s': round(dur_v, 3),
                'segundos_para_normalizar': round(dt, 1), 'avisos': avisos}
        json.dump(info, open(info_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for x in avisos: print('AVISO:', x)
        print(f'normalizado em {dt:.1f} s')

    modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roteiro_modelo.py')
    alvo = os.path.join(pasta, 'roteiro.py')
    if not os.path.exists(alvo):
        shutil.copy2(modelo, alvo)
    os.chdir(pasta)
    config.SRC = config.fonte_atual()
    v = config.info_video(config.SRC_ORIGINAL)
    W, H = v['largura'], v['altura']
    forma = 'horizontal' if W > H * 1.05 else ('vertical' if H > W * 1.05 else 'quadrado')
    print(f"projeto: {pasta}\nvideo: {W}x{H} ({forma}) @ {float(v['fps']):.3f} fps, {v['quadros']} quadros "
          f"({v['quadros'] / float(v['fps']):.1f} s)")
    if forma != 'horizontal':
        print('Video vertical ou quadrado: a camera virtual usa so zoom e deriva lenta (sem pans laterais).')
    print('Modo da maquina:', config.MODO)

if __name__ == '__main__':
    main()
