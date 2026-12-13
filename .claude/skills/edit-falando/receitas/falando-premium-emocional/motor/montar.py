# Junta os trechos renderizados com a mixagem. -> saida/<nome>.mp4
#   python <skill>/motor/montar.py NOME_DO_ARQUIVO_v1
import os, sys, glob, subprocess
import config
import motor as M

def main():
    nome = sys.argv[1] if len(sys.argv) > 1 else 'edit_9x16'
    d = config.caminho('saida', 'trechos')
    trechos = sorted(glob.glob(os.path.join(d, 't*.mp4')))
    lista = os.path.join(d, 'lista.txt')
    with open(lista, 'w', encoding='utf-8') as f:
        for t in trechos: f.write(f"file '{os.path.basename(t)}'\n")
    out = config.caminho('saida', f'{nome}.mp4')
    dur = M.N_QUADROS / M.FPS            # duracao exata do bruto (-shortest cortava 4 quadros pelo fim do AAC)
    subprocess.run([config.FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista,
                    '-i', config.caminho('saida', 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'apad', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{dur:.4f}',
                    '-movflags', '+faststart', out], check=True)
    print(out, f'({len(trechos)} trechos)')

if __name__ == '__main__':
    main()
