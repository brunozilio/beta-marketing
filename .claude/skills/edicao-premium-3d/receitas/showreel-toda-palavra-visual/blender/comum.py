# Base comum das cenas Blender do showreel v3: Cycles na GPU (OptiX na NVIDIA, Metal no Mac), RGBA com vidro transparente,
# luz de estúdio (softboxes que só aparecem nos reflexos) e materiais da marca.
import bpy, math, os
from mathutils import Vector, Euler

import os as _os
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
FONTS = _os.path.join(_AQUI, 'fontes') + '/'
SVG_SIMBOLO = _os.path.join(_AQUI, '..', 'motor', 'assets', 'favicon.svg')   # símbolo da marca (troque o favicon.svg para outra marca)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

def gpu_cycles(prefs):
    # liga a primeira família de GPU com dispositivo (OptiX/CUDA na NVIDIA, Metal no Mac); None = CPU
    for tipo in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: prefs.compute_device_type = tipo
        except TypeError: continue
        prefs.refresh_devices()
        if any(d.type == tipo for d in prefs.devices):
            for d in prefs.devices: d.use = (d.type == tipo)
            return tipo
    return None

def setup(res=(1080, 1080), spp=96, n=48, transp_glass=True, view='AgX'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    tipo = gpu_cycles(prefs)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU' if tipo else 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPTIX' if tipo == 'OPTIX' else 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 12; sc.cycles.transmission_bounces = 12; sc.cycles.glossy_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True; sc.cycles.film_transparent_glass = transp_glass
    sc.render.fps = 24; sc.frame_start, sc.frame_end = 0, n - 1
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = view
    # mundo = estúdio procedural (só aparece nos reflexos/refrações): faixa branca no horizonte, azul embaixo, navy em cima
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    cr = nt.nodes.new('ShaderNodeValToRGB'); mp = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs[0])
    mp.inputs['From Min'].default_value = -1; mp.inputs['From Max'].default_value = 1
    nt.links.new(mp.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0])
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = srgb('#1A4BFF'); el[1].position = 1.0; el[1].color = srgb('#02040A')
    for pos, col in [(0.36, '#0A1430'), (0.47, '#DDE6FF'), (0.505, '#FFFFFF'), (0.53, '#8FB0FF'), (0.6, '#050915'), (0.8, '#0A0D14')]:
        e = el.new(pos); e.color = srgb(col)
    bg.inputs[1].default_value = 1.4
    return sc

def camera(loc=(0, -6, 0), look=(0, 0, 0), lens=60, dof=None):
    c = bpy.data.cameras.new('Cam'); c.lens = lens
    o = bpy.data.objects.new('Cam', c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; d = Vector(look) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = dof[1]
    bpy.context.scene.camera = o
    return o

def area(name, loc, look, size, energy, col='#FFFFFF', shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = srgb(col)[:3]; l.shape = shape; l.size = size
    if size_y: l.size_y = size_y
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def strip(name, loc, look, w, h, strength, col='#FFFFFF'):
    """softbox que só aparece nos reflexos (cromo/vidro), invisível para a câmera"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(col); e.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], out.inputs[0]); o.data.materials.append(m)
    o.visible_camera = False; o.visible_shadow = False
    return o

def mat_chrome(name='Cromo', tint='#E8EEFF', rough=0.06):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(tint); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = rough
    return m

def mat_glass(name='Vidro', tint='#DCE6FF', rough=0.03, ior=1.47):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(tint); b.inputs['Roughness'].default_value = rough
    b.inputs['IOR'].default_value = ior; b.inputs['Transmission Weight'].default_value = 1.0
    return m

def mat_emit(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(col); b.inputs['Emission Color'].default_value = srgb(col); b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = 0.25
    return m, b

def texto(body, font='Newsreader-Display-500-Italic.ttf', size=1.0, extrude=0.1, bevel=0.012, align='CENTER'):
    cu = bpy.data.curves.new('T_' + body, 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(FONTS + font)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 5; cu.align_x = align; cu.align_y = 'CENTER'
    cu.resolution_u = 24
    o = bpy.data.objects.new('T_' + body, cu); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90), 0, 0)          # de pé, olhando para -Y (câmera)
    return o

def simbolo(depth=0.18, bevel=0.02, width=1.0):
    """símbolo oficial (6 barras do favicon.svg) extrudado; largura total = width"""
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=SVG_SIMBOLO)
    objs = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    o.location = (0, 0, 0); bpy.context.view_layer.update()
    dims = o.dimensions; s = width / max(dims.x, 1e-6); o.scale = (s, s, s)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.extrude = depth / 2; o.data.bevel_depth = bevel; o.data.bevel_resolution = 4; o.data.resolution_u = 24
    o.rotation_euler = (math.radians(90), 0, 0)
    for c in list(o.users_collection): c.objects.unlink(o)
    bpy.context.scene.collection.objects.link(o)
    return o

def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(data_path=k, frame=f)

def ease(o, interp='BEZIER', easing='AUTO'):
    if o.animation_data and o.animation_data.action:
        act = o.animation_data.action
        fcs = []
        try: fcs = list(act.fcurves)
        except AttributeError:
            for layer in act.layers:
                for strip_ in layer.strips:
                    for cb in strip_.channelbags: fcs += list(cb.fcurves)
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = interp; kp.easing = easing

def render(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene; sc.render.filepath = out_dir.rstrip('/') + '/'
    bpy.ops.render.render(animation=True)

def simbolo_vidro(largura=2.0, prof=None, nucleo=2.2, nome='SIMB'):
    """Símbolo oficial no estilo do SITE: 6 pílulas de VIDRO separadas (geometria exata do favicon 260x227), cada uma com um
    núcleo azul emissivo por dentro (como simbolo_e.py do site). Devolve (pivo, pecas_vidro, mats_nucleo). Frente para -Y."""
    import bmesh
    S = largura / 260.0; prof = prof if prof is not None else 0.62 * S / 0.018
    R = 26
    PECAS = [(0, 0, 102, 63, True, False), (111, 0, 260, 63, False, True), (0, 82, 102, 145, True, False),
             (111, 82, 184, 145, False, True), (0, 164, 102, 227, True, False), (111, 164, 260, 227, False, True)]
    vid = bpy.data.materials.new(nome + '_VIDRO'); vid.use_nodes = True; b = vid.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.86, 0.92, 1.0, 1); b.inputs['Roughness'].default_value = 0.025
    b.inputs['IOR'].default_value = 1.47; b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.02
    def nuc():
        m = bpy.data.materials.new(nome + '_NUCLEO'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.010, 0.072, 1.0, 1); em.inputs[1].default_value = nucleo
        out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0]); return m, em
    NUC, EM = nuc()
    def peca(x0, y0, x1, y1, le, ld, encolhe=0.0, p=prof):
        x0 += encolhe; y0 += encolhe; x1 -= encolhe; y1 -= encolhe; r = max(1, R - encolhe)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        bpy.ops.mesh.primitive_cube_add(size=1, location=((cx - 130) * S, 0, (113.5 - cy) * S)); o = bpy.context.object
        o.scale = ((x1 - x0) * S, p - encolhe * S * 2, (y1 - y0) * S); bpy.ops.object.transform_apply(scale=True)
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = (0.07 / 0.018) * S - encolhe * S * 0.5; bv.segments = 8; bv.limit_method = 'ANGLE'
        bpy.ops.object.shade_smooth()
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); lado = []
        xs = [v.co.x for v in bm.verts]; xmin, xmax = min(xs), max(xs)
        for e in bm.edges:
            a, c = e.verts
            if abs(a.co.x - c.co.x) < 1e-6 and abs(a.co.z - c.co.z) < 1e-6:
                if (le and abs(a.co.x - xmin) < 1e-6) or (ld and abs(a.co.x - xmax) < 1e-6): lado.append(e)
        if lado: bmesh.ops.bevel(bm, geom=lado, offset=r * S, offset_type='OFFSET', segments=16, profile=0.5, affect='EDGES')
        bm.to_mesh(me); bm.free(); return o
    piv = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(piv)
    pecas = []
    for (x0, y0, x1, y1, le, ld) in PECAS:
        v = peca(x0, y0, x1, y1, le, ld); v.data.materials.append(vid)
        n = peca(x0, y0, x1, y1, le, ld, encolhe=9, p=prof * 0.48); n.data.materials.append(NUC)
        n.parent = v; n.matrix_parent_inverse = v.matrix_world.inverted()
        v.parent = piv; pecas.append(v)
    return piv, pecas, EM
