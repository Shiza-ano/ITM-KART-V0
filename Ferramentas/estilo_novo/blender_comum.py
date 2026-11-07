# Ajudas comuns para os modelos do ESTILO NOVO (teste v0.8), feitos com o Blender por código (pip install bpy).
# Exporta malhas para Assets/ITM_Jogo/Resources/ITM_Teste/<nome>.bytes (formato próprio, lido por ITMEstiloNovo.cs):
#   'ITM1', nv, nsub | nv x (pos 3f, normal 3f, uv 2f, cor 4B) | nsub x (len nome, nome utf8, nidx, idx...)
# Eixos: Blender (X direita, Y frente, Z cima) -> Unity (x = X, y = Z, z = Y).
import bpy, bmesh, math, os, struct
from mathutils import Vector, Matrix

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Resources/ITM_Teste')

def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(nome, cor=(0.8, 0.8, 0.8), metal=0.0, rug=0.5, emis=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = cor if len(cor) == 4 else (*cor, 1)
    b.inputs['Base Color'].default_value = c
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    if emis:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emis
    return m

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def dar(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def ativo(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def suave(o, ang=40):
    ativo(o)
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    except Exception: bpy.ops.object.shade_smooth()
    return o

def bevel(o, w, seg=3, lim=30, so_mod=False):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg
    md.limit_method = 'ANGLE'; md.angle_limit = math.radians(lim); md.harden_normals = False
    return o

def subsurf(o, n=2):
    md = o.modifiers.new('sub', 'SUBSURF'); md.levels = n; md.render_levels = n; return o

def aplicar(o):
    ativo(o)
    for md in list(o.modifiers):
        try: bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception as e: print('mod', md.name, e)
    return o

def boole(a, b, op='DIFFERENCE', apagar=True):
    md = a.modifiers.new('bool', 'BOOLEAN'); md.operation = op; md.object = b; md.solver = 'EXACT'
    aplicar(a)
    if apagar: bpy.data.objects.remove(b, do_unlink=True)
    return a

def cubo(loc, tam, rot=(0, 0, 0), nome='c'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object; o.scale = tam; o.name = nome
    ativo(o); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def esfera(loc, tam, seg=32, aneis=16, rot=(0, 0, 0), nome='e'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=aneis, radius=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object; o.scale = tam; o.name = nome
    ativo(o); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def cil(loc, r, h, rot=(0, 0, 0), v=32, nome='y', r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=[math.radians(x) for x in rot])
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc, rotation=[math.radians(x) for x in rot])
    o = bpy.context.object; o.name = nome; return o

def toro(loc, R, r, rot=(0, 0, 0), seg=48, mseg=16, nome='t'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=mseg, location=loc, rotation=[math.radians(x) for x in rot])
    o = bpy.context.object; o.name = nome; return o

def tubo(pontos, raio, nome='tubo', fecho=True, res=12, raios=None):
    cu = bpy.data.curves.new(nome, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = raio; cu.bevel_resolution = 4
    cu.use_fill_caps = fecho; cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pontos) - 1)
    for i, (p, q) in enumerate(zip(sp.bezier_points, pontos)):
        p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
        if raios: p.radius = raios[i]
    o = bpy.data.objects.new(nome, cu); bpy.context.collection.objects.link(o)
    ativo(o); bpy.ops.object.convert(target='MESH'); return bpy.context.object

def juntar(objs, nome):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = nome; return o

def uv_plano(o, eixo='Y'):
    """UV de 0 a 1 projetada de frente (para decalques: emblemas, estampas)"""
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    vs = [o.matrix_world @ v.co for v in me.vertices]
    i, j = (0, 2) if eixo == 'Y' else ((1, 2) if eixo == 'X' else (0, 1))
    mn = [min(v[i] for v in vs), min(v[j] for v in vs)]; mx = [max(v[i] for v in vs), max(v[j] for v in vs)]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = vs[me.loops[li].vertex_index]
            uv[li].uv = ((v[i] - mn[0]) / max(1e-6, mx[0] - mn[0]), (v[j] - mn[1]) / max(1e-6, mx[1] - mn[1]))

def exportar(objs, nome, escala=1.0, sujidade=True):
    """junta tudo numa malha com submalhas por material; 'sujidade' escurece um pouco as reentrâncias (AO falso)"""
    dg = bpy.context.evaluated_depsgraph_get()
    verts, idx_vert, subs = [], {}, {}
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        me.calc_loop_triangles()
        mw = o.matrix_world; nm = mw.to_3x3().inverted().transposed()
        uvl = me.uv_layers.active.data if me.uv_layers else None
        cn = me.corner_normals
        # AO falso por vértice: média do produto normal·(vizinho - vértice)
        ao = [1.0] * len(me.vertices)
        if sujidade:
            soma = [0.0] * len(me.vertices); cnt = [0] * len(me.vertices)
            for e in me.edges:
                a, b = e.vertices; va, vb = me.vertices[a], me.vertices[b]
                d = (vb.co - va.co)
                if d.length < 1e-9: continue
                d.normalize()
                soma[a] += max(0.0, va.normal.dot(d)); cnt[a] += 1
                soma[b] += max(0.0, vb.normal.dot(-d)); cnt[b] += 1
            ao = [1.0 - min(0.35, (soma[k] / cnt[k]) * 0.6) if cnt[k] else 1.0 for k in range(len(me.vertices))]
        for t in me.loop_triangles:
            mname = o.material_slots[t.material_index].material.name if o.material_slots else 'base'
            lst = subs.setdefault(mname, [])
            for li in reversed(t.loops):          # a troca de eixos espelha: inverte a ordem para a face ficar virada para fora no Unity
                vi = me.loops[li].vertex_index
                p = mw @ me.vertices[vi].co; n = (nm @ Vector(cn[li].vector)).normalized()
                uv = tuple(uvl[li].uv) if uvl else (0.0, 0.0)
                c = int(255 * ao[vi])
                key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 2), round(n.y, 2), round(n.z, 2), round(uv[0], 3), round(uv[1], 3), c, mname)
                k = idx_vert.get(key)
                if k is None:
                    k = len(verts); idx_vert[key] = k
                    verts.append((p.x * escala, p.z * escala, p.y * escala, n.x, n.z, n.y, uv[0], uv[1], c))
                lst.append(k)
        oe.to_mesh_clear()
    os.makedirs(PASTA, exist_ok=True)
    f = os.path.join(PASTA, nome + '.bytes')
    with open(f, 'wb') as fh:
        fh.write(b'ITM1'); fh.write(struct.pack('<ii', len(verts), len(subs)))
        for v in verts:
            fh.write(struct.pack('<8f4B', *v[:8], v[8], v[8], v[8], 255))
        for mname, lst in subs.items():
            b = mname.encode('utf8'); fh.write(struct.pack('<i', len(b))); fh.write(b)
            fh.write(struct.pack('<i', len(lst))); fh.write(struct.pack('<%di' % len(lst), *lst))
    meta = f + '.meta'
    if not os.path.exists(meta):
        import uuid
        open(meta, 'w').write('fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % uuid.uuid4().hex)
    ntri = sum(len(l) for l in subs.values()) // 3
    print('%-14s %6d vértices %6d triângulos  submalhas: %s  (%d KB)' % (nome, len(verts), ntri, ', '.join(subs), os.path.getsize(f) // 1024))

def render(out, alvo=(0, 0, 0), cam=(300, -300, 200), lente=50, res=(900, 600), fundo=(0.75, 0.85, 1.0)):
    """pré-visualização (Cycles CPU, poucas amostras)"""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
    try: sc.cycles.use_denoising = True
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*fundo, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.4
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(10), math.radians(-30)))
    bpy.context.object.data.energy = 3.5
    bpy.ops.object.camera_add(location=cam)
    c = bpy.context.object; sc.camera = c; c.data.lens = lente
    d = Vector(alvo) - Vector(cam); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
