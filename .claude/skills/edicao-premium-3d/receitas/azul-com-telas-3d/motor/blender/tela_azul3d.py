"""Tela azul 3D animada (roda DENTRO do Blender): palavras brancas pesadas DESPENCAM sobre a mesa azul royal,
letra a letra (defasagem de 1 quadro), com gravidade, quique amortecido e tremida de câmera em cada pouso.
Sol através de uma persiana (lâminas invisíveis à câmera) = sombra de persiana REAL no azul e nas letras.
Motion blur do Cycles (keyframes a cada meio quadro). Saída: PNG opaco por quadro.
uso: blender -b --factory-startup --python tela_azul3d.py -- params.json
params: {"saida": dir, "quadros": N, "linhas": [[{"txt": "DON'T", "q": quadro_do_pouso}], [{"txt": "WAIT.", "q": 14}]],
         "larg": 0.84, "centro_y": 0.0, "amostras": 64, "defasagem": 1.0, "queda": 9}"""
import bpy, math, os, sys, json, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib3d as L

P = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
NQ = int(P["quadros"])
random.seed(P.get("seed", 7))
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
sc = L.reset(1080, 1920, P.get("amostras", 64))
sc.render.film_transparent = False
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = P.get("look", "AgX - Punchy")
sc.frame_start, sc.frame_end = 0, NQ - 1
sc.render.motion_blur_shutter = 0.55

# ---------------------------------------------------------------- mesa azul royal (papel com textura fina)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
mesa = bpy.context.active_object
m = bpy.data.materials.new("mesa"); m.use_nodes = True; nt = m.node_tree
p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = L.srgb(P.get("cor_mesa", "#0650DA"))
p.inputs["Roughness"].default_value = 0.66
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 160; nz.inputs["Detail"].default_value = 6
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
nt.links.new(nz.outputs[""], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
mesa.data.materials.append(m)

# ---------------------------------------------------------------- luz: sol pela persiana + céu azul de preenchimento
sol = bpy.data.lights.new("sol", "SUN"); sol.energy = P.get("sol", 3.8); sol.angle = math.radians(P.get("maciez", 2.6))
sol.color = (1.0, 0.97, 0.92)
so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so)
so.rotation_euler = Euler((math.radians(34), math.radians(-20), math.radians(-30)))
R = so.rotation_euler.to_matrix()
centro = (R @ Vector((0, 0, 1))) * 6.5
PASSO, LAM = P.get("passo_persiana", 1.30), P.get("lamina", 0.62)   # sombra larga, luz estreita (ex2)
for i in range(-14, 15):
    bpy.ops.mesh.primitive_cube_add(size=1)
    lam = bpy.context.active_object; lam.scale = (60, LAM, 0.015)
    lam.rotation_euler = so.rotation_euler
    lam.location = centro + R @ Vector((0, i * PASSO, 0))
    lam.visible_camera = False; lam.visible_glossy = False; lam.visible_diffuse = False
    lam.visible_transmission = False; lam.visible_volume_scatter = False
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = L.srgb("#8FB0FF"); w.inputs[1].default_value = P.get("ceu", 0.48)

# ---------------------------------------------------------------- câmera quase de cima, leve inclinação
D = 13.0
cam = L.camera((0, -2.3, D), (0, 0.0, 0), lente=50)
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36
alt_vis = 2 * math.dist(cam.location, (0, 0, 0)) * math.tan(cam.data.angle / 2)
larg_vis = alt_vis * 1080 / 1920

# ---------------------------------------------------------------- letras: Inter Display Black, plástico branco
mat_l = L.plastico("letra", "#F4F6FA", rough=0.30, coat=0.45)
mat_lado = L.plastico("lado", "#BFCBE2", rough=0.38, coat=0.25)
FONTE = bpy.data.fonts.load(os.path.join(L.FONTES, P.get("fonte", "InterDisplay-Black.ttf")))

def palavra(txt):
    """palavra -> peças (uma por ilha de malha: letra, apóstrofo, ponto), em ordem de x; origem no centro"""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.font = FONTE
    cu.size = 1.0; cu.extrude = 0.20; cu.bevel_depth = 0.02; cu.bevel_resolution = 4
    cu.align_x = "LEFT"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o)
    o.data.materials.append(mat_l); o.data.materials.append(mat_lado)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0008)            # solda tampas nas paredes (senão viram peças soltas)
    bpy.ops.mesh.normals_make_consistent(inside=False)        # a solda deixa paredes com normal invertida (faixa escura)
    bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    ps = list(bpy.context.selected_objects)
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    bpy.ops.object.select_all(action="DESELECT")
    ps.sort(key=lambda x: x.location.x)
    x0 = min(x.location.x - x.dimensions.x / 2 for x in ps); x1 = max(x.location.x + x.dimensions.x / 2 for x in ps)
    return ps, x0, x1

CAP = 0.727                                                     # altura de caixa-alta da Inter (em)
linhas = P["linhas"]
montadas = []
for li, pws in enumerate(linhas):
    ws = [(pw,) + palavra(pw["txt"]) for pw in pws]
    esp = 0.24
    tot = sum(x1 - x0 for _, _, x0, x1 in ws) + esp * (len(ws) - 1)
    k = larg_vis * P.get("larg", 0.84) * (P.get("tam_linha") or [1] * len(linhas))[li] / tot
    montadas.append((ws, tot, k, esp))
# corpo UNIFORME entre as linhas (a mais larga manda) e teto de altura: linha curta ("NO") não vira gigante
k_uni = min(m[2] for m in montadas)
k_uni = min(k_uni, P.get("caixa_max", 0.135) * alt_vis / CAP)
montadas = [(ws, tot, k_uni, esp) for ws, tot, _, esp in montadas]
# empilha as linhas (centro do bloco em centro_y, entrelinha 1.22 x caixa-alta)
alturas = [CAP * k for _, _, k, _ in montadas]
gap = 0.30 * max(alturas)
bloco = sum(alturas) + gap * (len(alturas) - 1)
y = P.get("centro_y", 0.0) * alt_vis / 2 + bloco / 2
anim = []
for (ws, tot, k, esp), h in zip(montadas, alturas):
    yc = y - h / 2; y -= h + gap
    cursor = -tot / 2
    for pw, ps, x0, x1 in ws:
        for j, o in enumerate(ps):
            rel = o.location.x - x0
            o.scale = (k, k, k)
            o.location = ((cursor + rel) * k, yc + o.location.y * k, (o.location.z + 0.22) * k)
            anim.append((o, pw["q"] + j * P.get("defasagem", 1.0), o.location.copy()))
        cursor += (x1 - x0) + esp

# ---------------------------------------------------------------- queda com gravidade, quique amortecido, assentamento
QUEDA, ALT = P.get("queda", 9), P.get("altura", 9.0)
for o, qp, pf in anim:
    r0 = Euler((math.radians(random.uniform(-40, 40)), math.radians(random.uniform(-32, 32)), math.radians(random.uniform(-24, 24))))
    dx, dy = random.uniform(-0.6, 0.6), random.uniform(0.8, 1.8)
    f = -1.0
    while f <= NQ:
        e = f - (qp - QUEDA)
        if e < 0:
            z, a, d, vis = ALT, 1.0, 1.0, False
        elif e < QUEDA:
            u = e / QUEDA; z = ALT * (1 - u * u); a = (1 - u) ** 1.5; d = (1 - u) ** 1.2; vis = True
        else:
            s = e - QUEDA
            z = 0.38 * k * abs(math.sin(math.pi * s / 5.0)) * math.exp(-s / 3.0) if s < 16 else 0.0
            a = 0.12 * math.sin(math.pi * s / 5.0) * math.exp(-s / 2.6) if s < 16 else 0.0
            d, vis = 0.0, True
        o.location = (pf.x + dx * d, pf.y + dy * d, pf.z + z)
        o.rotation_euler = (r0.x * a, r0.y * a, r0.z * a)
        o.hide_render = not vis
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        o.keyframe_insert("hide_render", frame=f)
        f += 0.5

# ---------------------------------------------------------------- câmera: push-in lento + tremida curta em cada pouso
impactos = sorted(set(int(round(pw["q"])) for l in linhas for pw in l))
c0 = cam.location.copy()
f = -1.0
while f <= NQ:
    push = 1 - P.get("push", 0.06) * max(0.0, f) / max(1, NQ)
    sx = sy = 0.0
    for q in impactos:
        e = f - q
        if 0 <= e < 9:
            amp = P.get("tremida", 0.09) * math.exp(-e / 2.2)
            sx += amp * math.sin(e * 2.7); sy += amp * math.cos(e * 3.4)
    cam.location = (c0.x + sx, c0.y * push + sy, c0.z * push)
    cam.keyframe_insert("location", frame=f)
    f += 0.5

# onde o bloco termina na tela (quadro final, depois do push-in): o motor põe a linha pequena logo abaixo
from bpy_extras.object_utils import world_to_camera_view
sc.frame_set(NQ - 1)
pts = []
for o, _, pf in anim:
    for dx_ in (-0.5, 0.5):
        pts.append(world_to_camera_view(sc, cam, Vector((pf.x + dx_ * o.dimensions.x, pf.y - o.dimensions.y / 2, 0.0))))
        pts.append(world_to_camera_view(sc, cam, Vector((pf.x + dx_ * o.dimensions.x, pf.y + o.dimensions.y / 2, 0.0))))
os.makedirs(P["saida"], exist_ok=True)
json.dump({"y_base_px": max((1 - v.y) * 1920 for v in pts), "y_topo_px": min((1 - v.y) * 1920 for v in pts),
           "x_min_px": min(v.x * 1080 for v in pts), "x_max_px": max(v.x * 1080 for v in pts)},
          open(os.path.join(P["saida"], "layout.json"), "w"))
sc.render.filepath = os.path.join(P["saida"], "")
if P.get("so_quadros"):
    for q in P["so_quadros"]:
        sc.frame_set(q); sc.render.filepath = os.path.join(P["saida"], f"{q:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("tela_azul3d ok", P["saida"])
