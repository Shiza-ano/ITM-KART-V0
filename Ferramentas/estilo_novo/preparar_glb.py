# Prepara os karts gerados por IA (GLB do TRELLIS) para a garagem de teste, com as definições de ia_karts.py.
# Por ordem (para cada kart):
#   1. importa o GLB, tira a textura de cor (tex_<kart>.png), vira a frente para +Y, escala para 210 cm, assenta no chão
#   2. LIMPEZA: tira o chão que alguns trazem e as migalhas soltas (< 2 cm)
#   3. SIMETRIA: fica com o lado esquerdo (o da imagem de conceito) e espelha-o
#   4. RODAS: apaga as rodas da IA (medidas nas vistas com grelha); as nossas entram no jogo nesses pivôs
#   5. PEÇAS MECÂNICAS: apaga o que a IA fez mal (CORTES: volante, banco...) e põe as nossas
#   6. ALISAR leve (mantém o volume) e aliviar para ~45 mil triângulos (o nível 2 para ~18 mil)
#   7. EMBLEMA ITM colado dos dois lados
#   8. exporta o LENDA (kg_ia_<kart>_5), a CARROÇARIA a meio (kg_ia_<kart>_2, só a parte de baixo) e o ESQUELETO
#      (kg_ia_<kart>_1: chassis de tábuas, tubos com a forma do kart, banco e volante), e estiliza a textura
#      (estilizar_textura.py: cores chapadas; e tex_<kart>_meio.png meio desbotada para o nível 4)
# Uso: python3 Ferramentas/estilo_novo/preparar_glb.py -- <pasta com os GLB> <kart> [vistas]
#      "vistas" só normaliza e tira as vistas de lado, frente e cima com grelha (para medir rodas e peças).
import bpy, bmesh, sys, os, math, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import blender_comum as bc
from mathutils import Vector, Matrix
from ia_karts import CONFIG
a = sys.argv[sys.argv.index('--') + 1:]
pasta, nome = a[0], a[1]; so_vistas = len(a) > 2 and a[2] == 'vistas'
C = CONFIG[nome]
VISTAS = os.environ.get('VISTAS', '/tmp')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, C['glb']))
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
o.data.transform(Matrix.Rotation(math.radians(C['rodar']), 4, 'Z'))
m = o.material_slots[0].material; bsdf = m.node_tree.nodes.get('Principled BSDF'); img = None
for l in m.node_tree.links:
    if l.to_node == bsdf and l.to_socket.name == 'Base Color': img = l.from_node.image
TEXF = os.path.join(os.environ.get('TMPTEX', '/tmp'), 'tex_%s.png' % nome)     # a textura já não vai para o jogo: as cores passam para materiais lisos
if not so_vistas:
    img.filepath_raw = TEXF; img.file_format = 'PNG'; img.save()
m.name = nome
bc.ativo(o)

def ilhas(bm):
    bm.verts.ensure_lookup_table(); vistos = set(); res = []
    for v0 in bm.verts:
        if v0.index in vistos: continue
        ilha = []; pilha = [v0]; vistos.add(v0.index)
        while pilha:
            v = pilha.pop(); ilha.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in vistos: vistos.add(w.index); pilha.append(w)
        res.append(ilha)
    return res

def tam_ilha(ilha): return [max(v.co[i] for v in ilha) - min(v.co[i] for v in ilha) for i in range(3)]

# 2a. chão: alguns GLB trazem uma placa por baixo (ilha larga e quase plana) -> fora antes de medir
bm = bmesh.new(); bm.from_mesh(o.data)
if C.get('chao'):
    fora = []
    lim = [max(abs(v.co[i]) for v in bm.verts) for i in range(2)]
    zmin = min(v.co.z for v in bm.verts); dim = max(lim) * 2
    for il in ilhas(bm):
        t = tam_ilha(il)
        borda = any(max(abs(v.co[i]) for v in il) > lim[i] * 0.97 for i in range(2))
        # placa larga e baixa, ou bocado fino de placa a tocar na borda
        zmax = max(v.co.z for v in il)
        if (max(t[0], t[1]) > 0.6 and t[2] < 0.08) or (t[2] < 0.01 and borda) or (t[2] < 0.012 * dim and zmax < zmin + 0.035 * dim): fora += il
    bmesh.ops.delete(bm, geom=fora, context='VERTS')
    print('chão: apagados', len(fora), 'vértices')
bm.to_mesh(o.data); bm.free()

def caixa_lim():
    vs = [v.co for v in o.data.vertices]; return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
# migalhas ANTES de medir (senão um grão solto longe do kart estraga a escala)
mn, mx = caixa_lim(); dim = max(b - a_ for a_, b in zip(mn, mx))
bm = bmesh.new(); bm.from_mesh(o.data)
fora = [v for il in ilhas(bm) if len(il) < 60 and max(tam_ilha(il)) < 0.01 * dim for v in il]
bmesh.ops.delete(bm, geom=fora, context='VERTS'); bm.to_mesh(o.data); bm.free()
mn, mx = caixa_lim(); k = 210 / (mx[1] - mn[1])
o.data.transform(Matrix.Scale(k, 4)); mn, mx = caixa_lim()
o.data.transform(Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2])))
# 2b. migalhas
bm = bmesh.new(); bm.from_mesh(o.data)
fora = [v for il in ilhas(bm) if len(il) < 60 and max(tam_ilha(il)) < 2 for v in il]
bmesh.ops.delete(bm, geom=fora, context='VERTS'); print('limpeza: apagados', len(fora), 'vértices soltos')
# 3. simetria
if C.get('simetria', True):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
bm.to_mesh(o.data); bm.free()
if C.get('simetria', True):
    md = o.modifiers.new('esp', 'MIRROR'); md.use_axis[0] = True; md.use_clip = True; md.use_mirror_merge = True; md.merge_threshold = 0.3
    bc.aplicar(o)
mn, mx = caixa_lim(); print('TAM', [round(b - a_, 1) for a_, b in zip(mn, mx)])

def vistas(prefixo):
    """lado esquerdo, frente e cima, ortográficas, 2 px = 1 cm, grelha de 10 cm (linhas grossas de 50 em 50)"""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_object_outline = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (1, 1, 1)
    gm = bpy.data.materials.new('grelha'); gm.diffuse_color = (0.35, 0.35, 0.4, 1)
    grelha = []
    def linha(loc, esc):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); q = bpy.context.object; q.scale = esc; q.data.materials.append(gm); grelha.append(q)
    for g in range(-13, 14):
        linha((-90, g * 10, 70), (0.1, 0.25 if g % 5 else 0.7, 160))
        linha((g * 10, 0, -2), (0.25 if g % 5 else 0.7, 280, 0.1))
    for g in range(0, 15):
        linha((-90, 0, g * 10), (0.1, 280, 0.25 if g % 5 else 0.7))
    bpy.ops.object.camera_add(); c = bpy.context.object; sc.camera = c; c.data.type = 'ORTHO'
    for nomev, loc, alvo, res, esc in (('lado', (-400, 0, 70), (0, 0, 70), (560, 280), 280), ('frente', (0, 400, 70), (0, 0, 70), (280, 280), 140),
                                      ('cima', (0, 0, 400), None, (280, 560), 280)):
        c.location = loc; c.data.ortho_scale = esc
        c.rotation_euler = (0, 0, 0) if alvo is None else (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.join(VISTAS, '%s_%s.png' % (prefixo, nomev)); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(c, do_unlink=True)
    for q in grelha: bpy.data.objects.remove(q, do_unlink=True)

if so_vistas:
    vistas(nome); sys.exit(0)

# 4. rodas da IA: cilindros (lado esquerdo e espelho) -> fora
bm = bmesh.new(); bm.from_mesh(o.data)
fora = set()
for (yc, R, xo, W) in C.get('rodas', []):
    for v in bm.verts:
        if xo - 1 <= -abs(v.co.x) <= xo + W + 1 and (v.co.y - yc) ** 2 + (v.co.z - R) ** 2 < (R * 1.06) ** 2: fora.add(v)
# 5. peças mal feitas: caixas |x| <= cx, y0..y1, z0..z1
for (cx, y0, y1, z0, z1) in C.get('cortes', []):
    for v in bm.verts:
        if abs(v.co.x) <= cx and y0 <= v.co.y <= y1 and z0 <= v.co.z <= z1: fora.add(v)
bmesh.ops.delete(bm, geom=list(fora), context='VERTS'); bm.to_mesh(o.data); bm.free()
print('rodas e peças da IA apagadas:', len(fora), 'vértices')
# 6. CARROÇARIA REFEITA (v0.9e): a superfície da IA ("derretida", com a cor borrada na textura) é refeita como uma
#    peça contínua e limpa (remesh em voxels de VOXEL cm + alisar), e cada face fica com UMA cor lisa da paleta do kart
#    (lida da textura já estilizada no sítio mais próximo do modelo original). As cores passam a ser materiais
#    "cor_rrggbb" (sem textura), como nos nossos karts; um filtro de vizinhança tira os salpicos.
import numpy as np
from PIL import Image
from mathutils.bvhtree import BVHTree
subprocess.run(['python3', os.path.join(AQUI, 'estilizar_textura.py'), TEXF, '12'], check=False)
tex = np.array(Image.open(TEXF).convert('RGB'))
th, tw = tex.shape[:2]
orig = o.copy(); orig.data = o.data.copy(); bpy.context.collection.objects.link(orig)
bm0 = bmesh.new(); bm0.from_mesh(orig.data); bmesh.ops.triangulate(bm0, faces=bm0.faces[:]); bm0.faces.ensure_lookup_table()
uvl0 = bm0.loops.layers.uv.active
arv0 = BVHTree.FromBMesh(bm0)
# (o remesh em voxels fechava as formas finas - asas, cornos - por isso a malha fica a da IA, só alisada)
md = o.modifiers.new('lis', 'LAPLACIANSMOOTH'); md.iterations = C.get('alisar', 6); md.lambda_factor = 0.45; md.use_volume_preserve = True; bc.aplicar(o)
d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = min(1.0, 50000 / max(1, len(o.data.polygons))); bc.aplicar(o)
bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
from mathutils.geometry import barycentric_transform
cor_face = []
for f_ in bm.faces:
    c_ = f_.calc_center_median()
    loc, nrm, idx, dist = arv0.find_nearest(c_)
    t = bm0.faces[idx]; ls = t.loops
    uv = barycentric_transform(loc, ls[0].vert.co, ls[1].vert.co, ls[2].vert.co,
                               ls[0][uvl0].uv.to_3d(), ls[1][uvl0].uv.to_3d(), ls[2][uvl0].uv.to_3d())
    px = tex[min(th - 1, max(0, int((1 - uv.y) * th))), min(tw - 1, max(0, int(uv.x * tw)))]
    cor_face.append('%02x%02x%02x' % tuple(int(x) for x in px))
for _ in range(4):                                     # tirar salpicos: cada face fica com a cor mais comum à volta
    novo = list(cor_face)
    for f_ in bm.faces:
        viz = [cor_face[g.index] for e in f_.edges for g in e.link_faces if g is not f_]
        if viz:
            mais = max(set(viz), key=viz.count)
            if viz.count(mais) >= 2 and mais != cor_face[f_.index]: novo[f_.index] = mais
    cor_face = novo
# manchas pequenas (< 60 faces da mesma cor ligadas) passam para a cor vizinha mais comum: sem salpicos nem "derretido"
for _ in range(3):
    visto = [False] * len(bm.faces)
    for f0 in bm.faces:
        if visto[f0.index]: continue
        c0 = cor_face[f0.index]; reg = [f0]; visto[f0.index] = True; i_ = 0
        while i_ < len(reg):
            for e in reg[i_].edges:
                for g in e.link_faces:
                    if not visto[g.index] and cor_face[g.index] == c0: visto[g.index] = True; reg.append(g)
            i_ += 1
        if len(reg) < 60:
            viz = [cor_face[g.index] for f_ in reg for e in f_.edges for g in e.link_faces if cor_face[g.index] != c0]
            if viz:
                novo_c = max(set(viz), key=viz.count)
                for f_ in reg: cor_face[f_.index] = novo_c
cores_usadas = sorted(set(cor_face))
o.data.materials.clear()
for c_ in cores_usadas:
    mt = bpy.data.materials.get('cor_' + c_) or bpy.data.materials.new('cor_' + c_)
    mt.diffuse_color = tuple(int(c_[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1,); o.data.materials.append(mt)
for f_ in bm.faces: f_.material_index = cores_usadas.index(cor_face[f_.index])
bm.to_mesh(o.data); bm.free(); bm0.free(); bpy.data.objects.remove(orig, do_unlink=True)
bc.ativo(o)
try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
except Exception: pass
bc.suave(o, 55)
print('carroçaria refeita:', len(o.data.polygons), 'faces,', len(cores_usadas), 'cores lisas')
mn, mx = caixa_lim(); ALT = mx[2]

import karts_garagem as kg
M = kg.materiais()
def construir(funcao):
    pecas = []
    def P(ob, mm, ang=45):
        if ob is None: return None
        bc.dar(ob, mm); bc.suave(ob, ang)
        if ob not in pecas: pecas.append(ob)
        return ob
    funcao(P)
    return pecas

# peças nossas do LENDA (banco, volante...)
nossas = construir(lambda P: C['pecas'](kg, M, P)) if 'pecas' in C else []
# 7. emblema ITM dos dois lados
emb = []
if C.get('emb', True):
    from mathutils.bvhtree import BVHTree
    ye, ze, te = C['emb'] if isinstance(C.get('emb'), tuple) else (-5, ALT * 0.35, 16)
    arv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    me_ = bpy.data.materials.get('emblema') or bpy.data.materials.new('emblema')
    for s_ in (1, -1):
        hit = arv.ray_cast(Vector((s_ * 150, ye, ze)), Vector((-s_, 0, 0)))
        if hit[0] is None: print('emblema: não acertei na carroçaria'); continue
        p_, n_ = hit[0], hit[1]
        bpy.ops.mesh.primitive_plane_add(size=1, location=p_ + n_ * 0.4)
        q = bpy.context.object; q.scale = (te, te * 0.68, 1)
        q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n_)
        bc.ativo(q); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        q.data.uv_layers.new(); uvl = q.data.uv_layers.active.data
        for poly in q.data.polygons:
            for li in poly.loop_indices:
                v = q.data.vertices[q.data.loops[li].vertex_index].co
                uvl[li].uv = (0.5 + (-v.y if s_ < 0 else v.y) / te, 0.5 + v.z / (te * 0.68))   # lê-se ITM de fora (antes MTI)
        q.data.materials.append(me_); emb.append(q)
# 7b. ENCOLHER (ex.: asa enorme do Ciber): vértices dentro da caixa encolhem à volta da âncora; depois o kart todo volta a 210 cm
if C.get('encolher'):
    (cx_, y0_, y1_, z0_, z1_), anc, f_e = C['encolher']
    for v in o.data.vertices:
        if abs(v.co.x) <= cx_ and y0_ <= v.co.y <= y1_ and z0_ <= v.co.z <= z1_:
            v.co = Vector(anc) + (v.co - Vector(anc)) * f_e
    obs = [o] + nossas + emb
    vs_ = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
    ya, yb = min(v.y for v in vs_), max(v.y for v in vs_); yc0 = (ya + yb) / 2; k2 = 210 / (yb - ya)
    T = Matrix.Scale(k2, 4) @ Matrix.Translation((0, -yc0, 0))
    for ob in obs:
        ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4); ob.data.transform(T)
    C['rodas'] = [((yc - yc0) * k2, R * k2, xo * k2, W * k2) for (yc, R, xo, W) in C.get('rodas', [])]
    print('encolhido: escala', round(k2, 3))
# 8. exportar: LENDA
bc.exportar([o] + nossas + emb, 'kg_ia_%s_5' % nome, sujidade=False)
if os.environ.get('PREV'):
    # pré-visualização com cilindros cinzentos no lugar das nossas rodas
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_object_outline = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (1, 1, 1); temp = []
    for mt in bpy.data.materials:
        if mt.name.startswith('cor_') is False and mt.use_nodes and mt.node_tree.nodes.get('Principled BSDF'):
            mt.diffuse_color = mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
    for (yc, R, xo, W) in C.get('rodas', []):
        for s_ in (1, -1):
            bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=W, location=(s_ * -(xo + W / 2), yc, R), rotation=(0, math.radians(90), 0)); temp.append(bpy.context.object)
    bpy.ops.object.camera_add(location=(-300, 300, 190)); c = bpy.context.object; sc.camera = c; c.data.lens = 55
    c.rotation_euler = (Vector((0, -5, 35)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 480, 360
    sc.render.filepath = os.path.join(os.environ['PREV'], '%s_5.png' % nome); bpy.ops.render.render(write_still=True)
    for ob in temp + [c]: bpy.data.objects.remove(ob, do_unlink=True)
rodas_txt = []
for (yc, R, xo, W), (R0, W0) in zip(C.get('rodas', []), ((13.75, 21.6), (16.3, 27.5))):
    rodas_txt += ['%.1ff' % -(xo + W / 2), '%.1ff' % R, '%.1ff' % yc, '%.3ff' % (R / R0), '%.3ff' % (W / W0)]
print('RODAS', nome, ', '.join(rodas_txt))
