# C001 — "cada CORREÇÃO ... se tornava REGRA": cada correção é uma lâmina de vidro que cai e assenta numa pilha;
# as linhas da regra (gravadas em luz azul) acendem ao assentar; no último "regra" a pilha inteira pulsa.  N=72 (3 s)
# blender -b -P C001_regras.py -- OUT [frame_teste] [N=72] [quedas=3,21,35,44,56]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
TESTE = int(a[1]) if len(a) > 1 and a[1] != '-' else None
N = int(a[2]) if len(a) > 2 else 72
QUEDAS = [int(x) for x in (a[3] if len(a) > 3 else '3,21,35,44,56').split(',')]
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='Standard')
cam = camera(loc=(0, -7.8, 2.7), look=(0, 0, 0.75), lens=58)
piv = bpy.data.objects.new('piv', None); sc.collection.objects.link(piv)
vidro = mat_glass('Lamina', tint='#E2EAFF', rough=0.03, ior=1.47)
GAP = 0.3
lam = []
for k, f in enumerate(QUEDAS):
    g = bpy.data.objects.new(f'L{k}', None); sc.collection.objects.link(g); g.parent = piv
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.scale = (2.7, 1.75, 0.09)
    bv = c.modifiers.new('bv', 'BEVEL'); bv.width = 0.035; bv.segments = 6; bv.limit_method = 'NONE'
    bpy.ops.object.shade_smooth(); c.parent = g; c.data.materials.append(vidro)
    m, b = mat_emit(f'Linha{k}', '#5C8DFF', 1.2)
    # "texto" da regra: marcador + 2–3 linhas de comprimentos diferentes, gravadas na face de cima
    comp = [[1.7, 1.2, 1.5], [1.4, 1.75], [1.85, 0.9, 1.3], [1.25, 1.6], [1.6, 1.35, 0.8]][k % 5]
    y0 = 0.42
    bpy.ops.mesh.primitive_cube_add(size=1); mk = bpy.context.object; mk.scale = (0.14, 0.14, 0.02)
    mk.location = (-1.05, y0, 0.055); mk.parent = g; mk.data.materials.append(m)
    for j, L in enumerate(comp):
        bpy.ops.mesh.primitive_cube_add(size=1); ln = bpy.context.object; ln.scale = (L, 0.05, 0.015)
        ln.location = (-0.85 + L / 2, y0 - j * 0.3, 0.055); ln.parent = g; ln.data.materials.append(m)
    lam.append((g, b, f, k))
area('key', (2.5, -5, 5), (0, 0, 0), 5, 900, '#FFFFFF')
area('rim', (-4, 3, 2.5), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, 0), (0, 0, 0), 3, 900, '#1A4BFF')
area('topo', (0, 0, 7), (0, 0, 0), 4, 900, '#FFFFFF')
strip('s_top', (0, -3.5, 6), (0, 0, 0), 9, 1.0, 9, '#FFFFFF')
strip('s_low', (0, -4, -2.5), (0, 0, 0), 9, 0.5, 4, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.2, 1.4), (0, 0, 0.6), 0.45, 6, 30, '#FFFFFF')
def em(b, f, v): b.inputs['Emission Strength'].default_value = v; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
FL = QUEDAS[-1]
for g, b, f, k in lam:
    z = k * GAP
    rz = math.radians([-18, 14, -9, 20, -4][k % 5])
    key(g, 0, location=(0, 0, 6.5), rotation_euler=(math.radians(25), math.radians(-12), rz + math.radians(40)))
    key(g, max(0, f - 7), location=(0, 0, 6.5), rotation_euler=(math.radians(25), math.radians(-12), rz + math.radians(40)))
    key(g, f, location=(0, 0, z), rotation_euler=(0, 0, rz))
    key(g, f + 2, location=(0, 0, z + 0.05), rotation_euler=(0, 0, rz * 0.9))
    key(g, f + 4, location=(0, 0, z), rotation_euler=(0, 0, rz * 0.8))
    key(g, N - 1, location=(0, 0, z), rotation_euler=(0, 0, rz * 0.8))
    ease(g)
    em(b, 0, 0.6); em(b, f, 0.8); em(b, f + 1, 4.5); em(b, f + 6, 1.5); em(b, FL, 1.5); em(b, FL + 2, 4.0); em(b, FL + 9, 2.0); em(b, N - 1, 2.0)
key(piv, 0, rotation_euler=(0, 0, math.radians(-10))); key(piv, N - 1, rotation_euler=(0, 0, math.radians(14)))
ease(piv)
key(sw, FL - 2, location=(-7, -4.2, 1.4)); key(sw, FL + 14, location=(7, -4.2, 1.4))
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
