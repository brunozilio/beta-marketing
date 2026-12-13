# C002 "Eu sou editor de vídeo há mais de DEZ ANOS" — carrossel de 11 fichas de vidro escuro com os anos (2015…2025) em cromo;
# só o arco da frente aparece (as fichas encolhem ao passar de ±55°, nada encosta na borda do quadro); gira rápido de 2015
# até 2025 e TRAVA no "anos" com o 2025 em cromo azul de frente. 66 quadros a partir de t=9,15 s.  uso: C002_anos.py OUT [frame_teste]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from cx_util import *
a = args(); OUT = a[0]; TESTE = int(a[1]) if len(a) > 1 else None
N = 66; S0 = 3; S1 = 22
sc = setup(res=(1080, 1080), spp=72, n=N, transp_glass=False, view='AgX')
cam = camera(loc=(0, -10.6, 0.9), look=(0, 0, 0.1), lens=50)
R = 2.6; NT = 11; DA = 360 / NT
anel = bpy.data.objects.new('anel', None); sc.collection.objects.link(anel)
ficha = mat_fosco('Ficha', '#0B1533', 0.12)
fb = ficha.node_tree.nodes['Principled BSDF']; fb.inputs['Coat Weight'].default_value = 1.0; fb.inputs['Coat Roughness'].default_value = 0.02
cromo = mat_chrome(rough=0.05); cromo_az = mat_chrome('CromoAz', tint='#7FA2FF', rough=0.06)
aro_m, aro_b = mat_emit('aro', '#5C8DFF', 0.0)
tiles = []
for i in range(NT):
    th = math.radians(i * DA)
    piv = bpy.data.objects.new('piv%d' % i, None); sc.collection.objects.link(piv); piv.parent = anel; piv.rotation_euler = (0, 0, th)
    t = caixa((1.62, 0.1, 1.1), bevel=0.07, seg=6, loc=(0, 0, 0), name='ficha%d' % i); t.data.materials.append(ficha); t.parent = piv; t.location = (0, -R, 0)
    y = texto(str(2015 + i), size=0.62, extrude=0.035, bevel=0.008); y.data.materials.append(cromo_az if i == NT - 1 else cromo); y.parent = piv; y.location = (0, -R - 0.08, -0.04)
    objs = [t, y]
    if i == NT - 1:                                                           # filete azul aceso na base do 2025
        f = caixa((1.2, 0.02, 0.03), bevel=0, name='filete'); f.data.materials.append(aro_m); f.parent = piv; f.location = (0, -R - 0.07, -0.42); objs.append(f)
    tiles.append((th, objs, [o.scale.copy() for o in objs]))
sw = estudio(sc, key=1000, rim=1500)
def ss(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def rot(f):                                                                   # ângulo do anel (graus): 2015 de frente -> 2025 de frente
    end = -(NT - 1) * DA
    if f <= S0: return 8 - 8 * ss(0, S0, f)
    if f <= S1:
        x = (f - S0) / (S1 - S0); e = 1 - (1 - x) ** 3                       # dispara e freia
        return end * e - 4 * math.sin(math.pi * x) * 0
    if f <= S1 + 6: return end - 3 * math.sin(math.pi * (f - S1) / 6)        # assenta
    return end - 7 * ss(S1 + 6, N - 1, f)
def upd(scene, *_):
    f = scene.frame_current + scene.frame_subframe
    r = rot(f); anel.rotation_euler = (0, 0, math.radians(r))
    for th, objs, base in tiles:
        ang = (math.degrees(th) + r + 180) % 360 - 180
        s = max(0.001, ss(56, 38, abs(ang)))
        for o, b in zip(objs, base): o.scale = (b.x * s, b.y * s, b.z * s)
bpy.app.handlers.frame_change_pre.append(upd)
kemit(aro_b, 0, 0.0); kemit(aro_b, S1 - 1, 0.0); kemit(aro_b, S1 + 2, 6.0); kemit(aro_b, N - 1, 3.0)
key(sw, 0, location=(-7, -4.2, 0.6)); key(sw, S1, location=(-7, -4.2, 0.6)); key(sw, S1 + 16, location=(7, -4.2, 0.6))
teste_ou_render(OUT, TESTE, 0, N - 1)
