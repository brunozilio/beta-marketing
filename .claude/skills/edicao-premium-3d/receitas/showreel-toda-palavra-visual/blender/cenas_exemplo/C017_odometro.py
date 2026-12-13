# C017 "Eu tenho mais de DEZ ANOS de experiência como editor de vídeos" — odômetro de 2 tambores (vidro escuro laqueado,
# algarismos em CROMO, Newsreader itálico): chega da profundidade em "00", o tambor das unidades gira 3 voltas com motion blur
# e TRAVA no "dez" (o das dezenas vira 0→1 no fim), quica; no "anos" um "+" de cromo salta ao lado e a luz varre.
# uso: C017_odometro.py OUT N LAND PLUS [frame_teste]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from cx_util import *
a = args(); OUT = a[0]; N = int(a[1]); LAND = int(a[2]); PLUS = int(a[3]); TESTE = int(a[4]) if len(a) > 4 else None
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='Standard')
sc.view_settings.exposure = -0.05
cam = camera(loc=(0, -9.0, 0.7), look=(0.25, 0, 0.0), lens=55)
R = 1.05; WD = 1.0
piv = bpy.data.objects.new('odo', None); sc.collection.objects.link(piv)
CROMO = mat_chrome('Cromo', '#EAF0FF', 0.05)
TAMB = bpy.data.materials.new('Tambor'); TAMB.use_nodes = True; b = TAMB.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = srgb('#0A1230'); b.inputs['Roughness'].default_value = 0.22; b.inputs['Metallic'].default_value = 0.2
try: b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.03
except KeyError: pass
def tambor(x, name):
    d = bpy.data.objects.new(name, None); sc.collection.objects.link(d); d.parent = piv; d.location = (x, 0, 0)
    c = cilindro(r=R, d=WD, loc=(0, 0, 0), verts=128, bevel=0.05, name=name + '_c', rot=(0, math.radians(90), 0)); c.data.materials.append(TAMB); c.parent = d
    for sgn in (-1, 1):                                                   # aros de cromo nas bordas
        t_ = toro(R=R + 0.01, r=0.035, loc=(sgn * WD / 2, 0, 0), rot=(0, math.radians(90), 0), name=name + '_aro'); t_.data.materials.append(CROMO); t_.parent = d
    for k in range(10):
        ph = -math.radians(36 * k)
        t = texto(str(k), font='Newsreader-Display-500-Italic.ttf', size=1.0, extrude=0.05, bevel=0.012)
        t.data.materials.append(CROMO); t.parent = d
        t.location = (0, -(R + 0.005) * math.cos(ph), (R + 0.005) * math.sin(ph)); t.rotation_euler = (math.radians(90) - ph, 0, 0)
    return d
dez = tambor(-0.56, 'dezenas'); uni = tambor(0.56, 'unidades')
# trilhos de cromo da janela (acima/abaixo do algarismo da frente) e o "+"
MASC = bpy.data.materials.new('Mascara'); MASC.use_nodes = True; bm_ = MASC.node_tree.nodes['Principled BSDF']
bm_.inputs['Base Color'].default_value = srgb('#060A18'); bm_.inputs['Roughness'].default_value = 0.3; bm_.inputs['Metallic'].default_value = 0.15
try: bm_.inputs['Coat Weight'].default_value = 1.0; bm_.inputs['Coat Roughness'].default_value = 0.02
except KeyError: pass
for zz in (0.8, -0.8):                                                    # máscara: só o algarismo da frente aparece na janela
    m_ = caixa((2.7, 0.16, 0.5), bevel=0.05, seg=6, name='masc'); m_.data.materials.append(MASC); m_.parent = piv; m_.location = (0, -1.16, zz)
for zz in (0.52, -0.52):
    r_ = cilindro(r=0.035, d=2.7, loc=(0, -1.26, zz), verts=32, bevel=0, name='trilho', rot=(0, math.radians(90), 0)); r_.data.materials.append(CROMO); r_.parent = piv
mais = texto('+', font='Newsreader-Display-500-Italic.ttf', size=1.6, extrude=0.08, bevel=0.015); mais.data.materials.append(CROMO); mais.parent = piv
AZ, bsA = mat_emit('Linha', '#3D6BFF', 0.0)
lin = caixa((2.3, 0.02, 0.02), bevel=0.008, seg=2, name='linha'); lin.data.materials.append(AZ); lin.parent = piv; lin.location = (0, -1.3, -0.52)
# luz
area('key', (3, -6, 5), (0, 0, 0), 5, 650, '#FFFFFF')
area('rim', (-5, 2, 2.5), (0, 0, 0), 4, 1300, '#5C8DFF')
area('rim2', (5, 2.5, -1.5), (0, 0, 0), 3, 800, '#1A4BFF')
strip('s_top', (0, -3, 6), (0, 0, 0), 10, 1.2, 12, '#FFFFFF')
strip('s_l', (-5.5, -4, 0.3), (0, 0, 0), 0.6, 7, 12, '#DDE6FF')
strip('s_r', (5.5, -3.5, 0.2), (0, 0, 0), 0.4, 7, 8, '#8FB0FF')
strip('s_low', (0, -4, -3.2), (0, 0, 0), 9, 0.5, 4, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.6, 0.4), (0, 0, 0), 0.45, 7, 34, '#FFFFFF')

def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 4
def mola(x, f=2.4, z=0.3):
    if x <= 0: return 0.0
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * x) * (math.cos(wd * x) + z * w / wd * math.sin(wd * x))
S0 = 4
for fq in range(N):
    t = fq / 24.0; e = eo(fq / 12.0)
    piv.location = (0, 6.0 * (1 - e), -0.3 * (1 - e))
    piv.rotation_euler = (math.radians(8 * (1 - e) + 3 * math.sin(t * 0.8)), 0, math.radians(-22 * (1 - e) + 7 * math.sin(t * 0.9 + 0.5) - 4))
    piv.keyframe_insert('location', frame=fq); piv.keyframe_insert('rotation_euler', frame=fq)
    # unidades: 3 voltas acelerando/freando até o 0, com quique; dezenas 0→1 nos últimos quadros
    if fq < S0: ru = 0.0
    elif fq < LAND: q = (fq - S0) / (LAND - S0); ru = -1080 * (q * q * (3 - 2 * q)) ** 0.9
    else: ru = -1080 - 14 * math.sin(min(1, (fq - LAND) / 6) * math.pi) * math.exp(-(fq - LAND) / 5)
    rd = -36 * mola((fq - (LAND - 3)) / 24.0) if fq >= LAND - 3 else 0.0
    uni.rotation_euler = (math.radians(ru), 0, 0); dez.rotation_euler = (math.radians(rd), 0, 0)
    uni.keyframe_insert('rotation_euler', frame=fq); dez.keyframe_insert('rotation_euler', frame=fq)
    s = max(0.001, mola((fq - PLUS) / 24.0, 2.6, 0.35)) if fq >= PLUS else 0.001
    mais.location = (1.72, -1.1, 0.08); mais.scale = (s, s, s); mais.rotation_euler = (math.radians(90), math.radians(-25 * (1 - min(1, s))), 0)
    mais.keyframe_insert('location', frame=fq); mais.keyframe_insert('scale', frame=fq); mais.keyframe_insert('rotation_euler', frame=fq)
kemit(bsA, 0, 0.0); kemit(bsA, LAND - 1, 0.0); kemit(bsA, LAND + 1, 6.0); kemit(bsA, LAND + 10, 2.0); kemit(bsA, N - 1, 2.0)
key(sw, 0, location=(-7, -4.6, 0.4)); key(sw, PLUS - 2, location=(-7, -4.6, 0.4)); key(sw, min(N - 1, PLUS + 14), location=(7, -4.6, 0.4))
teste_ou_render(OUT, TESTE, 0, N - 1)
