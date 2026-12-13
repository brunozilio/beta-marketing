"""Transição 3D "persiana" (roda DENTRO do Blender): a tela vira em lâminas horizontais que giram 180° em cascata
(de cima para baixo). Frente de cada lâmina = cena A, verso = cena B (as duas são sequências de quadros do motor,
trocadas a cada quadro por um handler). Imagem por emissão (sem luz) com escurecimento pelo ângulo -> em repouso o
quadro é idêntico ao do motor; girando, ganha volume. Câmera ortográfica do tamanho do quadro, motion blur do Cycles.
uso: blender -b --factory-startup --python persiana_trans.py -- params.json
params: {"saida": dir, "quadros": D, "a": dir_A, "b": dir_B, "laminas": 9, "cascata": 0.5, "fundo": "#061E55", "amostras": 24}"""
import bpy, math, os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib3d as L

P = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
D = int(P["quadros"])
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
sc = L.reset(1080, 1920, P.get("amostras", 24))
sc.render.film_transparent = False
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.cycles.use_denoising = False                                   # emissão pura: sem ruído; denoiser borraria o quadro
sc.cycles.samples = P.get("amostras", 24)
sc.frame_start, sc.frame_end = 1, D
sc.render.motion_blur_shutter = 0.6
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = L.srgb(P.get("fundo", "#061E55")); w.inputs[1].default_value = 1.0

LW, LH = 10.8, 19.2
# câmera em perspectiva calibrada: o plano y=0 enche o quadro exatamente (repouso = quadro do motor, pixel a pixel);
# girando, a borda da lâmina que vem para a frente cresce -> volume de verdade
LENTE = P.get("lente", 28)
cam = bpy.data.cameras.new("cam"); cam.lens = LENTE; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
co.location = (0, -LH * LENTE / 36, 0); co.rotation_euler = (math.radians(90), 0, 0); sc.camera = co

A = sorted(glob.glob(os.path.join(P["a"], "*.png"))); Bq = sorted(glob.glob(os.path.join(P["b"], "*.png")))
img_a = bpy.data.images.load(A[0]); img_b = bpy.data.images.load(Bq[0])

def mat_img(nome, img):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Cubic"; tex.extension = "EXTEND"  # Cubic = quadro nítido na lâmina
    uv = nt.nodes.new("ShaderNodeUVMap")
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])                 # 1 de frente, 0 de lado
    k = nt.nodes.new("ShaderNodeMapRange"); k.inputs["To Min"].default_value = 0.42; k.inputs["To Max"].default_value = 1.0
    nt.links.new(inv.outputs[0], k.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs["Fac"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mul.inputs["Color1"])
    cmb = nt.nodes.new("ShaderNodeCombineColor")
    for c in ("Red", "Green", "Blue"): nt.links.new(k.outputs["Result"], cmb.inputs[c])
    nt.links.new(cmb.outputs["Color"], mul.inputs["Color2"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    nt.links.new(mul.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m

mA, mB = mat_img("A", img_a), mat_img("B", img_b)
mBorda = bpy.data.materials.new("borda"); mBorda.use_nodes = True
mBorda.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = L.srgb("#0A2A6E")
mBorda.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = L.srgb("#0A2A6E")
mBorda.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6

import bmesh
N = int(P.get("laminas", 9)); h = LH / N; esp = P.get("espessura", 0.10)
CASC = P.get("cascata", 0.5); DUR_L = D * (1 - CASC)                      # cada lâmina gira em DUR_L quadros
for i in range(N):                                                        # i = 0 no topo
    yc = LH / 2 - h * (i + 0.5)
    me = bpy.data.meshes.new(f"l{i}"); bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    x0, x1, z0, z1 = -LW / 2, LW / 2, -h / 2, h / 2
    v = lambda x, y, z: bm.verts.new((x, y, z))
    f0 = [v(x0, -esp / 2, z0), v(x1, -esp / 2, z0), v(x1, -esp / 2, z1), v(x0, -esp / 2, z1)]   # frente (-Y, câmera)
    b0 = [v(x1, esp / 2, z0), v(x0, esp / 2, z0), v(x0, esp / 2, z1), v(x1, esp / 2, z1)]       # verso (+Y)
    ff = bm.faces.new(f0); fb = bm.faces.new(b0)
    va0, va1 = (yc - h / 2 + LH / 2) / LH, (yc + h / 2 + LH / 2) / LH                     # faixa da imagem desta lâmina
    for lp, uvc in zip(ff.loops, [(0, va0), (1, va0), (1, va1), (0, va1)]): lp[uvl].uv = uvc
    # verso: depois de girar 180° no eixo X ele fica de cabeça para baixo -> UV invertido em V (e mesma faixa)
    for lp, uvc in zip(fb.loops, [(1, va1), (0, va1), (0, va0), (1, va0)]): lp[uvl].uv = uvc
    lados = [bm.faces.new([f0[0], f0[1], b0[0], b0[1]][::-1] if False else [f0[1], f0[0], b0[1], b0[0]]),
             bm.faces.new([f0[3], f0[2], b0[3], b0[2]]),
             bm.faces.new([f0[0], f0[3], b0[2], b0[1]]), bm.faces.new([f0[2], f0[1], b0[0], b0[3]])]
    ff.material_index, fb.material_index = 0, 1
    for f in lados: f.material_index = 2
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"l{i}", me); sc.collection.objects.link(o)
    me.materials.append(mA); me.materials.append(mB); me.materials.append(mBorda)
    o.location = (0, 0, yc)
    q0 = 1 + i * (D * CASC / max(1, N - 1))
    f = 0.0
    while f <= D + 1:
        u = min(1.0, max(0.0, (f - q0) / DUR_L))
        e = 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2              # ease in-out cúbico
        o.rotation_euler = (math.pi * e, 0, 0)
        o.location = (0, -0.45 * math.sin(math.pi * e) * h, yc)             # a lâmina avança para a câmera ao girar
        o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("location", frame=f)
        f += 0.5

def troca(scene, *_):
    k = int(scene.frame_current) - 1
    img_a.filepath = A[min(max(k, 0), len(A) - 1)]; img_b.filepath = Bq[min(max(k, 0), len(Bq) - 1)]
    img_a.reload(); img_b.reload()

bpy.app.handlers.frame_change_pre.append(troca)
sc.render.filepath = os.path.join(P["saida"], "")
if P.get("so_quadros"):
    for q in P["so_quadros"]:
        sc.frame_set(q); sc.render.filepath = os.path.join(P["saida"], f"{q:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("persiana ok", P["saida"])
