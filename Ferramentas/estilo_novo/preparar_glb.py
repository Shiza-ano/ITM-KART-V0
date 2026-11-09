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
# 6. (v0.9h) a forma da IA fica (alisar só um pouco: alisar muito é que a "derretia") e as cores vêm da TEXTURA da IA
#    estilizada: 12 cores chapadas com as fronteiras limpas (estilizar_textura.py, filtro de mediana grande). Assim os
#    pormenores pintados (caras, olhos, riscas) ficam - com cores por face perdiam-se e as manchas pareciam derretidas.
import numpy as np
md = o.modifiers.new('lis', 'LAPLACIANSMOOTH'); md.iterations = C.get('alisar', 2); md.lambda_factor = 0.35; md.use_volume_preserve = True; bc.aplicar(o)
d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = min(1.0, 70000 / max(1, len(o.data.polygons))); bc.aplicar(o)
bc.ativo(o)
try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
except Exception: pass
bc.suave(o, 50)
TEXJ = os.path.join(bc.PASTA, 'tex_%s.png' % nome)
import shutil; shutil.copy(TEXF, TEXJ)
subprocess.run(['python3', os.path.join(AQUI, 'estilizar_textura.py'), TEXJ, '12'], check=False)
for f_ in ('_meio',):
    if os.path.exists(TEXJ.replace('.png', f_ + '.png')): os.remove(TEXJ.replace('.png', f_ + '.png'))
# (o .meta da textura fica a cargo do Unity, com as definições por omissão)
o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get(nome) or bpy.data.materials.new(nome))
print('carroçaria:', len(o.data.polygons), 'faces, textura estilizada')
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
if C.get('assentar') and nossas:
    # v0.9i: banco e volante descem juntos até o fundo do banco tocar no chão do habitáculo (no JDM ficavam a voar)
    from mathutils.bvhtree import BVHTree as _B
    arv_ = _B.FromObject(o, bpy.context.evaluated_depsgraph_get())
    ys, zs = C['assentar']
    hit = arv_.ray_cast(Vector((0, ys, zs)), Vector((0, 0, -1)))
    for xx in (0, 10, -10, 18, -18):          # ao meio pode haver um buraco: procura ao lado
        if hit[0] is not None: break
        hit = arv_.ray_cast(Vector((xx, ys, zs)), Vector((0, 0, -1)))
    print('assentar: chão em', None if hit[0] is None else round(hit[0].z, 1))
    if hit[0] is not None:
        desce = zs - hit[0].z - 1.0
        for ob in nossas: ob.location.z -= desce
        print('assentar: banco e volante descem', round(desce, 1), 'cm')
# 7. emblema ITM dos dois lados
emb = []
if C.get('emb', True):
    from mathutils.bvhtree import BVHTree
    ye, ze, te = C['emb'] if isinstance(C.get('emb'), tuple) else (-5, ALT * 0.35, 16)
    arv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    import numpy as np
    me_ = bpy.data.materials.get('emblema') or bpy.data.materials.new('emblema')
    # procura, no lado esquerdo, o sítio mais "de lado" e mais liso perto de (ye, ze); o direito é o espelho
    melhor = None
    for yy in np.linspace(ye - 45, ye + 45, 19):
        for zz in np.linspace(ALT * 0.18, ALT * 0.55, 8):
            hit = arv.ray_cast(Vector((-150, yy, zz)), Vector((1, 0, 0)))
            if hit[0] is None or hit[1].x > -0.75: continue
            viz = [arv.ray_cast(Vector((-150, yy + dy, zz + dz)), Vector((1, 0, 0))) for dy, dz in ((-te / 2, 0), (te / 2, 0), (0, -te * 0.34), (0, te * 0.34))]
            if any(h[0] is None or abs(h[0].x - hit[0].x) > 2.5 for h in viz): continue      # tem de ser liso no tamanho do emblema
            nota = -hit[1].x * 10 - abs(yy - ye) * 0.02 - abs(zz - ze) * 0.03
            if melhor is None or nota > melhor[0]: melhor = (nota, hit[0], hit[1])
    if melhor is None: print('emblema: sem sítio liso, fica sem')
    for s_ in ((1, -1) if melhor else ()):
        p_ = Vector((-melhor[1].x * s_, melhor[1].y, melhor[1].z)); n_ = Vector((-melhor[2].x * s_, melhor[2].y, melhor[2].z))
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=6, size=1, location=p_ + n_ * 0.5)
        q = bpy.context.object; q.scale = (te, te * 0.68, 1)
        q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n_)
        bc.ativo(q); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        q.data.uv_layers.new(); uvl = q.data.uv_layers.active.data
        c0 = q.matrix_world.translation.copy()
        for poly in q.data.polygons:
            for li in poly.loop_indices:
                v = q.matrix_world @ q.data.vertices[q.data.loops[li].vertex_index].co - c0
                uvl[li].uv = (0.5 + (-v.y if s_ < 0 else v.y) / te, 0.5 + v.z / (te * 0.68))   # lê-se ITM de fora
        sw = q.modifiers.new('cola', 'SHRINKWRAP'); sw.target = o; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.5
        bc.aplicar(q)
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
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_object_outline = False
    img.filepath = TEXJ; img.reload()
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
