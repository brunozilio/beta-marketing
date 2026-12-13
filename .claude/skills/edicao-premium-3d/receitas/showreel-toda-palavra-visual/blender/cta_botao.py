# CTA de ANÚNCIO (C002/C003): botão de vidro em cápsula com núcleo azul aceso e seta para baixo; aparece com mola,
# é PRESSIONADO no clique (afunda, pisca), a seta quica; pulso final no "lá".
# uso: cta_botao.py OUT N APARECE CLIQUE PULSO [frame_teste]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from cx_util import *
a = args(); OUT = a[0]; N = int(a[1]); AP = int(a[2]); CL = int(a[3]); PU = int(a[4]); TESTE = int(a[5]) if len(a) > 5 else None
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='Standard')
cam = camera(loc=(0, -8.6, 0.9), look=(0, 0, 0.0), lens=58)
bt = bpy.data.objects.new('botao', None); sc.collection.objects.link(bt)
casca = caixa((4.0, 0.6, 1.04), bevel=0.5, seg=16, name='casca'); casca.data.materials.append(mat_glass(tint='#E4ECFF', rough=0.03, ior=1.45)); casca.parent = bt
m, bsdf = mat_azul('Nucleo', 0.9, 0.2)
nuc = caixa((3.66, 0.22, 0.74), bevel=0.36, seg=12, name='nucleo'); nuc.data.materials.append(m); nuc.parent = bt
# seta (haste + ponta) em branco aceso, à direita
sm, bs = mat_emit('seta', '#FFFFFF', 3.0)
seta = bpy.data.objects.new('seta', None); sc.collection.objects.link(seta); seta.parent = bt; seta.location = (1.38, -0.2, 0)
h = caixa((0.07, 0.07, 0.42), bevel=0.03, seg=4, name='haste'); h.data.materials.append(sm); h.parent = seta; h.location = (0, 0, 0.04)
for sg in (1, -1):
    p = caixa((0.07, 0.07, 0.24), bevel=0.03, seg=4, name='ponta'); p.data.materials.append(sm); p.parent = seta
    p.location = (0.075 * sg, 0, -0.1); p.rotation_euler = (0, math.radians(45 * sg), 0)
li = bpy.data.lights.new('dentro', 'POINT'); li.color = srgb('#5C8DFF')[:3]; li.shadow_soft_size = 0.8
lo = bpy.data.objects.new('dentro', li); sc.collection.objects.link(lo); lo.parent = bt; lo.location = (0, 0.6, 0.2)
area('key', (3, -5, 4.5), (0, 0, 0), 5, 700, '#FFFFFF')
area('rim', (-4.5, 3, 2), (0, 0, 0), 4, 1400, '#5C8DFF')
area('rim2', (4, 3.5, -1), (0, 0, 0), 3, 800, '#1A4BFF')
strip('s_top', (0, -2.5, 6), (0, 0, 0), 10, 1.2, 10, '#FFFFFF')
strip('s_l', (-5, -4, 0.5), (0, 0, 0), 0.6, 7, 14, '#FFFFFF')
strip('s_r', (5.2, -3.5, 0.2), (0, 0, 0), 0.4, 7, 9, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.2, 0.6), (0, 0, 0), 0.45, 6, 30, '#FFFFFF')
z = (0.001, 0.001, 0.001)
key(bt, 0, scale=z, location=(0, 0, 0), rotation_euler=(math.radians(20), 0, math.radians(-25)))
key(bt, max(1, AP - 1), scale=z, location=(0, 0, 0), rotation_euler=(math.radians(20), 0, math.radians(-25)))
key(bt, AP + 4, scale=(1.08, 1.08, 1.08), location=(0, 0, 0), rotation_euler=(math.radians(-3), 0, math.radians(4)))
key(bt, AP + 8, scale=(1, 1, 1), location=(0, 0, 0), rotation_euler=(math.radians(2), 0, math.radians(-2)))
key(bt, CL - 2, scale=(1, 1, 1), location=(0, 0, 0), rotation_euler=(math.radians(-2), 0, math.radians(-6)))
key(bt, CL, scale=(0.95, 0.95, 0.92), location=(0, 0.25, 0), rotation_euler=(math.radians(-5), 0, math.radians(-6)))
key(bt, CL + 4, scale=(1.03, 1.03, 1.03), location=(0, -0.05, 0), rotation_euler=(math.radians(-1), 0, math.radians(-4)))
key(bt, CL + 8, scale=(1, 1, 1), location=(0, 0, 0), rotation_euler=(0, 0, math.radians(-3)))
key(bt, N - 1, scale=(1, 1, 1), location=(0, 0, 0), rotation_euler=(math.radians(-3), 0, math.radians(5)))
ease(bt)
for f, zz in [(0, 0), (CL, 0), (CL + 3, -0.12), (CL + 6, 0), (CL + 9, -0.1), (CL + 12, 0), (CL + 15, -0.08), (CL + 18, 0), (PU - 2, 0), (PU + 1, -0.1), (PU + 5, 0), (N - 1, 0)]:
    key(seta, max(0, min(N - 1, f)), location=(1.38, -0.2, zz))
def em(f, v, lw, sv=3.0):
    f = max(0, min(N - 1, f)); kemit(bsdf, f, v); li.energy = lw; li.keyframe_insert('energy', frame=f); kemit(bs, f, sv)
em(0, 0.9, 60); em(AP + 3, 1.8, 160); em(CL - 1, 0.9, 60); em(CL + 1, 3.2, 320, 6); em(CL + 8, 1.2, 90); em(PU - 1, 1.2, 90); em(PU + 2, 2.6, 260, 5); em(N - 1, 1.3, 100)
key(sw, 0, location=(-7, -4.2, 0.6)); key(sw, AP + 2, location=(-7, -4.2, 0.6)); key(sw, AP + 14, location=(7, -4.2, 0.6)); key(sw, PU - 4, location=(7, -4.2, 0.6)); key(sw, min(N - 1, PU + 10), location=(-7, -4.2, 0.6))
teste_ou_render(OUT, TESTE, 0, N - 1)
