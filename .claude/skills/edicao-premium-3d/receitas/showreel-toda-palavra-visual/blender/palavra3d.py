# Palavra/número 3D (cromo ou vidro) que entra girando e assenta, com varredura de luz nos reflexos.
# blender -b -P palavra3d.py -- OUT TEXTO [N=60] [mat=cromo|vidro|cromo_azul] [fonte=Newsreader-Display-500-Italic.ttf] [tam=2.35] [teste_frame]
import sys, math, bpy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from comum import *
a = sys.argv[sys.argv.index('--') + 1:]
OUT, TXT = a[0], a[1]; N = int(a[2]) if len(a) > 2 else 60; MAT = a[3] if len(a) > 3 else 'cromo'
FONT = a[4] if len(a) > 4 else 'Newsreader-Display-500-Italic.ttf'; SIZE = float(a[5]) if len(a) > 5 else 2.35
TESTE = int(a[6]) if len(a) > 6 else None
sc = setup(res=(1080, 1080), spp=96, n=N, transp_glass=False, view='AgX')
camera(loc=(0, -7.2, 0.3), look=(0, 0, 0.05), lens=55)
t = texto(TXT, font=FONT, size=SIZE, extrude=0.16, bevel=0.022)
if MAT == 'vidro': t.data.materials.append(mat_glass(tint='#DCE6FF', rough=0.02))
elif MAT == 'cromo_azul': t.data.materials.append(mat_chrome(tint='#7FA2FF', rough=0.06))
else: t.data.materials.append(mat_chrome(rough=0.05))
# encolhe para caber (largura máx ~5.2 u)
bpy.context.view_layer.update(); w = t.dimensions.x
if w > 5.2: s = 5.2 / w; t.scale = (s, s, s)
area('key', (2.5, -5, 4), (0, 0, 0), 5, 900, '#FFFFFF')
area('rim', (-4, 3, 1.5), (0, 0, 0), 4, 1500, '#5C8DFF')
area('rim2', (4.5, 2.5, -1), (0, 0, 0), 3, 900, '#1A4BFF')
strip('s_top', (0, -3.5, 5), (0, 0, 0), 9, 1.0, 9, '#FFFFFF')
strip('s_low', (0, -4, -3.2), (0, 0, 0), 9, 0.5, 4, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.2, 0.6), (0, 0, 0), 0.45, 6, 30, '#FFFFFF')
key(t, 0, location=(0, 0, -2.9), rotation_euler=(math.radians(90 + 55), 0, math.radians(-14)))
key(t, 7, location=(0, 0, 0.12), rotation_euler=(math.radians(90 - 6), 0, math.radians(3)))
key(t, 12, location=(0, 0, 0.0), rotation_euler=(math.radians(90), 0, math.radians(-2)))
key(t, N - 1, location=(0, 0, 0.04), rotation_euler=(math.radians(90), 0, math.radians(9)))
ease(t)
key(sw, 6, location=(-7, -4.2, 0.6)); key(sw, 22, location=(7, -4.2, 0.6)); key(sw, 40, location=(7, -4.2, 0.6)); key(sw, 56, location=(-7, -4.2, 0.6))
if TESTE is not None:
    sc.frame_set(TESTE); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    render(OUT)
