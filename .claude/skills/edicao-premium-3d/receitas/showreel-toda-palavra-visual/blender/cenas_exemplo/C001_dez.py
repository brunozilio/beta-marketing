# C001 — "mais de DEZ anos": "10" em cromo sobe girando; em volta, um carrossel de fichas de vidro com os anos
# (2015 → 2025) gira rápido, freia e assenta com 2025 na frente (a ficha da frente acende).  N=72 (3 s)
# blender -b -P C001_dez.py -- OUT [frame_teste] [N=72]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
TESTE = int(a[1]) if len(a) > 1 and a[1] != '-' else None
N = int(a[2]) if len(a) > 2 else 72
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='AgX')
cam = camera(loc=(0, -8.6, 1.9), look=(0, 0, -0.1), lens=50)
t = texto('10', size=3.2, extrude=0.2, bevel=0.026); t.data.materials.append(mat_chrome(rough=0.05))
t.data.space_character = 0.92
# carrossel (anel horizontal levemente inclinado, abaixo do meio do número)
car = bpy.data.objects.new('car', None); sc.collection.objects.link(car); car.location = (0, 0.3, -1.0)
anos = list(range(2015, 2026)); NA = len(anos); R = 2.05
vidro = mat_glass('Ficha', tint='#DCE6FF', rough=0.04, ior=1.45)
fichas = []
for i, ano in enumerate(anos):
    k = (NA - 1 - i)                                   # 2025 (último) fica no ângulo 0 = de frente
    th = k / NA * 2 * math.pi
    pv = bpy.data.objects.new(f'p{ano}', None); sc.collection.objects.link(pv); pv.parent = car
    pv.location = (math.sin(th) * R, -math.cos(th) * R, 0); pv.rotation_euler = (0, 0, th)
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.scale = (0.86, 0.07, 0.5)
    bv = c.modifiers.new('bv', 'BEVEL'); bv.width = 0.03; bv.segments = 6; bv.limit_method = 'NONE'
    bpy.ops.object.shade_smooth(); c.parent = pv; c.data.materials.append(vidro)
    tx = texto(str(ano), font='Newsreader-Display-500-Italic.ttf', size=0.31, extrude=0.012, bevel=0.0)
    m, b = mat_emit(f'Ano{ano}', '#EAF0FF', 1.6 if ano != 2025 else 2.2); tx.data.materials.append(m)
    tx.parent = pv; tx.location = (0, -0.06, 0.0); tx.rotation_euler = (math.radians(90), 0, 0)
    fichas.append((pv, b, ano))
area('key', (2.5, -5, 4), (0, 0, 0), 5, 900, '#FFFFFF')
area('rim', (-4, 3, 1.5), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 900, '#1A4BFF')
area('topo', (0, -0.5, 6), (0, 0, 0), 3, 700, '#FFFFFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 9, 1.0, 9, '#FFFFFF')
strip('s_low', (0, -4, -3.2), (0, 0, 0), 9, 0.5, 4, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.2, 0.6), (0, 0, 0), 0.45, 6, 30, '#FFFFFF')
R0 = math.radians(90)
key(t, 0, location=(0, 0, -3.2), rotation_euler=(R0 + math.radians(55), 0, math.radians(-14)))
key(t, 8, location=(0, 0, 0.62), rotation_euler=(R0 - math.radians(6), 0, math.radians(3)))
key(t, 13, location=(0, 0, 0.5), rotation_euler=(R0, 0, math.radians(-2)))
key(t, N - 1, location=(0, 0, 0.54), rotation_euler=(R0, 0, math.radians(8)))
ease(t)
# carrossel: nasce pequeno girando rápido, freia e assenta (2025 de frente), depois deriva devagar
key(car, 0, scale=(0.3, 0.3, 0.3), rotation_euler=(math.radians(10), 0, math.radians(-400)))
key(car, 10, scale=(1.0, 1.0, 1.0), rotation_euler=(math.radians(10), 0, math.radians(-120)))
key(car, 30, scale=(1.0, 1.0, 1.0), rotation_euler=(math.radians(10), 0, math.radians(0)))
key(car, N - 1, scale=(1.0, 1.0, 1.0), rotation_euler=(math.radians(10), 0, math.radians(14)))
ease(car)
# a ficha 2025 acende quando o carrossel assenta
for pv, b, ano in fichas:
    if ano == 2025:
        for f, v in [(0, 2.2), (27, 2.2), (31, 9.0), (42, 4.0), (N - 1, 3.6)]:
            b.inputs['Emission Strength'].default_value = v; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
key(sw, 8, location=(-7, -4.2, 0.6)); key(sw, 24, location=(7, -4.2, 0.6)); key(sw, 44, location=(7, -4.2, 0.6)); key(sw, 64, location=(-7, -4.2, 0.6))
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
