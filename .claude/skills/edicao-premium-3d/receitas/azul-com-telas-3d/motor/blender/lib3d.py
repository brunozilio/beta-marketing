"""Biblioteca 3D da identidade (roda DENTRO do Blender 5.2: blender -b --factory-startup --python cena.py -- args).
Plástico brilhante com verniz em azul royal / azul céu / branco, luz de estúdio, Cycles na GPU (OptiX/Metal), alpha + motion blur."""
import bpy, bmesh, math, os
from mathutils import Vector

FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fontes")   # motion/fontes

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

ROYAL, CEU, BRANCO, AZUL_ESC = "#0855E0", "#14AEF5", "#F4F6FA", "#073BA8"

def gpu_cycles(prefs):
    """liga a primeira família de GPU com dispositivo (OptiX/CUDA na NVIDIA, Metal no Mac); None = CPU"""
    for tipo in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
        try: prefs.compute_device_type = tipo
        except TypeError: continue
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type == tipo]
        if gpus:
            for d in prefs.devices: d.use = (d.type == tipo)
            return tipo
    return None

def reset(w=1080, h=1920, amostras=48, fps=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    tipo = gpu_cycles(prefs)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "GPU" if tipo else "CPU"
    sc.cycles.samples = amostras; sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPTIX" if tipo == "OPTIX" else "OPENIMAGEDENOISE"
    sc.cycles.use_adaptive_sampling = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    if fps: sc.render.fps, sc.render.fps_base = 24000, 1001
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.82, 0.86, 0.95, 1); bg.inputs[1].default_value = 0.55
    return sc

def plastico(nome, cor, rough=0.30, coat=0.65, emis=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(cor)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.08
    if emis:
        p.inputs["Emission Color"].default_value = srgb(cor); p.inputs["Emission Strength"].default_value = emis
    return m

def luzes(escala=1.0):
    def area(nome, loc, energia, tam, rot=None):
        L = bpy.data.lights.new(nome, "AREA"); L.energy = energia * escala ** 2; L.size = tam * escala
        o = bpy.data.objects.new(nome, L); bpy.context.collection.objects.link(o); o.location = loc
        d = Vector((0, 0, 0)) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return o
    area("key", (-3 * escala, -4 * escala, 5 * escala), 900, 3.5)
    area("fill", (4 * escala, -3 * escala, 1.5 * escala), 260, 4)
    area("rim", (1.5 * escala, 4 * escala, 3 * escala), 500, 2.5)

def camera(loc, alvo=(0, 0, 0), lente=50, nome="cam"):
    c = bpy.data.cameras.new(nome); c.lens = lente
    o = bpy.data.objects.new(nome, c); bpy.context.collection.objects.link(o)
    o.location = loc
    d = Vector(alvo) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o

def chao_sombra(z=0.0, tam=30, vertical=False, y=0.0):
    """plano 'shadow catcher': só a sombra entra no alpha"""
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, y, z))
    p = bpy.context.active_object
    if vertical: p.rotation_euler = (math.radians(90), 0, 0)
    p.is_shadow_catcher = True
    return p

def _bevel(o, w=0.04, seg=6):
    m = o.modifiers.new("bev", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"
    o.modifiers.new("ws", "WEIGHTED_NORMAL")
    for f in o.data.polygons: f.use_smooth = True
    return o

def caixa(dim, loc, mat, bev=0.05, nome="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = nome; o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat); return _bevel(o, bev)

def prisma_telhado(larg, prof, alt, loc, mat, beiral=0.12):
    me = bpy.data.meshes.new("roof"); bm = bmesh.new()
    L, P, A = larg / 2 + beiral, prof / 2 + beiral, alt
    vs = [bm.verts.new(v) for v in [(-L, -P, 0), (L, -P, 0), (0, -P, A), (-L, P, 0), (L, P, 0), (0, P, A)]]
    for f in [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sol = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.10) if hasattr(bmesh.ops, "solidify") else None
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("roof", me); bpy.context.collection.objects.link(o); o.location = loc
    o.data.materials.append(mat)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = 0.14; s.offset = 1
    return _bevel(o, 0.035)

def juntar(objs, nome):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.active_object; o.name = nome
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    return o

def curva_bezier_2d(pontos, mat, extrude=0.18, bev=0.035, nome="curva"):
    """pontos: lista de (x, y) de um contorno fechado (bezier automático) -> sólido extrudado com bisel"""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = extrude; cu.bevel_depth = bev; cu.bevel_resolution = 6; cu.resolution_u = 24
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pontos) - 1); sp.use_cyclic_u = True
    for bp, (x, y) in zip(sp.bezier_points, pontos):
        bp.co = (x, y, 0); bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(nome, cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    o.rotation_euler = (math.radians(90), 0, 0)               # de pé, de frente para a câmera (-Y)
    return o

def texto3d(txt, fonte="InterDisplay-Black.ttf", tam=1.0, extrude=0.12, bev=0.018, mat=None, mat_lado=None, nome="txt"):
    cu = bpy.data.curves.new(nome, "FONT"); cu.body = txt
    cu.font = bpy.data.fonts.load(os.path.join(FONTES, fonte))
    cu.size = tam; cu.extrude = extrude; cu.bevel_depth = bev; cu.bevel_resolution = 5
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new(nome, cu); bpy.context.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    if mat_lado: o.data.materials.append(mat_lado)
    o.rotation_euler = (math.radians(90), 0, 0)
    return o

# ---------------------------------------------------------------- ícones (mesmo estilo do set do Muse)
def icone_casa():
    R, C, Bc = plastico("royal", ROYAL), plastico("ceu", CEU), plastico("branco", BRANCO, rough=0.35)
    corpo = caixa((1.5, 1.2, 1.15), (0, 0, 0.575), R, 0.09, "corpo")
    tel = prisma_telhado(1.5, 1.2, 0.75, (0, 0, 1.15), C)
    cham = caixa((0.22, 0.22, 0.45), (-0.42, 0.1, 1.55), R, 0.05, "chamine")
    porta = caixa((0.42, 0.16, 0.66), (0.22, -0.62, 0.36), Bc, 0.07, "porta")
    return juntar([corpo, tel, cham, porta], "casa")

def icone_escudo():
    R, C, Bc = plastico("royal", ROYAL), plastico("ceu", CEU), plastico("branco", BRANCO, rough=0.35)
    k = 1.0
    pts = [(0, 1.25), (0.55, 1.12), (1.0, 1.0), (0.98, 0.25), (0.75, -0.55), (0, -1.15), (-0.75, -0.55), (-0.98, 0.25), (-1.0, 1.0), (-0.55, 1.12)]
    borda = curva_bezier_2d([(x * k * 1.08, y * k * 1.08) for x, y in pts], C, extrude=0.16, bev=0.05, nome="borda")
    face = curva_bezier_2d([(x * k * 0.86, y * k * 0.86 + 0.02) for x, y in pts], R, extrude=0.20, bev=0.04, nome="face")
    face.location = (0, -0.05, 0)
    cor = [(0, 0.15), (0.22, 0.42), (0.48, 0.38), (0.52, 0.05), (0, -0.48), (-0.52, 0.05), (-0.48, 0.38), (-0.22, 0.42)]
    cora = curva_bezier_2d(cor, Bc, extrude=0.10, bev=0.07, nome="coracao"); cora.location = (0, -0.28, 0.12)
    return [borda, face, cora]

def icone_moeda():
    R, C, Bc = plastico("royal", ROYAL), plastico("ceu", CEU), plastico("branco", BRANCO, rough=0.35)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.0, depth=0.26, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    disco = _bevel(bpy.context.active_object, 0.06); disco.data.materials.append(C)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.80, depth=0.30, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    meio = _bevel(bpy.context.active_object, 0.04); meio.data.materials.append(R)
    cif = texto3d("$", tam=1.25, extrude=0.06, bev=0.02, mat=Bc, nome="cifrao"); cif.location = (0, -0.2, -0.02)
    return [disco, meio, cif]
