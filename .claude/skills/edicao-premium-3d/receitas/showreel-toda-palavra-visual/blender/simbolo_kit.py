# Símbolo oficial do kit em VIDRO no estilo do SITE (6 pílulas separadas, núcleo azul) — substitui o "cubo" em todos os v3.
# Sempre em rotação 3D (balanço contínuo em Y/Z + leve inclinação), RGBA 1080x1080 para o motor.
# uso: blender -b -P simbolo_kit.py -- OUT [frame_teste|-] N LAND LIGHT [S0 S1]
#   LAND  = quadro em que as pílulas terminam de chegar (0 = já começa montado)
#   LIGHT = quadro do acendimento forte (drop)
#   S0,S1 = janela do giro de 360° (opcional)
import sys, math, bpy
from mathutils import Vector
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
TESTE = int(a[1]) if len(a) > 1 and a[1] != '-' else None
N = int(a[2]) if len(a) > 2 else 48; LAND = int(a[3]) if len(a) > 3 else 10; LIGHT = int(a[4]) if len(a) > 4 else LAND
S0 = int(a[5]) if len(a) > 5 else -1; S1 = int(a[6]) if len(a) > 6 else -1; OFF = int(a[7]) if len(a) > 7 else 0   # OFF: continua o balanço de outra sequência
sc = setup(res=(1080, 1080), spp=96, n=N, transp_glass=False, view='Standard')
sc.view_settings.exposure = -0.15
piv, pecas, EM = simbolo_vidro(largura=2.6, nucleo=1.6)
# luz do site: softboxes só nos reflexos + contra-luz azul
strip('SB_TOP', (0, -1.5, 9), (0, 0, 0), 14, 4, 16, '#D9E6FF')
strip('SB_LEFT', (-9, -2, 2), (0, 0, 0), 3, 10, 14, '#4073FF')
strip('SB_RIGHT', (9, -1, 1), (0, 0, 0), 3, 10, 10, '#8CB3FF')
strip('SB_KEY', (-5, -7, 6), (0, 0, 0), 5, 3, 22, '#FFFFFF')
area('back', (0, 7, 3.0), (0, 0, 0), 4, 500, '#1A4BFF')
sw = strip('sweep', (-7, -5, 0.4), (0, 0, 0), 0.3, 9, 50, '#FFFFFF')
camera(loc=(0, -9.2, 0.6), look=(0, 0, 0), lens=55)
# chegada: pílulas vindo da profundidade linha a linha (como no site) até LAND
def eo(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 4
for i, o in enumerate(pecas):
    base = o.location.copy(); linha = i // 2
    if LAND <= 0:
        continue
    t0 = max(0, LAND - 16) + linha * 2 + (i % 2); dur = max(6, LAND - t0)
    for f in range(0, N):
        p = eo((f - t0) / dur) if f >= t0 else 0.0
        sp = p + 0.08 * math.sin(p * math.pi) * (1 - p) * 3 if p < 1 else 1.0
        o.location = base + Vector((0, 7.0 * (1 - sp), (1 - sp) * (0.9 - linha * 0.9)))
        o.rotation_euler = (math.radians(70 * (1 - sp)), math.radians((-1) ** i * 35 * (1 - sp)), 0)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
# rotação 3D SEMPRE: balanço contínuo em Z (±28°) e X (±9°) + giro de 360° opcional
for f in range(0, N):
    t = (f + OFF) / 24.0
    yaw = math.radians(-28 * math.sin(t * 1.15 + 0.4)); pitch = math.radians(6 + 9 * math.sin(t * 0.8 + 1.1)); roll = math.radians(3 * math.sin(t * 0.6))
    if S0 >= 0 and S1 > S0:
        q = min(max((f - S0) / (S1 - S0), 0), 1); q = q * q * (3 - 2 * q); yaw += 2 * math.pi * q
    piv.rotation_euler = (pitch, roll, yaw); piv.keyframe_insert('rotation_euler', frame=f)
# núcleo: apagado na chegada, ACENDE no LIGHT, assenta; pulso no giro
def em(f, v):
    EM.inputs[1].default_value = v; EM.inputs[1].keyframe_insert('default_value', frame=max(0, min(N - 1, f)))
if LIGHT >= 0:
    em(0, 0.5); em(LIGHT - 1, 0.6); em(LIGHT, 4.0); em(LIGHT + 8, 1.7); em(N - 1, 1.7)
else:
    em(0, 1.7); em(N - 1, 1.7)
if S0 >= 0: em((S0 + S1) // 2, 3.0); em(S1 + 4, 1.7)
LS = LIGHT if LIGHT >= 0 else (S0 if S0 >= 0 else 0)
key(sw, max(0, LS), location=(-7, -5, 0.4)); key(sw, min(N - 1, LS + 16), location=(7, -5, 0.4))
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
