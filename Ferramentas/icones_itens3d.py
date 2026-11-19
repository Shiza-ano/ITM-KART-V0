# v0.9u ÍCONES 3D DOS POWER-UPS (corridas de 3 voltas): cada item é modelado em Blender (formas simples, cores vivas,
# contorno preto "inverted hull") e renderizado em Cycles com fundo transparente; depois leva sombra suave (PIL).
# Os poderes que antes repetiam ícones (Onda, Bomba, Bolha-Íman, Órbita, Tornado, Hipnose, Laser, Nuvem, Lava, Voo,
# Mergulho, Intangível, Tempo Parado) passam a ter o seu.
# Grava Assets/ITM_Jogo/Resources/ITM_UI/Itens/<nome>.png (256x256) + .meta de sprite (se faltar).
# Uso: python3 Ferramentas/icones_itens3d.py [nomes separados por vírgula]
import bpy, bmesh, math, os, sys, uuid
from mathutils import Vector, Matrix
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI', 'Itens')
TMP = '/tmp/icones3d'
os.makedirs(TMP, exist_ok=True)


def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], a)


# ------------------------------------------------------------------ cena
def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = 512
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('M'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.9, 0.93, 1, 1); bg.inputs[1].default_value = 0.55
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.5
    cam.location = (0, -6, 1.6); cam.rotation_euler = (math.radians(75), 0, 0)
    for nome, loc, en, tam in (('Key', (-3, -4, 5), 900, 3), ('Rim', (4, 3, 3), 500, 2), ('Fill', (3, -5, 0), 250, 4)):
        l = bpy.data.objects.new(nome, bpy.data.lights.new(nome, 'AREA')); sc.collection.objects.link(l)
        l.data.energy = en; l.data.size = tam; l.location = loc
        l.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return sc


MATS = {}


def mat(cor, rough=0.4, metal=0.0, emis=0.0, alpha=1.0, trans=0.0):
    k = (cor, rough, metal, emis, alpha, trans)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('m%d' % len(MATS)); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = hexc(cor)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emis > 0:
        b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emis
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if trans > 0: b.inputs['Transmission Weight'].default_value = trans
    b.inputs['Coat Weight'].default_value = 0.25
    MATS[k] = m
    return m


def contorno_mat():
    if 'contorno' in MATS: return MATS['contorno']
    m = bpy.data.materials.new('contorno'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); geo = nt.nodes.new('ShaderNodeNewGeometry')
    mix = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = hexc('17131f'); em.inputs[1].default_value = 1
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], inv.inputs[1])   # o casco só se vê da câmara (não faz sombra nem reflexo)
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(inv.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs[0]); nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])   # face de trás do casco = transparente
    nt.links.new(mix.outputs[0], out.inputs[0])
    MATS['contorno'] = m
    return m


def ligar(o, m, liso=True, contorno=0.025):
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    if liso and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    if contorno > 0 and o.type == 'MESH':
        o.data.materials.append(contorno_mat())
        s = o.modifiers.new('cont', 'SOLIDIFY'); s.thickness = -contorno; s.use_flip_normals = True; s.material_offset = 1
        s.use_rim = False
    return o


def malha(nome, fn):
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(nome, me)


def esfera(cor, r=1, loc=(0, 0, 0), esc=(1, 1, 1), seg=48, cont=0.025, **k):
    o = malha('esf', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r))
    o.location = loc; o.scale = esc
    return ligar(o, mat(cor, **k), contorno=cont)


def cilindro(cor, r=1, h=1, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, r2=None, bevel=0.0, cont=0.025, **k):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = malha('cil', f); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    ligar(o, mat(cor, **k), liso=True, contorno=cont)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def caixa(cor, tam=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, cont=0.02, **k):
    o = malha('cx', lambda bm: bmesh.ops.create_cube(bm, size=1))
    o.scale = tam; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    ligar(o, mat(cor, **k), contorno=cont)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def toro(cor, R=1, r=0.2, loc=(0, 0, 0), rot=(0, 0, 0), arco=360, cont=0.02, **k):
    def f(bm):
        n, m = 64, 16
        ang = math.radians(arco)
        fechado = arco >= 360
        nn = n if fechado else n + 1
        vs = []
        for i in range(nn):
            a = ang * i / n
            anel = []
            for j in range(m):
                b = 2 * math.pi * j / m
                x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
                anel.append(bm.verts.new((x, y, z)))
            vs.append(anel)
        for i in range(n if fechado else n):
            a, b = vs[i], vs[(i + 1) % nn]
            for j in range(m):
                bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
        if not fechado:
            bm.faces.new(list(reversed(vs[0]))); bm.faces.new(vs[-1])
    o = malha('toro', f); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    return ligar(o, mat(cor, **k), contorno=cont)


def extrusao(cor, pts, prof=0.3, loc=(0, 0, 0), rot=(90, 0, 0), bevel=0.04, cont=0.025, **k):
    """polígono 2D (x, y) extrudido em profundidade e boleado"""
    def f(bm):
        a = [bm.verts.new((x, y, -prof / 2)) for x, y in pts]
        face = bm.faces.new(a)
        r = bmesh.ops.extrude_face_region(bm, geom=[face])
        for v in r['geom']:
            if isinstance(v, bmesh.types.BMVert): v.co.z += prof
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = malha('ext', f); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    ligar(o, mat(cor, **k), liso=False, contorno=cont)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def raio_pts(e=1.0):
    return [(x * e, y * e) for x, y in [(0.15, 1.0), (-0.45, 0.0), (-0.05, 0.0), (-0.3, -1.0), (0.5, 0.2), (0.08, 0.2), (0.4, 1.0)]]


def nuvem(cor, loc=(0, 0, 0), e=1.0, **k):
    for (x, z, r) in [(-0.55, 0, 0.45), (0, 0.2, 0.6), (0.55, 0.02, 0.45), (-0.25, -0.15, 0.42), (0.28, -0.15, 0.42)]:
        esfera(cor, r=r * e, loc=(loc[0] + x * e, loc[1], loc[2] + z * e), **k)


# ------------------------------------------------------------------ os itens
def i_turbo():
    # garrafa de nitro azul com faixa branca, válvula e chama por baixo
    cilindro('2f6bea', r=0.5, h=1.3, loc=(0, 0, 0.25), bevel=0.12, metal=0.3, rough=0.25)
    cilindro('ffffff', r=0.512, h=0.28, loc=(0, 0, 0.35), cont=0.0)
    esfera('2f6bea', r=0.5, loc=(0, 0, 0.9), esc=(1, 1, 0.55), metal=0.3, rough=0.25)
    cilindro('b8c0cc', r=0.14, h=0.25, loc=(0, 0, 1.17), metal=0.9, rough=0.2)
    cilindro('e63946', r=0.2, h=0.08, loc=(0, 0, 1.3))
    cilindro('ff8a00', r=0.44, h=0.8, r2=0.02, loc=(0, 0, -0.8), rot=(180, 0, 0), emis=3)
    cilindro('ffe14a', r=0.2, h=0.55, r2=0.01, loc=(0, 0, -0.7), rot=(180, 0, 0), emis=4, cont=0)


def i_triplo():
    for k, (x, rz) in enumerate([(-0.62, 18), (0, 0), (0.62, -18)]):
        z = 0.15 if k == 1 else -0.05
        g = []
        g.append(cilindro('e63946' if k != 1 else 'ff8a00', r=0.24, h=0.95, loc=(x, 0, z + 0.2), rot=(0, rz, 0), bevel=0.06, rough=0.3))
        g.append(esfera('ffffff', r=0.24, loc=(x - math.sin(math.radians(rz)) * 0.0 + math.sin(math.radians(-rz)) * 0.55, 0, z + 0.7), esc=(1, 1, 1.3)))
        g.append(cilindro('ffd21f', r=0.2, h=0.6, r2=0.01, loc=(x + math.sin(math.radians(rz)) * 0.6, 0, z - 0.5), rot=(180, -rz, 0), emis=3.5))


def i_escudo():
    # escudo heráldico: topo levemente curvo, lados retos e ponta em baixo
    pts = [(-0.8 + 1.6 * i / 20, 0.85 + 0.07 * math.sin(math.pi * i / 20)) for i in range(21)]
    pts += [(0.8, 0.85 - 0.75 * i / 6) for i in range(1, 7)]
    pts += [(0.8 * (1 - (i / 24) ** 1.6), 0.1 - 1.2 * i / 24) for i in range(1, 25)]
    pts += [(-x, y) for x, y in reversed(pts[27:-1])]
    pts += [(-0.8, 0.85 - 0.75 * i / 6) for i in range(6, 0, -1)]
    extrusao('2f6bea', pts, prof=0.32, metal=0.2, rough=0.3)
    inner = [(x * 0.78, y * 0.78 + 0.03) for x, y in pts]
    extrusao('7fb2ff', inner, prof=0.36, cont=0.0, rough=0.35)
    estrela = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.42 if i % 2 == 0 else 0.18
        estrela.append((math.cos(a) * r, math.sin(a) * r + 0.05))
    extrusao('ffd21f', estrela, prof=0.42, metal=0.6, rough=0.25, bevel=0.02)


def i_oleo():
    # gota de óleo preta e brilhante sobre uma poça
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=0.6)
        for v in bm.verts:
            z = v.co.z / 0.6
            if z > 0:
                k = max(0.0, 1 - z) ** 1.4
                v.co.x *= k; v.co.y *= k; v.co.z = 0.6 * z * 2.0
    o = malha('gota', f); o.location = (0, 0, 0.1); ligar(o, mat('1d1a26', rough=0.08, metal=0.0))
    esfera('ffffff', r=0.12, loc=(-0.22, -0.45, 0.25), esc=(0.6, 0.4, 1.2), cont=0, emis=1.5)
    cilindro('2a2733', r=1.0, h=0.06, loc=(0, 0.2, -0.5), rough=0.05, cont=0.02)
    for x, y, r in [(0.9, -0.3, 0.2), (-0.95, -0.1, 0.15)]:
        cilindro('2a2733', r=r, h=0.06, loc=(x, y, -0.5), rough=0.05)


def i_nata():
    # pastel de nata: massa folhada estaladiça, creme amarelo e manchas queimadas
    cilindro('d9913f', r=0.95, h=0.5, r2=0.75, loc=(0, 0, -0.1), rot=(180, 0, 0), bevel=0.15, rough=0.6)
    toro('e8a650', R=0.86, r=0.12, loc=(0, 0, 0.15), rough=0.6)
    cilindro('ffd65c', r=0.8, h=0.12, loc=(0, 0, 0.12), rough=0.35, cont=0.0)
    for x, y, r in [(-0.3, 0.1, 0.18), (0.25, -0.25, 0.14), (0.35, 0.3, 0.2), (-0.1, -0.35, 0.1), (0.0, 0.4, 0.12), (-0.45, -0.2, 0.1)]:
        esfera('5a2f12', r=r, loc=(x, y, 0.18), esc=(1, 1, 0.25), rough=0.5, cont=0)
    for i in range(16):
        a = i * math.pi * 2 / 16
        caixa('b8752c', tam=(0.08, 0.04, 0.42), loc=(math.cos(a) * 0.86, math.sin(a) * 0.86, -0.12), rot=(0, 15, math.degrees(a)), bevel=0.01, cont=0)


def i_moedas():
    for k, (x, y, z, rx) in enumerate([(-0.4, 0.2, -0.35, 70), (0.45, 0.3, -0.25, 75), (0, -0.1, 0.25, 80)]):
        cilindro('ffc21a', r=0.6, h=0.16, loc=(x, y, z), rot=(rx, 0, 0), bevel=0.04, metal=0.85, rough=0.25)
        estrela = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5; r = 0.32 if i % 2 == 0 else 0.14
            estrela.append((math.cos(a) * r, math.sin(a) * r))
        extrusao('fff1a8', estrela, prof=0.2, loc=(x, y - 0.03, z), rot=(rx, 0, 0), metal=0.7, rough=0.2, bevel=0.01, cont=0)


def i_bola():
    # bola de futebol: icosaedro truncado (pentágonos pretos) arredondado
    def f(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=0, radius=1)
        bmesh.ops.bevel(bm, geom=list(bm.verts), offset=0.33, offset_type='PERCENT' if False else 'OFFSET', affect='VERTICES')
    o = malha('bola', f)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat('f4f4f2', rough=0.35)); o.data.materials.append(mat('1d1a26', rough=0.35))
    for p in o.data.polygons:
        p.material_index = 1 if len(p.vertices) == 5 else 0
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 3; sub.render_levels = 3
    cast = o.modifiers.new('cast', 'CAST'); cast.factor = 1.0
    o.data.materials.append(contorno_mat())
    s = o.modifiers.new('cont', 'SOLIDIFY'); s.thickness = -0.03; s.use_flip_normals = True; s.material_offset = 2
    for p in o.data.polygons: p.use_smooth = True
    o.scale = (0.95, 0.95, 0.95); o.rotation_euler = (0.3, 0.2, 0.5)


def i_muro():
    for linha in range(4):
        n = 3 if linha % 2 == 0 else 4
        for i in range(n):
            w = 0.62
            x = (i - (n - 1) / 2) * (w + 0.06)
            if linha % 2 == 1 and i in (0, n - 1): w2 = 0.3; x = (-1 if i == 0 else 1) * (0.62 + 0.06) * 1.25
            else: w2 = w
            caixa('d9532b' if (linha + i) % 3 else 'c44422', tam=(w2, 0.4, 0.34), loc=(x, 0, -0.6 + linha * 0.4), bevel=0.05, rough=0.7)
    caixa('c9bfae', tam=(2.1, 0.3, 1.6), loc=(0, 0.1, -0.02), bevel=0.02, rough=0.9, cont=0)


def i_lenda():
    # coroa dourada com 5 pontas, bolas nas pontas e gemas
    def f(bm):
        n, R = 80, 0.85
        bas, top = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            pk = abs(math.cos(a * 2.5)) ** 3
            bas.append(bm.verts.new((math.cos(a) * R, math.sin(a) * R, -0.45)))
            top.append(bm.verts.new((math.cos(a) * R * 1.08, math.sin(a) * R * 1.08, 0.05 + 0.6 * pk)))
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bas[i], bas[j], top[j], top[i]))
    o = malha('coroa', f); ligar(o, mat('ffc21a', metal=0.9, rough=0.22), contorno=0.03)
    sol = o.modifiers.new('esp', 'SOLIDIFY'); sol.thickness = 0.08; o.modifiers.move(1, 0)
    o.rotation_euler = (math.radians(12), 0, math.radians(18))
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.radians(18)
        a2 = a
        esfera('fff1a8', r=0.11, loc=(math.cos(a2 - math.radians(18)) * 0.95, math.sin(a2 - math.radians(18)) * 0.95, 0.7), metal=0.8, rough=0.2)
    toro('e0a400', R=0.86, r=0.07, loc=(0, 0, -0.42), metal=0.9, rough=0.25)
    for x, c in [(-0.45, 'e63946'), (0, '2f6bea'), (0.45, '3cb44b')]:
        esfera(c, r=0.13, loc=(x, -0.84 + abs(x) * 0.25, -0.18), esc=(1, 0.6, 1), rough=0.05, metal=0.1)


def i_trovoada():
    nuvem('5b6274', loc=(0, 0, 0.45), e=1.05, rough=0.6)
    extrusao('ffd21f', raio_pts(0.85), prof=0.25, loc=(0.05, -0.55, -0.4), emis=1.2, bevel=0.03)


def i_fumo():
    for (x, z, r, c) in [(-0.5, -0.3, 0.5, '9aa3ad'), (0.4, -0.35, 0.55, '8a929c'), (0, 0.2, 0.62, 'b5bcc4'), (-0.35, 0.6, 0.38, 'c9cfd6'), (0.45, 0.45, 0.4, 'a4abb4')]:
        esfera(c, r=r, loc=(x, 0, z), rough=0.8)


def i_picos():
    # bola de picos roxa com asinhas (persegue o 1.º)
    o = malha('ico', lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.62))
    pos = [v.co.copy() for v in o.data.vertices] if False else None
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.62); pts = [v.co.copy() for v in bm.verts]; bm.free()
    esfera('8f3cff', r=0.62, rough=0.3)
    for p in pts:
        d = p.normalized()
        q = d.to_track_quat('Z', 'Y').to_euler()
        c = cilindro('e9dcff', r=0.16, h=0.5, r2=0.0, loc=tuple(d * 0.8), seg=16, rough=0.3, cont=0.015)
        c.rotation_euler = q
    for s in (-1, 1):
        asa = [(0, 0), (0.55, 0.35), (0.75, 0.15), (0.6, 0.05), (0.8, -0.1), (0.5, -0.12)]
        extrusao('ffffff', [(x * s, y) for x, y in asa], prof=0.08, loc=(s * 0.55, 0.1, 0.15), rot=(90, 0, 0), bevel=0.01)


def i_onda():
    # onda de choque: três anéis azuis a crescer e uma onda a enrolar no meio
    for k, (R, z) in enumerate([(0.55, -0.55), (0.85, -0.6), (1.15, -0.65)]):
        toro(['7fe7ff', '3ab0ff', '2f6bea'][k], R=R, r=0.07 + 0.02 * k, loc=(0, 0, z), rot=(0, 0, 0), emis=0.6 if k == 0 else 0)
    toro('3ab0ff', R=0.45, r=0.17, loc=(0, 0, 0.1), rot=(90, 0, 0), arco=270, rough=0.2)
    esfera('ffffff', r=0.16, loc=(0.45, 0, 0.1), rough=0.3)
    cilindro('2f6bea', r=0.75, h=0.12, loc=(0, 0, -0.45), rough=0.15, alpha=1)


def i_bomba():
    esfera('1d1a26', r=0.72, loc=(0, 0, -0.15), rough=0.25)
    esfera('ffffff', r=0.13, loc=(-0.3, -0.5, 0.15), esc=(1, 0.5, 1.4), cont=0, emis=1)
    cilindro('5b6274', r=0.24, h=0.25, loc=(0.2, 0, 0.6), rot=(0, 20, 0), metal=0.7, rough=0.3)
    toro('c9a46a', R=0.3, r=0.045, loc=(0.48, 0, 0.75), rot=(90, 0, 0), arco=120, rough=0.8)
    esfera('ffd21f', r=0.14, loc=(0.75, 0, 0.88), emis=4, cont=0)
    for a in range(8):
        aa = a * math.pi / 4
        caixa('ff8a00', tam=(0.04, 0.04, 0.2), loc=(0.75 + math.cos(aa) * 0.22, -0.05, 0.88 + math.sin(aa) * 0.22), rot=(0, -math.degrees(aa) + 90, 0), emis=3, cont=0, bevel=0)


def i_bolhaima():
    # íman em ferradura vermelho dentro de uma bolha
    toro('e63946', R=0.4, r=0.15, loc=(0, 0, 0.0), rot=(90, 0, 0), arco=180, rough=0.3)
    o = bpy.data.objects[-1] if False else None
    for s in (-1, 1):
        cilindro('e63946', r=0.15, h=0.45, loc=(s * 0.4, 0, -0.22), rough=0.3)
        cilindro('d5dbe3', r=0.152, h=0.2, loc=(s * 0.4, 0, -0.52), metal=0.9, rough=0.2)
    esfera('a8e4ff', r=1.0, loc=(0, 0, -0.05), alpha=0.25, rough=0.05, cont=0.02)
    esfera('ffffff', r=0.12, loc=(-0.45, -0.75, 0.4), esc=(1, 0.4, 1.4), cont=0, emis=1.2)


def i_tornado():
    for k in range(7):
        t = k / 6
        R = 0.25 + 0.75 * t
        toro('9aa3ad' if k % 2 else 'b9c2cc', R=R, r=0.09 + 0.04 * t, loc=(0.25 * math.sin(t * 5), 0, -0.85 + k * 0.29), rot=(0, 0, k * 30), rough=0.6, arco=300)


def i_orbita():
    esfera('ff8a00', r=0.42, rough=0.3, emis=0.3)
    for k, (rx, ry) in enumerate([(70, 0), (70, 60), (70, -60)]):
        toro('ffd21f', R=0.95, r=0.025, rot=(rx, ry, 0), cont=0, emis=1)
    for (x, y, z) in [(0.9, -0.2, 0.3), (-0.6, -0.4, -0.55), (-0.3, 0.2, 0.85)]:
        esfera('2f6bea', r=0.16, loc=(x, y, z), rough=0.3)


def i_hipnose():
    cilindro('ffffff', r=0.95, h=0.14, loc=(0, 0, 0), rot=(90, 0, 0), rough=0.3)
    def f(bm):   # espiral roxa por cima do disco
        n = 260
        prev = None
        for i in range(n):
            t = i / (n - 1); a = t * 6 * math.pi; r = 0.05 + 0.85 * t; w = 0.06 + 0.07 * t
            p1 = bm.verts.new((math.cos(a) * (r - w), 0, math.sin(a) * (r - w)))
            p2 = bm.verts.new((math.cos(a) * (r + w), 0, math.sin(a) * (r + w)))
            if prev: bm.faces.new((prev[0], prev[1], p2, p1))
            prev = (p1, p2)
    o = malha('esp', f); o.location = (0, -0.08, 0); ligar(o, mat('8f3cff', rough=0.3), contorno=0)
    s = o.modifiers.new('esp', 'SOLIDIFY'); s.thickness = 0.03
    toro('5b2ab5', R=0.95, r=0.06, rot=(90, 0, 0))


def i_laser():
    # pistola laser rosa (do visor do Mecha Dino) com raio
    caixa('3a3d44', tam=(1.0, 0.45, 0.5), loc=(-0.2, 0, 0.15), bevel=0.08, metal=0.6, rough=0.3)
    caixa('3a3d44', tam=(0.32, 0.4, 0.7), loc=(-0.45, 0, -0.35), rot=(0, -15, 0), bevel=0.06, metal=0.6, rough=0.3)
    cilindro('ff4fa0', r=0.17, h=0.4, loc=(0.45, 0, 0.15), rot=(0, 90, 0), emis=2)
    cilindro('ff4fa0', r=0.09, h=0.7, loc=(0.95, 0, 0.15), rot=(0, 90, 0), emis=5, cont=0)
    cilindro('ffd6ec', r=0.045, h=0.7, loc=(0.95, -0.03, 0.15), rot=(0, 90, 0), emis=6, cont=0)
    caixa('7fe7ff', tam=(0.3, 0.46, 0.08), loc=(-0.2, 0, 0.43), emis=1.5, bevel=0.02, cont=0)


def i_nuvem():
    nuvem('7da93a', loc=(0, 0, 0.1), e=1.0, rough=0.7)
    for (x, z) in [(-0.8, 0.8), (0.75, 0.75), (0.1, 1.0), (0.9, -0.3)]:
        esfera('1d1a26', r=0.07, loc=(x, -0.3, z), cont=0)
        for s in (-1, 1):
            esfera('e0f4ff', r=0.06, loc=(x + s * 0.07, -0.3, z + 0.05), esc=(1.3, 0.3, 0.7), cont=0, alpha=0.8)


def i_lava():
    # vulcão com lava a escorrer
    cilindro('4a3b36', r=1.0, h=1.1, r2=0.32, loc=(0, 0, -0.35), rough=0.85)
    cilindro('ff5a1a', r=0.33, h=0.08, loc=(0, 0, 0.21), emis=3, cont=0)
    for a, l in [(-25, 0.7), (35, 0.55), (190, 0.6)]:
        aa = math.radians(a - 90)
        caixa('ff7a1a', tam=(0.14, 0.06, l), loc=(math.cos(aa) * 0.55, math.sin(aa) * 0.55, -0.1), rot=(math.degrees(math.sin(aa)) * -0.6, math.degrees(math.cos(aa)) * 0.6, 0), emis=2.5, bevel=0.03, cont=0)
    for (x, z, r) in [(0, 0.55, 0.16), (-0.25, 0.85, 0.11), (0.22, 0.95, 0.09)]:
        esfera('ffb000', r=r, loc=(x, 0, z), emis=3, cont=0)


def i_voo():
    asa = [(0, 0), (0.25, 0.35), (0.6, 0.65), (1.0, 0.8), (0.95, 0.55), (1.05, 0.4), (0.85, 0.25), (0.95, 0.05), (0.7, -0.05), (0.75, -0.25), (0.4, -0.2)]
    for s in (-1, 1):
        extrusao('ffffff', [(x * s, y) for x, y in asa], prof=0.12, loc=(s * 0.08, 0, -0.15), rot=(90, 0, s * -10), bevel=0.03)
        extrusao('cfe4ff', [(x * s * 0.6 + s * 0.05, y * 0.6 - 0.05) for x, y in asa], prof=0.16, loc=(s * 0.08, 0, -0.15), rot=(90, 0, s * -10), bevel=0.02, cont=0)
    esfera('ffd21f', r=0.18, loc=(0, -0.05, -0.1), metal=0.5, rough=0.3)


def i_mergulho():
    # picado do gavião: seta grossa a descer com riscos de velocidade
    seta = [(-0.22, 0.9), (0.22, 0.9), (0.22, -0.1), (0.55, -0.1), (0, -0.85), (-0.55, -0.1), (-0.22, -0.1)]
    extrusao('ff8a00', seta, prof=0.3, rot=(90, 0, -30), bevel=0.05, rough=0.35)
    for k, (x, z, l) in enumerate([(-0.75, 0.55, 0.6), (-0.45, 0.85, 0.45), (-0.95, 0.15, 0.4)]):
        caixa('ffffff', tam=(0.07, 0.07, l), loc=(x, 0.1, z), rot=(0, -30, 0), cont=0.015, bevel=0.03)


def i_intangivel():
    # fantasma translúcido
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=0.7)
        for v in bm.verts:
            if v.co.z < 0:
                a = math.atan2(v.co.y, v.co.x)
                v.co.z = v.co.z * 2.0 - 0.1 * math.cos(a * 5) * (-v.co.z / 0.7)
                k = 1 + 0.1 * (-v.co.z)
                v.co.x *= k; v.co.y *= k
    o = malha('fant', f); o.location = (0, 0, 0.25); ligar(o, mat('e9e6ff', alpha=0.75, rough=0.3))
    for s in (-1, 1):
        esfera('1d1a26', r=0.12, loc=(s * 0.24, -0.62, 0.35), esc=(1, 0.5, 1.35), cont=0)
    esfera('1d1a26', r=0.1, loc=(0, -0.66, 0.05), esc=(1.2, 0.5, 0.9), cont=0)


def i_tempo():
    # relógio de bolso / cronómetro parado com bordas douradas
    cilindro('ffc21a', r=0.9, h=0.22, rot=(90, 0, 0), metal=0.85, rough=0.25, bevel=0.05)
    cilindro('f8f6ef', r=0.75, h=0.24, rot=(90, 0, 0), cont=0, rough=0.4)
    cilindro('ffc21a', r=0.14, h=0.25, loc=(0, 0, 1.0), metal=0.85, rough=0.25)
    toro('ffc21a', R=0.16, r=0.04, loc=(0, 0, 1.18), rot=(90, 0, 0), metal=0.85, rough=0.25)
    for i in range(12):
        a = i * math.pi / 6
        caixa('1d1a26', tam=(0.04, 0.03, 0.12 if i % 3 else 0.18), loc=(math.sin(a) * 0.62, -0.14, math.cos(a) * 0.62), rot=(0, math.degrees(a), 0), cont=0, bevel=0)
    caixa('1d1a26', tam=(0.06, 0.03, 0.45), loc=(0.0, -0.15, 0.2), cont=0, bevel=0.01)
    caixa('e63946', tam=(0.05, 0.03, 0.6), loc=(0.2, -0.16, -0.12), rot=(0, 140, 0), cont=0, bevel=0.01)
    cilindro('1d1a26', r=0.06, h=0.05, loc=(0, -0.17, 0), rot=(90, 0, 0), cont=0)
    for s in (-1, 1):   # pausa
        caixa('2f6bea', tam=(0.12, 0.1, 0.4), loc=(0.62 + s * 0.12, -0.3, -0.62), bevel=0.03)


ITENS = dict(turbo=i_turbo, triplo=i_triplo, escudo=i_escudo, oleo=i_oleo, nata=i_nata, moedas=i_moedas, bola=i_bola,
             muro=i_muro, lenda=i_lenda, trovoada=i_trovoada, fumo=i_fumo, picos=i_picos, onda=i_onda, bomba=i_bomba,
             bolhaima=i_bolhaima, tornado=i_tornado, orbita=i_orbita, hipnose=i_hipnose, laser=i_laser, nuvem=i_nuvem,
             lava=i_lava, voo=i_voo, mergulho=i_mergulho, intangivel=i_intangivel, tempo=i_tempo)


INCLINAR = {'nata': 35, 'onda': 20, 'lava': 10}   # itens vistos um pouco mais de cima


def inclinar(sc, graus):
    r = Matrix.Rotation(math.radians(graus), 4, 'X')
    for o in sc.objects:
        if o.type == 'MESH': o.matrix_world = r @ o.matrix_world


def enquadrar(sc):
    """ajusta a câmara ortográfica ao tamanho do objeto (com margem)"""
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera
    inv = cam.matrix_world.inverted()
    xs, ys = [], []
    for o in sc.objects:
        if o.type != 'MESH': continue
        oe = o.evaluated_get(dg)
        for v in oe.data.vertices:
            p = inv @ (oe.matrix_world @ v.co)
            xs.append(p.x); ys.append(p.y)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    tam = max(max(xs) - min(xs), max(ys) - min(ys))
    cam.data.ortho_scale = tam * 1.12
    cam.location = cam.matrix_world @ Vector((cx, cy, 0))


def meta_sprite(png):
    """.meta de sprite: copia o do turbo (formato completo do Unity) com um guid novo"""
    m = png + '.meta'
    if os.path.exists(m): return
    base = open(os.path.join(SAIDA, 'turbo.png.meta')).read().split('\n')
    base = ['guid: ' + uuid.uuid4().hex if l.startswith('guid: ') else l for l in base]
    open(m, 'w').write('\n'.join(base))


def pos_proc(src, dst):
    im = Image.open(src).convert('RGBA').resize((228, 228), Image.LANCZOS)
    tela = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    a = im.split()[3]
    sombra = Image.new('RGBA', im.size, (10, 8, 20, 0)); sombra.putalpha(a.point(lambda v: int(v * 0.45)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(5))
    tela.alpha_composite(sombra, (14, 20))
    tela.alpha_composite(im, (14, 12))
    tela.save(dst)


if __name__ == '__main__':
    nomes = sys.argv[1].split(',') if len(sys.argv) > 1 else list(ITENS)
    for n in nomes:
        sc = limpar(); MATS.clear()
        ITENS[n]()
        if n in INCLINAR: bpy.context.view_layer.update(); inclinar(sc, INCLINAR[n])
        enquadrar(sc)
        raw = os.path.join(TMP, n + '.png'); sc.render.filepath = raw
        bpy.ops.render.render(write_still=True)
        dst = os.path.join(SAIDA, n + '.png')
        pos_proc(raw, dst); meta_sprite(dst)
        print('ícone', n)
