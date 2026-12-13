"""Vídeo HDR (iPhone grava em HLG ou Dolby Vision, 10 bits, por padrão) vira SDR bt709 antes de qualquer corte
ou extração de quadro. Sem isso a pessoa sai com a cor lavada ou estourada.

Mesma cadeia do edit-falando (motor/novo_projeto.py): zscale para luz linear, tonemap hable, volta para bt709.
"""
import subprocess

import comum

_FILTROS = None

def ffmpeg_tem_filtro(nome):
    global _FILTROS
    if _FILTROS is None:
        try:
            _FILTROS = subprocess.run([comum.FFMPEG, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        except Exception:
            _FILTROS = ''
    return f' {nome} ' in _FILTROS

def e_hdr(stream_video):
    trc = (stream_video.get('color_transfer') or '').lower()
    return trc in ('arib-std-b67', 'smpte2084')

def filtros_sdr(stream_video):
    """Lista de filtros para pôr no começo do -vf (vazia quando o vídeo já é SDR)."""
    if not e_hdr(stream_video):
        return []
    if ffmpeg_tem_filtro('zscale') and ffmpeg_tem_filtro('tonemap'):
        print('vídeo HDR (' + stream_video.get('color_transfer', '') + '): convertendo as cores para o padrão normal (SDR)')
        return ['zscale=t=linear:npl=100', 'format=gbrpf32le', 'zscale=p=bt709',
                'tonemap=hable:desat=0', 'zscale=t=bt709:m=bt709:r=tv', 'format=yuv420p']
    comum.avisar('o vídeo é HDR e o ffmpeg do kit não converte as cores: elas podem sair lavadas. '
                 'Peça ao Claude: "repara o kit" (kit reparar)')
    return []

# marca a saída como bt709 (o que ela é depois da conversão)
COR_SAIDA = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
