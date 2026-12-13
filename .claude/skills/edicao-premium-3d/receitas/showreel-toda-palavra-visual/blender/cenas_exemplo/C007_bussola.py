# C007 "o Claude precisa de DIREÇÃO": bússola de metal (aro de cromo, mostrador navy com marcas de luz, tampa de vidro)
# entra da profundidade; a agulha gira perdida e TRAVA no "direção" (mola), a ponta azul da marca acende.
# blender -b -P C007_bussola.py -- OUT [frame_teste] [lock_f=22] [N=60]     (início no motor: 7.15 s)
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
TESTE = int(a[1]) if len(a) > 1 and a[1] != '-' else None
LK = int(a[2]) if len(a) > 2 else 22; N = int(a[3]) if len(a) > 3 else 60
sc = setup(res=(1080, 1080), spp=96, n=N, transp_glass=False, view='Standard')
camera(loc=(0, -7.4, 0.9), look=(0, 0, 0.0), lens=55)
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
def par(o): o.parent = root; return o
cromo = mat_chrome(rough=0.08)
fundo = bpy.data.materials.new('fundo'); fundo.use_nodes = True; bf = fundo.node_tree.nodes['Principled BSDF']
bf.inputs['Base Color'].default_value = srgb('#0A1534'); bf.inputs['Metallic'].default_value = 0.6; bf.inputs['Roughness'].default_value = 0.32
# corpo (construído deitado, face para +Z) — o root gira 90° para encarar a câmera
bpy.ops.mesh.primitive_torus_add(major_radius=1.02, minor_radius=0.085, major_segments=96, minor_segments=24); aro = par(bpy.context.object); bpy.ops.object.shade_smooth(); aro.data.materials.append(cromo)
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.14, vertices=96, location=(0, 0, -0.07)); base = par(bpy.context.object); bpy.ops.object.shade_smooth(); base.data.materials.append(fundo)
bpy.ops.mesh.primitive_torus_add(major_radius=0.86, minor_radius=0.012, major_segments=96, minor_segments=8, location=(0, 0, 0.005)); anel = par(bpy.context.object); anel.data.materials.append(cromo)
marca, mb = mat_emit('marcas', '#C9D8FF', 1.2)
for k in range(72):
    ang = k * 5 * math.pi / 180; L = 0.13 if k % 18 == 0 else (0.075 if k % 6 == 0 else 0.035); W = 0.022 if k % 18 == 0 else 0.009
    r = 0.80 - L / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(r * math.sin(ang), r * math.cos(ang), 0.01)); tk = par(bpy.context.object)
    tk.scale = (W, L, 0.01); tk.rotation_euler = (0, 0, -ang); tk.data.materials.append(marca)
# N em cromo no topo
n = texto('N', size=0.22, extrude=0.01, bevel=0.003); n.rotation_euler = (0, 0, 0); n.location = (0, 0.55, 0.02); par(n); n.data.materials.append(mat_emit('nN', '#E8EEFF', 1.6)[0])
# agulha: losango alongado (norte azul da marca aceso, sul cromo)
def ponta(sign, mat):
    me = bpy.data.meshes.new('p'); L, W, Hh = 0.68, 0.085, 0.03
    v = [(0, sign * L, 0), (W, 0, 0), (0, 0, Hh), (-W, 0, 0), (0, 0, -Hh)]
    f = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 2, 3) if False else (1, 4, 3)]
    me.from_pydata(v, [], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)]); me.update()
    o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); o.data.materials.append(mat); return o
agulha = bpy.data.objects.new('agulha', None); sc.collection.objects.link(agulha); agulha.parent = root; agulha.location = (0, 0, 0.07)
norte_m, nb = mat_emit('norte', '#2D5CFF', 3.0)
pn = ponta(1, norte_m); pn.parent = agulha
ps = ponta(-1, cromo); ps.parent = agulha
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, 0, 0.07)); cap = par(bpy.context.object); bpy.ops.object.shade_smooth(); cap.data.materials.append(cromo)
# tampa de vidro abaulada (cúpula baixa: o reflexo vira um brilho curvo, não uma barra)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.97, segments=96, ring_count=48, location=(0, 0, 0.1)); tampa = par(bpy.context.object); bpy.ops.object.shade_smooth()
tampa.scale = (1, 1, 0.16)
tampa.data.materials.append(mat_glass(tint='#EEF3FF', rough=0.01, ior=1.45))
# luz
area('key', (2.5, -5, 4), (0, 0, 0), 5, 800, '#FFFFFF')
area('rim', (-4, 3, 1.5), (0, 0, 0), 4, 1400, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 900, '#1A4BFF')
area('fill', (0, -6, -1.5), (0, 0, 0), 6, 250, '#FFFFFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 4, 0.6, 7, '#FFFFFF')
strip('s_l', (-5, -4, 0.5), (0, 0, 0), 0.6, 7, 12, '#FFFFFF')
sw = strip('s_sweep', (-7, -4.2, 0.6), (0, 0, 0), 0.45, 6, 30, '#FFFFFF')
# root: de pé (face para -Y, levemente inclinada para cima), entra girando da profundidade
R90 = math.radians(90)
key(root, 0, location=(0.4, 9, 1.4), rotation_euler=(R90 + math.radians(40), math.radians(-30), math.radians(25)))
key(root, 9, location=(0, -0.15, 0.05), rotation_euler=(R90 - math.radians(14), math.radians(6), math.radians(-4)))
key(root, 14, location=(0, 0, 0), rotation_euler=(R90 - math.radians(20), 0, math.radians(-2)))
key(root, LK, location=(0, 0, 0), rotation_euler=(R90 - math.radians(20), math.radians(1), math.radians(2)))
key(root, LK + 2, location=(0, -0.08, 0.02), rotation_euler=(R90 - math.radians(17), math.radians(-1.5), math.radians(1)))
key(root, LK + 8, location=(0, 0, 0), rotation_euler=(R90 - math.radians(20), 0, math.radians(0)))
key(root, N - 1, location=(0, 0.05, 0.02), rotation_euler=(R90 - math.radians(21), math.radians(-3), math.radians(-6)))
ease(root)
# agulha: perdida (giros irregulares) -> trava no LK com mola; alvo = 30° (aponta para cima/direita)
alvo = math.radians(-30)
angs = [(0, 0.0), (4, 2.6), (8, 5.9), (11, 4.8), (14, 8.4), (17, 7.1), (LK - 2, 10.4)]
for f, v in angs: agulha.rotation_euler = (0, 0, v); agulha.keyframe_insert('rotation_euler', frame=f)
seq = [(LK, alvo + 4 * math.pi + 0.45), (LK + 3, alvo + 4 * math.pi - 0.16), (LK + 6, alvo + 4 * math.pi + 0.06), (LK + 9, alvo + 4 * math.pi), (N - 1, alvo + 4 * math.pi + 0.02)]
for f, v in seq: agulha.rotation_euler = (0, 0, v); agulha.keyframe_insert('rotation_euler', frame=f)
ease(agulha)
def emk(f, v, m):
    nb.inputs['Emission Strength'].default_value = v; nb.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    mb.inputs['Emission Strength'].default_value = m; mb.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
emk(0, 1.5, 0.8); emk(LK - 1, 1.8, 0.9); emk(LK + 1, 14, 4.0); emk(LK + 10, 5, 1.8); emk(N - 1, 4.5, 1.6)
key(sw, LK - 2, location=(-7, -4.2, 0.6)); key(sw, LK + 12, location=(7, -4.2, 0.6))
for o in bpy.data.objects:
    if o.name.startswith('s_'): o.visible_transmission = False
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.visible_glossy = False
import sys as _s
if len(a) > 3 and a[3] == 'semtampa': pass

if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
