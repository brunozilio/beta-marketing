# C004 — "vinte e quatro horas": "24h" em cromo sobe girando dentro de um aro de 24 marcas de vidro azul
# que acendem uma a uma, como um mostrador se completando. blender -b -P C004_24h.py -- OUT [frame_teste]  (N=40, início 29,95 s)
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; TESTE = int(a[1]) if len(a) > 1 else None
N, T0, T1 = 40, 6, 26
sc = setup(res=(1080, 1080), spp=80, n=N, view='AgX')
camera(loc=(0, -7.6, 0.4), look=(0, 0, 0.0), lens=55)
G = bpy.data.objects.new('G', None); sc.collection.objects.link(G)
t = texto('24h', size=1.0, extrude=0.16, bevel=0.012); t.parent = G
bpy.context.view_layer.update(); t.data.size = 2.2 / t.dimensions.x
t.data.materials.append(mat_chrome(rough=0.05))
bpy.ops.mesh.primitive_torus_add(major_radius=1.78, minor_radius=0.03, major_segments=160, minor_segments=12, rotation=(math.radians(90), 0, 0))
aro = bpy.context.object; aro.parent = G; aro.data.materials.append(mat_chrome('Aro', tint='#AFC2FF', rough=0.1))
marcas = []
for i in range(24):
    ang = i / 24 * 2 * math.pi
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.sin(ang) * 1.58, 0, math.cos(ang) * 1.58))
    o = bpy.context.object; o.parent = G; o.scale = (0.05, 0.05, 0.2); o.rotation_euler = (0, ang, 0)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.02; bv.segments = 3
    m, b = mat_emit(f'M{i}', '#3D6BFF', 0.0); o.data.materials.append(m)
    fi = T0 + (T1 - T0) * i / 23
    for f, v in [(0, 0.0), (int(fi), 0.0), (int(fi) + 1, 14.0), (int(fi) + 5, 4.0), (N - 1, 4.0)]:
        b.inputs['Emission Strength'].default_value = v; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
area('key', (2.5, -5, 4), (0, 0, 0), 5, 900, '#FFFFFF')
area('rim', (-4, 3, 1.5), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 900, '#1A4BFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 9, 1.0, 9, '#FFFFFF')
strip('s_low', (0, -4, -3.2), (0, 0, 0), 9, 0.5, 4, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.2, 0.6), (0, 0, 0), 0.45, 6, 30, '#FFFFFF')
key(sw, 8, location=(-7, -4.2, 0.6)); key(sw, 24, location=(7, -4.2, 0.6))
key(G, 0, location=(0, 0.5, -2.8), rotation_euler=(math.radians(60), 0, math.radians(-18)), scale=(0.8, 0.8, 0.8))
key(G, 7, location=(0, 0, 0.1), rotation_euler=(math.radians(-6), 0, math.radians(3)), scale=(1, 1, 1))
key(G, 12, location=(0, 0, 0), rotation_euler=(math.radians(2), 0, math.radians(-2)), scale=(1, 1, 1))
key(G, N - 1, location=(0, 0, 0.04), rotation_euler=(math.radians(6), 0, math.radians(10)), scale=(1, 1, 1))
ease(G)
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
