# "esse vídeo aqui que você tá assistindo": película 3D com quadros REAIS deste vídeo, curva em S no espaço,
# entra rolando pela lateral e corre; varredura de luz no "completamente". Serve ao C005 e ao C007 (textura por projeto).
# python filme_tex.py <ID>  (antes)   |   blender -b -P C005_pelicula.py -- OUT ID [N=72] [sweep_f=52] [frame_teste]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT, ID = a[0], a[1]
N = int(a[2]) if len(a) > 2 else 72; SW = int(a[3]) if len(a) > 3 else 52; TESTE = int(a[4]) if len(a) > 4 else None
sc = setup(res=(1080, 1080), spp=64, n=N)
camera(loc=(0, -6.2, 0.35), look=(0, 0, 0.0), lens=50, dof=(6.2, 2.8))
# caminho: arco que vem do fundo à esquerda, passa à frente no meio e volta ao fundo à direita, com leve onda vertical
cu = bpy.data.curves.new('path', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER')
P = [(-7.5, 5.0, -0.5), (-3.2, 1.2, 0.25), (0.0, -0.6, -0.05), (3.2, 1.0, 0.3), (7.5, 5.5, -0.4)]
sp.bezier_points.add(len(P) - 1)
for bp, p in zip(sp.bezier_points, P): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
path = bpy.data.objects.new('path', cu); sc.collection.objects.link(path)
# fita: plano vertical (XZ) longo e subdividido; proporção da textura 4200x628
H = 1.1; L = H * 4200 / 628
bpy.ops.mesh.primitive_plane_add(size=1); fil = bpy.context.object
fil.rotation_euler = (math.radians(90), 0, 0); fil.scale = (L, H, 1)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=240); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth()
mod = fil.modifiers.new('cv', 'CURVE'); mod.object = path; mod.deform_axis = 'POS_X'
m = bpy.data.materials.new('filme'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(__import__('os').environ.get('SHOWREEL_MEDIA', 'media') + f'/{ID}/b3d_tex/filme.png'); tx.image.alpha_mode = 'STRAIGHT'
nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
b.inputs['Emission Strength'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.35
b.inputs['Coat Weight'].default_value = 0.45; b.inputs['Coat Roughness'].default_value = 0.04
fil.data.materials.append(m)
# rolagem: a fita corre da esquerda para a direita ao longo do caminho
key(fil, 0, location=(4.2, 0, 0)); key(fil, 10, location=(7.4, 0, 0)); key(fil, N - 1, location=(7.4 + 0.03 * (N - 11), 0, 0))
ease(fil)
area('key', (2.5, -5, 4), (0, 0, 0), 5, 600, '#FFFFFF')
area('rim', (-4, 3, 1.5), (0, 0, 0), 4, 1200, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 700, '#1A4BFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 9, 1.0, 7, '#FFFFFF')
sw = strip('s_sweep', (-8, -4.2, 0.3), (0, 0, 0), 0.5, 7, 30, '#FFFFFF')
key(sw, SW - 4, location=(-8, -4.2, 0.3)); key(sw, SW + 10, location=(8, -4.2, 0.3)); ease(sw)
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
