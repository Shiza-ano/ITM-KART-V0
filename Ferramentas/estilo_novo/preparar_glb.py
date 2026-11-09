# Prepara um kart gerado por IA (GLB do TRELLIS/Hunyuan3D) para a garagem de teste:
# Dragão (refeito): python3 Ferramentas/estilo_novo/preparar_glb.py -- Drac.glb dragao 180 prev.png "48.5,17,-44,19;-48.5,18.5,-46,21" "-5,24,16" Ferramentas/estilo_novo/ia_dragao.py && python3 Ferramentas/estilo_novo/estilizar_textura.py Assets/ITM_Jogo/Resources/ITM_Teste/tex_dragao.png 12
#   1. tira a textura de cor (tex_<kart>.png), vira a frente para +Y, escala para 210 cm e assenta no chão
#   2. LIMPEZA: apaga pedacinhos soltos a flutuar
#   3. SIMETRIA: fica com o lado ESQUERDO (o que se vê na imagem de conceito, em 3/4 de frente) e espelha-o
#   4. RODAS A SÉRIO: encontra as rodas da IA (onde o modelo toca no chão), apaga-as e escreve onde pôr as nossas
#   5. ALISAR: suavização leve (laplaciana, mantém o volume) para tirar as "bolhas"; aliviado para ~60 mil triângulos
# Sai Assets/ITM_Jogo/Resources/ITM_Teste/kg_ia_<kart>.bytes e uma linha RODAS com os pivôs para ITMGaragemTeste.cs.
# Uso: python3 Ferramentas/estilo_novo/preparar_glb.py -- <ficheiro.glb> <kart> <rodar: 0 ou 180> <prev.png>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_comum as bc
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
f, nome, rodar, prev = a[0], a[1], float(a[2]), a[3]
RODAS_ARG = a[4] if len(a) > 4 else ''
EMB_ARG = a[5] if len(a) > 5 else ''
EXTRA = a[6] if len(a) > 6 else ''        # ficheiro .py com CORTES (caixas a apagar) e pecas(M, P) (peças nossas: volante, banco...)      # 'y,z,tamanho' (cm): emblema ITM dos dois lados, colado à carroçaria   # 'yF,raioF,xForaF,larguraF;yT,raioT,xForaT,larguraT' (cm, lado esquerdo: x negativo)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f)
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
o.data.transform(Matrix.Rotation(math.radians(rodar), 4, 'Z'))
m = o.material_slots[0].material; bsdf = m.node_tree.nodes.get('Principled BSDF'); img = None
for l in m.node_tree.links:
    if l.to_node == bsdf and l.to_socket.name == 'Base Color': img = l.from_node.image
img.filepath_raw = os.path.join(bc.PASTA, 'tex_%s.png' % nome); img.file_format = 'PNG'; img.save()
m.name = nome
def caixa_lim():
    vs = [v.co for v in o.data.vertices]; return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
mn, mx = caixa_lim(); k = 210 / (mx[1] - mn[1])
o.data.transform(Matrix.Scale(k, 4)); mn, mx = caixa_lim()
o.data.transform(Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2])))
bc.ativo(o)
# 2. limpeza: só migalhas (ilhas com menos de 2 cm e poucos vértices); o TRELLIS faz muitas peças soltas que são a sério
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
vistos = set(); apagar = []
for v0 in bm.verts:
    if v0.index in vistos: continue
    ilha = []; pilha = [v0]; vistos.add(v0.index)
    while pilha:
        v = pilha.pop(); ilha.append(v)
        for e in v.link_edges:
            w = e.other_vert(v)
            if w.index not in vistos: vistos.add(w.index); pilha.append(w)
    tam = max(max(v.co[i] for v in ilha) - min(v.co[i] for v in ilha) for i in range(3))
    if len(ilha) < 60 and tam < 2: apagar += ilha
bmesh.ops.delete(bm, geom=apagar, context='VERTS'); print('limpeza: apagados', len(apagar), 'vértices soltos')
# 3. simetria: corta em x = 0, fica com x < 0 e espelha
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
bm.to_mesh(o.data); bm.free()
md = o.modifiers.new('esp', 'MIRROR'); md.use_axis[0] = True; md.use_clip = True; md.use_mirror_merge = True; md.merge_threshold = 0.3
bc.aplicar(o)
# 4. rodas: medidas à mão na vista de lado (a deteção automática enganava-se com guarda-lamas e peças baixas)
rodas = []
for parte in [p_ for p_ in RODAS_ARG.split(';') if p_]:
    yc, R, xo, W = [float(x) for x in parte.split(',')]
    rodas.append((xo, xo + W, yc, R, W))
bm = bmesh.new(); bm.from_mesh(o.data)
fora = []
for r in rodas:
    if not r: continue
    xo, xi, yc, R, W = r
    for v in bm.verts:
        if xo - 1 <= -abs(v.co.x) <= xo + W + 1 and (v.co.y - yc) ** 2 + (v.co.z - R) ** 2 < (R * 1.06) ** 2: fora.append(v)
bmesh.ops.delete(bm, geom=list(set(fora)), context='VERTS'); bm.to_mesh(o.data); bm.free()
print('rodas da IA apagadas:', len(set(fora)), 'vértices')
# 4b. peças mecânicas mal feitas pela IA: apagar dentro das caixas CORTES (x simétrico), as nossas entram depois
extra = {}
if EXTRA:
    exec(open(EXTRA).read(), extra)
    bm = bmesh.new(); bm.from_mesh(o.data)
    fora = [v for v in bm.verts if any(abs(v.co.x) <= cx and y0 <= v.co.y <= y1 and z0 <= v.co.z <= z1 for (cx, y0, y1, z0, z1) in extra.get('CORTES', []))]
    bmesh.ops.delete(bm, geom=fora, context='VERTS'); bm.to_mesh(o.data); bm.free()
    print('peças da IA apagadas:', len(fora), 'vértices')
# 5. alisar (leve) e aliviar
md = o.modifiers.new('lis', 'LAPLACIANSMOOTH'); md.iterations = 2; md.lambda_factor = 0.4; md.use_volume_preserve = True; bc.aplicar(o)
d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = min(1.0, 60000 / max(1, len(o.data.polygons))); bc.aplicar(o)
pecas = [o]
if 'pecas' in extra:
    import karts_garagem as kg
    M = kg.materiais()
    def P(ob, mm, ang=45):
        if ob is None: return None
        bc.dar(ob, mm); bc.suave(ob, ang)
        if ob not in pecas: pecas.append(ob)
        return ob
    extra['pecas'](kg, M, P)
if EMB_ARG:
    # emblema ITM nos dois lados (como nos nossos karts): procura a carroçaria com um raio vindo de fora
    from mathutils.bvhtree import BVHTree
    ye, ze, te = [float(x) for x in EMB_ARG.split(',')]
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
        # u ao longo da frente (+y no lado esquerdo lê-se da frente para trás vista de fora)
        for poly in q.data.polygons:
            for li in poly.loop_indices:
                v = q.data.vertices[q.data.loops[li].vertex_index].co
                uvl[li].uv = (0.5 + (v.y if s_ < 0 else -v.y) / te, 0.5 + v.z / (te * 0.68))
        q.data.materials.append(me_); pecas.append(q)
        print('emblema em', tuple(round(x, 1) for x in p_))
bc.exportar(pecas, 'kg_ia_' + nome, sujidade=False)
# pivôs para o Unity (x = lado, y = altura, z = frente; cm) e escala das rodas "gorda" (raio 13,75/16,3, largura 21,6/27,5)
txt = []
for r, (R0, W0) in zip(rodas, ((13.75, 21.6), (16.3, 27.5))):
    if r: xo, xi, yc, R, W = r; txt += ['%.1ff' % -(xo + W / 2), '%.1ff' % R, '%.1ff' % yc, '%.3ff' % (R / R0), '%.3ff' % (W / W0)]
print('RODAS', ', '.join(txt))
# pré-visualização com as nossas rodas no sítio
sc = bpy.context.scene
for r, lado in zip(rodas, ('f', 't')):
    if not r: continue
    xo, xi, yc, R, W = r
    for s in (1, -1):
        c = bpy.data.objects.new('roda', bpy.data.meshes.new('r')); bpy.context.collection.objects.link(c)
        bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=W, location=(s * -(xo + W / 2), yc, R), rotation=(0, math.radians(90), 0))
        bpy.context.object.data.materials.append(bpy.data.materials.new('pneu'))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 700, 460; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (1, 1, 1)
bpy.ops.object.camera_add(location=(-300, 300, 180)); c = bpy.context.object; sc.camera = c; c.data.lens = 50
dd = Vector((0, 0, 30)) - c.location; c.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = prev; bpy.ops.render.render(write_still=True)
# vistas de lado (esquerdo) e de frente, ortográficas, para medir as rodas (1 px = 0,5 cm; grelha de 10 cm)
for g in range(-12, 13):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-80, g * 10, 60)); q = bpy.context.object; q.scale = (0.1, 0.25 if g % 5 else 0.6, 140)
for g in range(0, 13):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-80, 0, g * 10)); q = bpy.context.object; q.scale = (0.1, 240, 0.25 if g % 5 else 0.6)
c.data.type = 'ORTHO'; c.data.ortho_scale = 260; sc.render.resolution_x, sc.render.resolution_y = 520, 260
c.location = (-400, 0, 60); c.rotation_euler = (Vector((0, 0, 60)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = prev.replace('.png', '_lado.png'); bpy.ops.render.render(write_still=True)
c.location = (0, 400, 60); c.rotation_euler = (Vector((0, 0, 60)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.ortho_scale = 260
sc.render.filepath = prev.replace('.png', '_frente.png'); bpy.ops.render.render(write_still=True)
c.location = (0, 0, 400); c.rotation_euler = (0, 0, 0); c.data.ortho_scale = 260
sc.render.resolution_x, sc.render.resolution_y = 520, 520
sc.render.filepath = prev.replace('.png', '_cima.png'); bpy.ops.render.render(write_still=True)
