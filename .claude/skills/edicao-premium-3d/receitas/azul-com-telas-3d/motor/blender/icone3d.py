"""Ícone 3D ANIMADO (roda DENTRO do Blender): modela o ícone com curvas precisas (coração paramétrico, escudo com
cantos em arco, documento com dobra), anima a entrada por keyframes (mola de escala com overshoot + giro que assenta),
flutuação leve e saída (encolhe girando). Plástico com verniz nas cores da identidade, AgX Punchy, motion blur.
Saída RGBA quadrada: o ícone (caixa nominal de 2 unidades) ocupa 50% da largura do quadro -> no motor, quadro = 2 x larg.
uso: blender -b --factory-startup --python icone3d.py -- params.json
params: {"saida": dir, "quadros": N, "icone": "casa|escudo|doc|aliancas", "res": 512, "amostras": 48,
         "giro": -150, "saida_q": 7, "so_quadros": [...]}"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib3d as L

P = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
NQ = int(P["quadros"])
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
RES = P.get("res", 512)
sc = L.reset(RES, RES, P.get("amostras", 48))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = P.get("look", "AgX - Punchy")
sc.frame_start, sc.frame_end = 0, NQ - 1
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = L.srgb("#DCE6FF"); w.inputs[1].default_value = 0.35

ROYAL, CEU, BRANCO, LINHA = "#0855E0", "#14AEF5", "#F4F6FA", "#AFC0DD"
mR = L.plastico("royal", ROYAL, rough=0.26, coat=0.7)
mC = L.plastico("ceu", CEU, rough=0.26, coat=0.7)
mB = L.plastico("branco", BRANCO, rough=0.30, coat=0.5, emis=0.10)
mL = L.plastico("linha", LINHA, rough=0.4, coat=0.2)

def poly(pontos, mat, extrude, bev, nome, y=0.0):
    """contorno fechado denso (POLY) -> sólido extrudado com bisel, de pé de frente para a câmera (-Y)"""
    lim = []
    for q in pontos:
        if not lim or math.dist(q, lim[-1]) > 1e-4: lim.append(q)
    if math.dist(lim[0], lim[-1]) < 1e-4: lim.pop()
    pontos = lim
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = extrude; cu.bevel_depth = bev; cu.bevel_resolution = 6
    sp = cu.splines.new("POLY"); sp.points.add(len(pontos) - 1); sp.use_cyclic_u = True; sp.use_smooth = True
    for p, (x, z) in zip(sp.points, pontos): p.co = (x, z, 0, 1)
    o = bpy.data.objects.new(nome, cu); sc.collection.objects.link(o)
    o.data.materials.append(mat); o.rotation_euler = (math.radians(90), 0, 0); o.location.y = y
    return o

def solido(pontos, mat, esp, bev, nome, y=0.0):
    """contorno com pontas agudas (coração): n-gon extrudado + bisel com trava (o bisel de curva estoura em agulha)"""
    me = bpy.data.meshes.new(nome); bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in pontos]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, esp, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o)
    o.location.y = y - esp / 2
    b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = 5; b.limit_method = "ANGLE"
    b.angle_limit = math.radians(40); b.use_clamp_overlap = True
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    for pg in me.polygons: pg.use_smooth = True
    me.materials.append(mat)
    return o

def tubo(pontos, mat, raio, nome, y=0.0):
    """traço com espessura redonda (check, linhas): curva aberta com bevel circular e tampas"""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = raio; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pontos) - 1)
    for p, (x, z) in zip(sp.points, pontos): p.co = (x, 0, z, 1)
    o = bpy.data.objects.new(nome, cu); sc.collection.objects.link(o)
    o.data.materials.append(mat); o.location.y = y
    return o

def arco(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]

def ret_arred(w, h, r, n=10, cx=0.0, cy=0.0):
    x, y = w / 2 - r, h / 2 - r
    return (arco(cx + x, cy + y, r, 0, 90, n) + arco(cx - x, cy + y, r, 90, 180, n) +
            arco(cx - x, cy - y, r, 180, 270, n) + arco(cx + x, cy - y, r, 270, 360, n))

def coracao(esc=1.0, cx=0.0, cy=0.0, n=120):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 17 * esc, cy + (y + 2.5) / 17 * esc))
    return pts

def escudo_contorno(esc=1.0):
    meia = [(x, 1.02 + 0.05 * (1 - (x / 0.76) ** 2)) for x in [0.76 * i / 10 for i in range(11)]]
    meia += arco(0.76, 0.78, 0.24, 90, 0, 10)[1:]
    meia += [(1.0, 0.78 - 0.68 * i / 6) for i in range(1, 7)]
    for i in range(1, 25):                                        # bezier quadrática até a ponta
        u = i / 24; p0, c, p1 = (1.0, 0.10), (0.92, -0.40), (0.0, -1.20)
        meia.append(((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
                     (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1]))
    esq = [(-x, y) for x, y in reversed(meia[1:-1])]
    return [(x * esc, y * esc) for x, y in meia + esq]

# ---------------------------------------------------------------- modelos
def casa():
    corpo = L.caixa((1.46, 1.10, 1.10), (0, 0, 0.55), mB, 0.08, "corpo")
    tel = L.prisma_telhado(1.46, 1.10, 0.78, (0, 0, 1.08), mR, beiral=0.14)
    cham = L.caixa((0.22, 0.24, 0.48), (0.40, 0.12, 1.50), mR, 0.05, "chamine")
    porta = L.caixa((0.40, 0.14, 0.64), (0.0, -0.56, 0.33), mR, 0.07, "porta")
    return [corpo, tel, cham, porta]

def escudo():
    borda = poly(escudo_contorno(1.04), mC, 0.13, 0.05, "borda")
    face = poly(escudo_contorno(0.86), mR, 0.17, 0.045, "face", y=-0.06)
    cora = solido(coracao(0.56, 0, 0.08), mB, 0.16, 0.05, "coracao", y=-0.30)
    return [borda, face, cora]

def doc():
    W, H, r, d = 1.46, 1.86, 0.13, 0.40
    x1, y1 = W / 2, H / 2
    cont = ([(x1 - d, y1)] + arco(-x1 + r, y1 - r, r, 90, 180, 10) + arco(-x1 + r, -y1 + r, r, 180, 270, 10)
            + arco(x1 - r, -y1 + r, r, 270, 360, 10) + [(x1, y1 - d)])
    papel = poly(cont, mB, 0.07, 0.03, "papel")
    dobra = poly([(x1 - d, y1), (x1 - d, y1 - d), (x1, y1 - d)], mL, 0.05, 0.02, "dobra", y=-0.08)
    objs = [papel, dobra]
    for i, (yy, ww) in enumerate([(0.52, 0.60), (0.24, 0.94), (-0.04, 0.94), (-0.32, 0.56)]):
        x0 = -W / 2 + 0.26
        objs.append(tubo([(x0, yy), (x0 + ww, yy)], mL, 0.045, f"linha{i}", y=-0.10))
    selo = poly(ret_arred(0.86, 0.86, 0.43, 16, 0.50, -0.66), mC, 0.10, 0.04, "selo", y=-0.16)
    chk = tubo([(0.30, -0.66), (0.44, -0.80), (0.72, -0.50)], mB, 0.065, "check", y=-0.30)
    return objs + [selo, chk]

def aliancas():
    """duas alianças ENTRELAÇADAS de verdade: os planos se cruzam no eixo que liga os centros (inclinação de 25° para
    cada lado) -> cada anel passa pelo furo do outro, com folga de ~0,16 entre os tubos (antes elas se atravessavam
    e a interseção das malhas parecia um corte)"""
    out = []
    Rm, rm, dm, beta = 0.70, 0.13, 0.42, math.radians(25)
    for dx, tilt, mat in ((-dm, beta, mB), (dm, -beta, mR)):
        bpy.ops.mesh.primitive_torus_add(major_radius=Rm, minor_radius=rm, major_segments=160, minor_segments=40,
                                         location=(dx, 0, 0), rotation=(math.radians(90) + tilt, 0, 0))
        t = bpy.context.active_object; t.data.materials.append(mat)
        for f in t.data.polygons: f.use_smooth = True
        out.append(t)
    bpy.context.view_layer.update()
    topo = out[1].matrix_world @ Vector((0, Rm + rm * 0.9, 0))           # topo do anel azul (+Y local do toro)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.16, location=topo)
    gema = bpy.context.active_object; gema.data.materials.append(mC); out.append(gema)
    return out

def coracao_pulso():
    """saúde: coração royal com linha de batimento branca"""
    cor = solido(coracao(1.9, 0, 0.0), mR, 0.34, 0.07, "coracao")
    pul = tubo([(-0.95, 0.02), (-0.38, 0.02), (-0.22, 0.30), (-0.02, -0.34), (0.16, 0.22), (0.30, 0.02), (0.95, 0.02)],
               mB, 0.085, "pulso", y=-0.24)
    return [cor, pul]

def moeda():
    """dinheiro: moeda azul-céu com miolo royal e cifrão branco em relevo"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.0, depth=0.24, rotation=(math.radians(90), 0, 0))
    disco = L._bevel(bpy.context.active_object, 0.06); disco.data.materials.append(mC)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.80, depth=0.30, rotation=(math.radians(90), 0, 0))
    meio = L._bevel(bpy.context.active_object, 0.04); meio.data.materials.append(mR)
    cif = L.texto3d("$", tam=1.2, extrude=0.06, bev=0.02, mat=mB, nome="cifrao"); cif.location = (0, -0.22, -0.02)
    return [disco, meio, cif]

def calendario():
    """revisão anual: folha branca, faixa royal no topo, argolas, grade de dias e um dia marcado azul-céu"""
    corpo = poly(ret_arred(1.70, 1.62, 0.14, 10, 0, -0.10), mB, 0.08, 0.03, "folha")
    topo = poly(ret_arred(1.70, 0.42, 0.14, 10, 0, 0.62), mR, 0.10, 0.03, "topo", y=-0.03)
    objs = [corpo, topo]
    for dx in (-0.42, 0.42):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.04, location=(dx, -0.10, 0.86),
                                         rotation=(0, math.radians(90), 0))
        t = bpy.context.active_object; t.data.materials.append(mR); objs.append(t)
    for i in range(3):
        for j in range(4):
            m = mC if (i, j) == (1, 2) else mL
            objs.append(poly(ret_arred(0.24, 0.20, 0.05, 6, -0.54 + j * 0.36, 0.14 - i * 0.32), m, 0.03, 0.015, f"d{i}{j}", y=-0.08))
    return objs

def presente():
    """presente: caixa royal, fita branca em cruz e laço"""
    caixa = L.caixa((1.5, 1.1, 1.1), (0, 0, -0.30), mR, 0.06, "caixa")
    tampa = L.caixa((1.64, 1.22, 0.30), (0, 0, 0.36), mR, 0.05, "tampa")
    f1 = L.caixa((0.24, 1.26, 1.44), (0, 0, -0.10), mB, 0.03, "fita1")
    f2 = L.caixa((1.68, 0.24, 1.44), (0, -0.01, -0.10), mB, 0.03, "fita2")
    objs = [caixa, tampa, f1, f2]
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.07, location=(0.24 * s, 0, 0.66),
                                         rotation=(math.radians(90), math.radians(25 * s), 0))
        t = bpy.context.active_object; t.data.materials.append(mB); t.scale = (1.0, 0.6, 1.0); objs.append(t)
    return objs

def cruz():
    """saúde/hospital: placa branca arredondada com cruz royal em relevo"""
    placa = poly(ret_arred(1.8, 1.8, 0.36, 12), mB, 0.12, 0.05, "placa")
    a_, b_ = 0.22, 0.64                                            # cruz em peça única (duas barras sobrepostas = mancha)
    pts = [(-a_, b_), (a_, b_), (a_, a_), (b_, a_), (b_, -a_), (a_, -a_), (a_, -b_), (-a_, -b_), (-a_, -a_), (-b_, -a_),
           (-b_, a_), (-a_, a_)]
    c = solido(pts, mR, 0.16, 0.05, "cruz", y=-0.16)
    return [placa, c]

objs = {"casa": casa, "escudo": escudo, "doc": doc, "aliancas": aliancas, "coracao": coracao_pulso, "moeda": moeda,
        "calendario": calendario, "presente": presente, "cruz": cruz}[P["icone"]]()
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centro = (mn + mx) / 2; tam = max(mx.x - mn.x, mx.z - mn.z)
pivo = bpy.data.objects.new("pivo", None); sc.collection.objects.link(pivo)
for o in objs:
    o.parent = pivo; o.location -= centro
k = 2.0 / tam
L.luzes(1.0)
for o in sc.objects:
    if o.type == "LIGHT": o.data.energy *= 0.62
D = 1.0 / math.tan(math.atan(18 / 85))                         # 4 unidades de largura visível (2 / tan(meio FOV))
L.camera((0, -D * 2 * math.cos(math.radians(9)), D * 2 * math.sin(math.radians(9))), (0, 0, 0), lente=85)

# ---------------------------------------------------------------- animação (keyframes a cada meio quadro)
GIRO, SAI = math.radians(P.get("giro", -150)), P.get("saida_q", 7)
f = -1.0
while f <= NQ:
    e = max(0.0, f)
    s = 1 - math.exp(-0.42 * e) * math.cos(0.62 * e)            # mola: 0 -> 1.12 (q5) -> 0.985 (q10) -> 1
    rz = GIRO * math.exp(-0.30 * e) * math.cos(0.40 * e)
    lig = min(1.0, e / 14)
    z = 0.035 * math.sin(2 * math.pi * e / 60) * lig
    rz += math.radians(6) * math.sin(2 * math.pi * e / 84) * lig
    rx = math.radians(8) * math.exp(-0.25 * e) * math.sin(0.5 * e)
    fim = (NQ - 1) - f
    if fim < SAI:
        u = 1 - max(0.0, fim) / SAI
        s *= 1 - u * u; rz += math.radians(70) * u * u
    pivo.scale = (k * max(s, 1e-4),) * 3
    pivo.rotation_euler = (rx, 0, rz)
    pivo.location = (0, 0, z)
    pivo.keyframe_insert("scale", frame=f); pivo.keyframe_insert("rotation_euler", frame=f); pivo.keyframe_insert("location", frame=f)
    f += 0.5

sc.render.filepath = os.path.join(P["saida"], "")
if P.get("so_quadros"):
    for q in P["so_quadros"]:
        sc.frame_set(q); sc.render.filepath = os.path.join(P["saida"], f"{q:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("icone3d ok", P["saida"])
