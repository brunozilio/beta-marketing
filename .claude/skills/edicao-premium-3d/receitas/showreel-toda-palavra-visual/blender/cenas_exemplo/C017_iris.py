# C017 "o Claude não vai editar sem DIRECIONAMENTO TÉCNICO e REFERÊNCIAS" — diafragma de lente (íris) em metal:
# anel de cromo com a escala de f-stops gravada, 9 lâminas escuras. Chega da profundidade quase fechado, "caça" (abre/fecha,
# o anel de foco gira) no "direcionamento", TRAVA com mola no "técnico" (varredura de luz, marcador azul acende) e abre de vez no
# "referências" — o miolo é transparente (o motor mostra as referências POR DENTRO da lente).
# uso: C017_iris.py OUT N TEC REF [frame_teste]     (TEC/REF = quadros relativos do "técnico" e do "referências")
import sys, math, bpy, bmesh
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from cx_util import *
a = args(); OUT = a[0]; N = int(a[1]); TEC = int(a[2]); REF = int(a[3]); TESTE = int(a[4]) if len(a) > 4 else None
sc = setup(res=(1080, 1080), spp=80, n=N, transp_glass=False, view='Standard')
sc.view_settings.exposure = -0.1
cam = camera(loc=(0, -9.4, 0.0), look=(0, 0, 0.0), lens=52)

def anel(r0, r1, d, name, segs=160):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = []
    for y in (-d / 2, d / 2):
        o_ = [bm.verts.new((r1 * math.cos(2 * math.pi * i / segs), y, r1 * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        i_ = [bm.verts.new((r0 * math.cos(2 * math.pi * i / segs), y, r0 * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        vs.append((o_, i_))
    (of, inf), (ob, inb) = vs
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((of[i], of[j], inf[j], inf[i])); bm.faces.new((ob[j], ob[i], inb[i], inb[j]))
        bm.faces.new((of[j], of[i], ob[i], ob[j])); bm.faces.new((inf[i], inf[j], inb[j], inb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.03; bv.segments = 4; bv.limit_method = 'ANGLE'; bv.harden_normals = True
    for p in me.polygons: p.use_smooth = True
    return o

piv = bpy.data.objects.new('iris', None); sc.collection.objects.link(piv)
CROMO = mat_chrome('Cromo', '#E6ECFF', 0.07)
# anel frontal (cromo) + anel de foco recartilhado (metal escovado) atrás
fr = anel(1.86, 2.32, 0.34, 'frente'); fr.data.materials.append(CROMO); fr.parent = piv; fr.location = (0, -0.16, 0)
foco = bpy.data.objects.new('foco', None); sc.collection.objects.link(foco); foco.parent = piv
fa = anel(1.9, 2.24, 0.5, 'focoAnel'); fa.data.materials.append(mat_metal('Escovado', '#3A4256', 0.32)); fa.parent = foco; fa.location = (0, 0.28, 0)
RIB = mat_metal('', '#9AA6C2', 0.18)
for i in range(72):
    ang = 2 * math.pi * i / 72
    r = caixa((0.05, 0.42, 0.07), bevel=0.012, seg=2, name='rib'); r.data.materials.append(RIB); r.parent = foco
    r.location = (2.26 * math.cos(ang), 0.28, 2.26 * math.sin(ang)); r.rotation_euler = (0, -ang, 0)
# escala de f-stops gravada na face do anel frontal (gira com o anel de foco = "ajuste técnico")
esc = bpy.data.objects.new('escala', None); sc.collection.objects.link(esc); esc.parent = piv
BR, bsB = mat_emit('', '#F2F6FF', 1.4)
for k, s in enumerate(['1.4', '2', '2.8', '4', '5.6', '8', '11', '16']):
    ang = math.radians(90 + 21 * (2.5 - k))
    t = texto(s, font='Newsreader-Display-500-Italic.ttf', size=0.2, extrude=0.008, bevel=0.0)
    t.data.materials.append(BR); t.parent = esc
    t.location = (2.09 * math.cos(ang), -0.34, 2.09 * math.sin(ang)); t.rotation_euler = (math.radians(90), -(ang - math.pi / 2), 0)
AZ, bsAZ = mat_emit('Marca', '#3D6BFF', 0.6)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, -0.36, 2.2)); dot = bpy.context.object; dot.data.materials.append(AZ); dot.parent = piv; bpy.ops.object.shade_smooth()
# 9 lâminas (metal escuro acetinado), pivô no anel, giram juntas fechando/abrindo o miolo
LAM = bpy.data.materials.new('Lamina'); LAM.use_nodes = True; b = LAM.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = srgb('#1C2236'); b.inputs['Metallic'].default_value = 0.9; b.inputs['Roughness'].default_value = 0.28
try: b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08
except KeyError: pass
NB = 9; lams = []
def lamina_pts(i, r, phi, M=26, ov=0.32, RO=2.08):
    th0 = 2 * math.pi * i / NB; dth = 2 * math.pi / NB
    v0 = (r * math.cos(th0 + phi), r * math.sin(th0 + phi)); v1 = (r * math.cos(th0 + dth + phi), r * math.sin(th0 + dth + phi))
    inn, out = [], []
    for j in range(M + 1):
        u = (1 + ov) * j / M
        inn.append((v0[0] + u * (v1[0] - v0[0]), v0[1] + u * (v1[1] - v0[1])))
        a_ = th0 + u * dth; out.append((RO * math.cos(a_), RO * math.sin(a_)))
    return inn, out
for i in range(NB):
    me = bpy.data.meshes.new('lam'); bm = bmesh.new()
    inn, out = lamina_pts(i, 1.72, 0.0); y = 0.02 + 0.011 * i
    M_ = len(inn) - 1
    vi = [bm.verts.new((x, y + 0.07 * j / M_, z)) for j, (x, z) in enumerate(inn)]; vo = [bm.verts.new((x, y + 0.07 * j / M_, z)) for j, (x, z) in enumerate(out)]
    for j in range(len(vi) - 1): bm.faces.new((vi[j], vi[j + 1], vo[j + 1], vo[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    L_ = bpy.data.objects.new('lam%d' % i, me); sc.collection.objects.link(L_); L_.data.materials.append(LAM); L_.parent = piv
    sol = L_.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012
    L_.shape_key_add(name='Basis'); kf_ = L_.shape_key_add(name='fechado')
    inn2, out2 = lamina_pts(i, 0.28, math.radians(32))
    for k, (x, z) in enumerate(inn2 + out2): kf_.data[k].co = (x, y + 0.07 * (k % (M_ + 1)) / M_, z)
    lams.append(kf_)
# luz: key alta, rims azuis, softboxes nos reflexos do cromo, contra-luz azul dentro do barril
area('key', (3, -6, 5), (0, 0, 0), 5, 650, '#FFFFFF')
area('rim', (-5, 2, 2.5), (0, 0, 0), 4, 1200, '#5C8DFF')
area('rim2', (5, 2.5, -1.5), (0, 0, 0), 3, 700, '#1A4BFF')
strip('s_top', (0, -3, 6), (0, 0, 0), 10, 1.2, 12, '#FFFFFF')
strip('s_l', (-5.5, -4, 0.3), (0, 0, 0), 0.6, 7, 12, '#DDE6FF')
strip('s_r', (5.5, -3.5, 0.2), (0, 0, 0), 0.4, 7, 8, '#8FB0FF')
sw = strip('s_sweep', (-7, -4.6, 0.4), (0, 0, 0), 0.45, 7, 34, '#FFFFFF')
li = bpy.data.lights.new('barril', 'POINT'); li.color = srgb('#3D6BFF')[:3]; li.energy = 90; li.shadow_soft_size = 1.2
lo = bpy.data.objects.new('barril', li); sc.collection.objects.link(lo); lo.parent = piv; lo.location = (0, 0.9, 0)

# ---------------------------------------------------------------- animação (por quadro, determinística)
def sm(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 4
def mola(x, f=2.2, z=0.32):
    if x <= 0: return 0.0
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * x) * (math.cos(wd * x) + z * w / wd * math.sin(wd * x))
for fq in range(N):
    t = fq / 24.0
    # chegada da profundidade (0..10)
    e = eo(fq / 12.0)
    piv.location = (0, 7.0 * (1 - e), -0.4 * (1 - e))
    yaw = math.radians(-24 * (1 - e) + 9 * math.sin(t * 0.9 + 0.3)); pit = math.radians(14 * (1 - e) + 4 + 3 * math.sin(t * 0.7))
    piv.rotation_euler = (pit, math.radians(-30 * (1 - e)), yaw)
    piv.keyframe_insert('location', frame=fq); piv.keyframe_insert('rotation_euler', frame=fq)
    # abertura: quase fechada → caça → TRAVA (técnico, mola) → abre de vez (referências)
    if fq < TEC:
        cl = 0.8 + 0.13 * math.sin(fq * 0.55) * sm((fq - 4) / 6)
    elif fq < REF:
        cl = 0.8 + (0.5 - 0.8) * mola((fq - TEC) / 24.0)
    else:
        cl = 0.5 + (0.0 - 0.5) * mola((fq - REF) / 24.0, 1.6, 0.45)
    for kf_ in lams:
        kf_.value = cl; kf_.keyframe_insert('value', frame=fq)
    # anel de foco + escala: giram caçando, travam no técnico
    fg = (math.radians(38 * math.sin(fq * 0.42)) * (1 - sm((fq - TEC + 2) / 5))) if fq < TEC + 3 else 0
    if fq >= TEC: fg += math.radians(-6) * (1 - mola((fq - TEC) / 24.0)) * 0
    foco.rotation_euler = (0, fg, 0); esc.rotation_euler = (0, fg * 0.6, 0)
    foco.keyframe_insert('rotation_euler', frame=fq); esc.keyframe_insert('rotation_euler', frame=fq)
def emk(f, v, g):
    f = max(0, min(N - 1, f)); kemit(bsAZ, f, v); kemit(bsB, f, g); li.energy = 90 + 120 * (v - 0.6); li.keyframe_insert('energy', frame=f)
emk(0, 0.6, 1.0); emk(TEC - 1, 0.6, 1.1); emk(TEC + 1, 6.0, 2.6); emk(TEC + 10, 2.2, 1.5); emk(REF, 2.2, 1.5); emk(REF + 3, 4.0, 2.0); emk(N - 1, 2.0, 1.4)
key(sw, 0, location=(-7, -4.6, 0.4)); key(sw, TEC, location=(-7, -4.6, 0.4)); key(sw, min(N - 1, TEC + 14), location=(7, -4.6, 0.4))
teste_ou_render(OUT, TESTE, 0, N - 1)
