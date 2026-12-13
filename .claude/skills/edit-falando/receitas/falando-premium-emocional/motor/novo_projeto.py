# Cria a pasta de um projeto novo a partir do video bruto 16:9.
#   python <skill>/motor/novo_projeto.py ~/videos/bruto.mp4 ~/edits/nome_do_projeto
import os, sys, shutil

def main():
    src, pasta = sys.argv[1], sys.argv[2]
    for d in ('src', 'musica', 'sfx', 'assets', 'saida', 'teste', 'roto'):
        os.makedirs(os.path.join(pasta, d), exist_ok=True)
    destino = os.path.join(pasta, 'src', 'bruto.mp4')
    if not os.path.exists(destino):
        shutil.copy2(src, destino)
    modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roteiro_modelo.py')
    alvo = os.path.join(pasta, 'roteiro.py')
    if not os.path.exists(alvo):
        shutil.copy2(modelo, alvo)
    os.chdir(pasta)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import config
    v = config.info_video()
    print(f"projeto: {pasta}\nvideo: {v['largura']}x{v['altura']} @ {float(v['fps']):.3f} fps, {v['quadros']} quadros "
          f"({v['quadros'] / float(v['fps']):.1f} s)")

if __name__ == '__main__':
    main()
