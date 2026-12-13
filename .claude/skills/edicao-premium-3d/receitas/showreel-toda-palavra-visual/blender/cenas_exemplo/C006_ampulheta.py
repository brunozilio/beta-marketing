# C006 — "Edição é uma parte muito chata": ampulheta de vidro e cromo; a areia (gelo) escorre devagar,
# o corpo gira lento. blender -b -P C006_ampulheta.py -- OUT [frame_teste]   (N=56, início 5,30 s)
import sys, math, bpy, bmesh
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; TESTE = int(a[1]) if len(a) > 1 else None
N = 56
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='Standard')
camera(loc=(0, -8.4, 0.5), look=(0, 0, 0.0), lens=55)
G = bpy.data.objects.new('G', None); sc.collection.objects.link(G)
# vidro por revolução de um perfil (r, z)
prof = [(0.06, 0.0), (0.12, 0.12), (0.4, 0.34), (0.66, 0.62), (0.76, 0.95), (0.7, 1.25), (0.5, 1.45), (0.2, 1.55)]
prof = [(r, -z) for r, z in reversed(prof[1:])] + prof
me = bpy.data.meshes.new('Vidro'); bm = bmesh.new(); SEG = 96; rings = []
for r, z in prof:
    rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / SEG), r * math.sin(2 * math.pi * k / SEG), z)) for k in range(SEG)])
for i in range(len(rings) - 1):
    for k in range(SEG):
        bm.faces.new((rings[i][k], rings[i][(k + 1) % SEG], rings[i + 1][(k + 1) % SEG], rings[i + 1][k]))
bm.normal_update(); bm.to_mesh(me); bm.free()
vid = bpy.data.objects.new('Vidro', me); sc.collection.objects.link(vid); vid.parent = G
so = vid.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.035; sd = vid.modifiers.new('sd', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
for p in me.polygons: p.use_smooth = True
vid.data.materials.append(mat_glass(tint='#F2F6FF', rough=0.0, ior=1.45))
cromo = mat_chrome(rough=0.08)
for z in (1.62, -1.62):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.98, depth=0.14, vertices=96, location=(0, 0, z)); o = bpy.context.object; o.parent = G
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.04; bv.segments = 4; bpy.ops.object.shade_smooth(); o.data.materials.append(cromo)
for k in range(3):
    ang = 2 * math.pi * k / 3 + 0.5
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=3.24, vertices=32, location=(0.9 * math.cos(ang), 0.9 * math.sin(ang), 0)); o = bpy.context.object; o.parent = G
    bpy.ops.object.shade_smooth(); o.data.materials.append(cromo)
# areia: cone de cima (encolhe), monte de baixo (cresce), fio no gargalo
areia, ab = mat_emit('Areia', '#C9D8FF', 0.35); ab.inputs['Roughness'].default_value = 0.8
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.62, radius2=0.04, depth=0.75, location=(0, 0, 0.62), rotation=(math.pi, 0, 0))
cima = bpy.context.object; cima.parent = G; cima.data.materials.append(areia); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.66, radius2=0.02, depth=0.6, location=(0, 0, -1.25))
baixo = bpy.context.object; baixo.parent = G; baixo.data.materials.append(areia); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=1.25, vertices=12, location=(0, 0, -0.62))
fio = bpy.context.object; fio.parent = G; fio.data.materials.append(areia)
key(cima, 0, scale=(1, 1, 1), location=(0, 0, 0.62)); key(cima, N - 1, scale=(0.82, 0.82, 0.7), location=(0, 0, 0.5))
key(baixo, 0, scale=(0.75, 0.75, 0.55), location=(0, 0, -1.4)); key(baixo, N - 1, scale=(0.9, 0.9, 0.85), location=(0, 0, -1.3))
for o in (cima, baixo):
    act = o.animation_data.action
    try: fcs = list(act.fcurves)
    except AttributeError:
        fcs = [fc for layer in act.layers for st_ in layer.strips for cb in st_.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
area('key', (2.8, -5, 4.2), (0, 0, 0), 5, 750, '#FFFFFF')
area('rim', (-4.2, 3, 1.8), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 900, '#1A4BFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 9, 1.0, 9, '#FFFFFF')
strip('s_l', (-4.5, -4, 0.5), (0, 0, 0), 0.6, 7, 12, '#FFFFFF')
strip('s_r', (4.8, -3.5, 0.2), (0, 0, 0), 0.4, 7, 8, '#8FB0FF')
# entra subindo e gira devagar (inclinação leve para ler o volume)
key(G, 0, location=(0, 0.8, -2.6), rotation_euler=(math.radians(-40), math.radians(25), 0), scale=(0.8, 0.8, 0.8))
key(G, 8, location=(0, 0, 0.05), rotation_euler=(math.radians(8), math.radians(-6), math.radians(10)), scale=(1, 1, 1))
key(G, N - 1, location=(0, 0, 0), rotation_euler=(math.radians(10), math.radians(-4), math.radians(70)), scale=(1, 1, 1))
ease(G)
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
