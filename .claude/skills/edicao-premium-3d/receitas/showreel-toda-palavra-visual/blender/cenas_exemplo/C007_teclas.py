# C007 "direcionar com LINGUAGEM TÉCNICA": três teclas de vidro J · K · L (as teclas de navegação de todo editor)
# caem com mola e são pressionadas uma por palavra; a legenda acende em azul a cada toque.
# blender -b -P C007_teclas.py -- OUT [frame_teste] [N=54] [p1=20] [p2=24] [p3=34]     (início no motor: 10.95 s)
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
TESTE = int(a[1]) if len(a) > 1 and a[1] != '-' else None
N = int(a[2]) if len(a) > 2 else 54; PR = [int(x) for x in a[3:6]] if len(a) > 5 else [20, 24, 34]
sc = setup(res=(1080, 1080), spp=96, n=N, transp_glass=False, view='Standard')
camera(loc=(0, -6.6, 3.6), look=(0, 0, 0.05), lens=58, dof=(7.5, 4.0))
grp = bpy.data.objects.new('grp', None); sc.collection.objects.link(grp)
vidro = mat_glass(tint='#E2EAFF', rough=0.03, ior=1.45)
base_m = bpy.data.materials.new('base'); base_m.use_nodes = True; bb = base_m.node_tree.nodes['Principled BSDF']
bb.inputs['Base Color'].default_value = srgb('#0B1532'); bb.inputs['Metallic'].default_value = 0.5; bb.inputs['Roughness'].default_value = 0.3
keys = []
for k, ch in enumerate(['J', 'K', 'L']):
    r = bpy.data.objects.new('k' + ch, None); sc.collection.objects.link(r); r.parent = grp
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.27)); cap = bpy.context.object; cap.scale = (1.0, 1.0, 0.5)
    tp = cap.modifiers.new('tp', 'SIMPLE_DEFORM'); tp.deform_method = 'TAPER'; tp.deform_axis = 'Z'; tp.factor = -0.32
    bv = cap.modifiers.new('bv', 'BEVEL'); bv.width = 0.11; bv.segments = 8; bv.limit_method = 'NONE'
    bpy.ops.object.shade_smooth(); cap.data.materials.append(vidro); cap.parent = r
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.06)); bs = bpy.context.object; bs.scale = (0.78, 0.78, 0.1)
    bv2 = bs.modifiers.new('bv', 'BEVEL'); bv2.width = 0.05; bv2.segments = 4; bv2.limit_method = 'NONE'; bs.data.materials.append(base_m); bs.parent = r
    lg = texto(ch, font='Newsreader-Display-500-Italic.ttf', size=0.62, extrude=0.012, bevel=0.004); lg.rotation_euler = (0, 0, 0); lg.location = (0, 0, 0.36)
    m, b = mat_emit('lg' + ch, '#BFD2FF', 1.5); lg.data.materials.append(m); lg.parent = r
    keys.append((r, b, (k - 1) * 1.22))
area('key', (2.5, -4, 5), (0, 0, 0), 5, 900, '#FFFFFF')
area('rim', (-4, 3, 2.5), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, 1), (0, 0, 0), 3, 900, '#1A4BFF')
strip('s_top', (0, -2.5, 6), (0, 0, 0), 10, 1.2, 9, '#FFFFFF')
strip('s_l', (-5, -4, 1.5), (0, 0, 0), 0.6, 7, 12, '#FFFFFF')
sw = strip('s_sweep', (-7, -4.2, 2.0), (0, 0, 0), 0.45, 6, 28, '#FFFFFF')
for k, (r, b, x) in enumerate(keys):
    f0 = k * 2; p = PR[k]
    key(r, 0, location=(x, 0, 4.5), rotation_euler=(math.radians(30 - k * 12), math.radians(-25 + k * 20), math.radians(-30 + k * 25)))
    key(r, f0, location=(x, 0, 4.5), rotation_euler=(math.radians(30 - k * 12), math.radians(-25 + k * 20), math.radians(-30 + k * 25)))
    key(r, f0 + 7, location=(x, 0, -0.04), rotation_euler=(math.radians(-3), 0, math.radians(2)))
    key(r, f0 + 10, location=(x, 0, 0.05), rotation_euler=(math.radians(1), 0, math.radians(-1)))
    key(r, f0 + 13, location=(x, 0, 0), rotation_euler=(0, 0, 0))
    key(r, p - 1, location=(x, 0, 0), rotation_euler=(0, 0, 0))
    key(r, p + 1, location=(x, 0, -0.16), rotation_euler=(0, 0, 0))
    key(r, p + 5, location=(x, 0, 0), rotation_euler=(0, 0, 0))
    ease(r)
    for f, v in [(0, 1.2), (p - 1, 1.2), (p + 1, 9.0), (p + 8, 3.2), (N - 1, 3.0)]:
        b.inputs['Emission Color'].default_value = srgb('#5C8DFF') if f > p else srgb('#BFD2FF'); b.inputs['Emission Color'].keyframe_insert('default_value', frame=f)
        b.inputs['Emission Strength'].default_value = v; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
key(grp, 0, rotation_euler=(0, 0, math.radians(8))); key(grp, N - 1, rotation_euler=(0, 0, math.radians(-6))); ease(grp)
key(sw, PR[0] - 3, location=(-7, -4.2, 2.0)); key(sw, PR[2] + 6, location=(7, -4.2, 2.0)); ease(sw)
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
