"""21/12/2026 — PRÉ-VISUALIZAÇÃO de um mapa em Blender (sem Unity), para mostrar ao Augusto ANTES de ele correr o 2b.

Lê o JSON do mapa (traçado, terreno, objetos) e desenha uma zona à volta de um ponto da pista: estrada, terreno,
casas da favela (com a mesma lógica do ITMDecor.Casa + CasaAlma — não é igual casa a casa, mas é o mesmo estilo),
peças g_* com cor/textura, fios e postes, palmeiras, árvores e candeeiros. Céu de dia como o ITMCeu.
Uso: python3 Ferramentas/remake/prev_mapa_blender.py ITM_Favela <índice da amostra> <saída.png> [altura_cam] [raio] [olhar_frente]
"""
import json, math, os, random, sys
import numpy as np
import bpy

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
MAPAS = os.environ.get('MAPAS_DIR') or os.path.join(RAIZ, 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')
TEX = os.path.join(RAIZ, 'Assets', 'ITM_Jogo', 'Favela', 'Texturas')
CORES_FAVELA = [(0.93, 0.36, 0.58), (0.99, 0.82, 0.25), (0.25, 0.80, 0.80), (0.98, 0.56, 0.20), (0.60, 0.86, 0.25), (0.60, 0.38, 0.82),
                (0.88, 0.26, 0.24), (0.30, 0.50, 0.92)]


# ------------------------------------------------------------------ matemática em espaço Unity (y para cima, mão esquerda)
def rot_unity(rx=0, ry=0, rz=0):
    a, b, c = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z


def para_blender(v):   # (x, y, z) Unity -> (-x, z, y) Blender (rotação própria, sem espelhar)
    return np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1)


CUBO_F = [((0, 0, -1), (1, 0, 0), (0, 1, 0)), ((0, 0, 1), (-1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
          ((-1, 0, 0), (0, 0, -1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, -1))]


class Lote:
    def __init__(s): s.v = {}; s.f = {}; s.uv = {}

    def _add(s, mat, verts, faces, uvs):
        V = s.v.setdefault(mat, []); F = s.f.setdefault(mat, []); U = s.uv.setdefault(mat, [])
        base = sum(len(x) for x in V)
        V.append(verts); U.extend(uvs)
        for fc in faces: F.append([base + i for i in fc])

    def cubo(s, mat, centro, R, esc, tiling=(1, 1)):
        vs, fs, us = [], [], []
        for n, u, w in CUBO_F:
            n, u, w = map(np.array, (n, u, w))
            k = len(vs)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs.append((n + u * a + w * b) * 0.5)
                us.append(((a + 1) * 0.5 * tiling[0], (b + 1) * 0.5 * tiling[1]))
            fs.append([k, k + 1, k + 2, k + 3])
        v = np.array(vs) * np.array(esc)
        v = (R @ v.T).T + np.array(centro)
        s._add(mat, para_blender(v), fs, us)

    def cil(s, mat, centro, R, esc, seg=12):   # cilindro do Unity: altura 2 (escala y = meia altura), diâmetro 1
        vs, fs, us = [], [], []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs += [(math.cos(a) * 0.5, -1, math.sin(a) * 0.5), (math.cos(a) * 0.5, 1, math.sin(a) * 0.5)]
        for k in range(seg):
            i, j = 2 * k, 2 * ((k + 1) % seg)
            fs.append([i, j, j + 1, i + 1])
        fs.append([2 * k for k in range(seg)][::-1]); fs.append([2 * k + 1 for k in range(seg)])
        us = [(0, 0)] * len(vs)
        v = (R @ (np.array(vs) * np.array(esc)).T).T + np.array(centro)
        s._add(mat, para_blender(v), fs, us)

    def esfera(s, mat, centro, R, esc, seg=10):
        vs, fs = [], []
        for i in range(seg // 2 + 1):
            th = math.pi * i / (seg // 2)
            for k in range(seg):
                ph = 2 * math.pi * k / seg
                vs.append((math.sin(th) * math.cos(ph) * 0.5, math.cos(th) * 0.5, math.sin(th) * math.sin(ph) * 0.5))
        for i in range(seg // 2):
            for k in range(seg):
                a = i * seg + k; b = i * seg + (k + 1) % seg
                fs.append([a, b, b + seg, a + seg])
        v = (R @ (np.array(vs) * np.array(esc)).T).T + np.array(centro)
        s._add(mat, para_blender(v), fs, [(0, 0)] * len(vs))

    def cone(s, mat, base, R, esc, seg=10, pir=False):
        seg = 4 if pir else seg
        vs = [(math.cos(2 * math.pi * k / seg + (math.pi / 4 if pir else 0)) * 0.5, 0, math.sin(2 * math.pi * k / seg + (math.pi / 4 if pir else 0)) * 0.5) for k in range(seg)] + [(0, 1, 0)]
        fs = [[k, (k + 1) % seg, seg] for k in range(seg)] + [list(range(seg))[::-1]]
        v = (R @ (np.array(vs) * np.array(esc)).T).T + np.array(base)
        s._add(mat, para_blender(v), fs, [(0, 0)] * len(vs))

    def malha_rocha(s, mat, centro, R, esc, v):
        t = (1 + 5 ** 0.5) / 2
        vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
        vs = [np.array(x, float) for x in vs]
        f = [0,11,5, 0,5,1, 0,1,7, 0,7,10, 0,10,11, 1,5,9, 5,11,4, 11,10,2, 10,7,6, 7,1,8, 3,9,4, 3,4,2, 3,2,6, 3,6,8, 3,8,9, 4,9,5, 2,4,11, 6,2,10, 8,6,7, 9,8,1]
        meio = {}; tri = []
        def Mm(a, b):
            k = (min(a, b), max(a, b))
            if k not in meio: vs.append((vs[a] + vs[b]) / 2); meio[k] = len(vs) - 1
            return meio[k]
        for i in range(0, len(f), 3):
            a, b, c = f[i:i + 3]; ab, bc, ca = Mm(a, b), Mm(b, c), Mm(c, a)
            tri += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
        r = random.Random(1000 + v * 77); ex, ez = 0.85 + r.random() * 0.35, 0.85 + r.random() * 0.35
        out = []
        for q in vs:
            q = q / np.linalg.norm(q) * (0.82 + r.random() * 0.3); q[0] *= ex; q[2] *= ez
            if q[1] < -0.35: q[1] = -0.35 - (q[1] + 0.35) * 0.15
            if q[1] > 0.55 and v % 3 == 0: q[1] = 0.55 + (q[1] - 0.55) * 0.3
            out.append(q * 0.5)
        V = (R @ (np.array(out) * np.array(esc)).T).T + np.array(centro)
        s._add(mat, para_blender(V), tri, [(0, 0)] * len(V))

    def malha(s, mat, verts_unity, faces, uvs):
        s._add(mat, para_blender(np.array(verts_unity)), faces, uvs)

    def criar(s, mats):
        for mat, V in s.v.items():
            V = np.concatenate(V)
            me = bpy.data.meshes.new(mat); me.from_pydata(V.tolist(), [], s.f[mat]); me.update()
            uvl = me.uv_layers.new()
            U = s.uv[mat]
            for poly in me.polygons:
                for li in poly.loop_indices:
                    vi = me.loops[li].vertex_index
                    uvl.data[li].uv = U[vi] if vi < len(U) else (0, 0)
            ob = bpy.data.objects.new(mat, me); bpy.context.scene.collection.objects.link(ob)
            ob.data.materials.append(mats(mat))


# ------------------------------------------------------------------ materiais
_mats = {}


def material(nome, cor=(0.8, 0.8, 0.8), tex=None, emis=None, rough=0.8, metal=0.0, tiling=None):
    if nome in _mats: return _mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex and os.path.exists(os.path.join(TEX, tex + '.png')):
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tex + '.png'))
        if cor != (1, 1, 1) and cor != (1.0, 1.0, 1.0):
            mix = m.node_tree.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
            m.node_tree.links.new(t.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*cor, 1)
            m.node_tree.links.new(mix.outputs[2], b.inputs['Base Color'])
        else:
            m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = 2.0
    _mats[nome] = m
    return m


MATDEF = {}


def M(nome, cor, tex=None, **kw):
    MATDEF[nome] = (cor, tex, kw); return nome


def cor_int(c):
    c &= 0xFFFFFF
    return (((c >> 16) & 255) / 255.0, ((c >> 8) & 255) / 255.0, (c & 255) / 255.0)


# ------------------------------------------------------------------ casas (como o ITMDecor.Casa + CasaAlma)
def casa(L, o, rnd):
    R0 = rot_unity(0, o['r'], 0)
    bp = np.array(o['p'], float); sx, sy, sz = o['s']; cor = o.get('c', 0)
    def W(v): return bp + R0 @ np.array(v, float)
    def parede(cc):
        if rnd.random() < 0.18: return M('Favela_Bloco', (1, 1, 1), 'favela_bloco')
        v = rnd.randrange(4); c = cc % len(CORES_FAVELA)
        return M('Favela_%d_%d' % (c, v), CORES_FAVELA[c], 'favela_casa%d' % v)
    laje = M('Laje', (0.62, 0.60, 0.57)); ferro = M('Ferro', (0.16, 0.16, 0.18), metal=0.5, rough=0.5)
    betao = M('Betao', (0.58, 0.57, 0.55), 'betao'); tijolo = M('Favela_Bloco', (1, 1, 1), 'favela_bloco')
    L.cubo(parede(cor + rnd.randrange(3)), W((0, sy / 2, 0)), R0, (sx, sy, sz))
    L.cubo(laje, W((0, sy + 0.12, 0)), R0, (sx + 0.35, 0.25, sz + 0.35))
    topo = sy + 0.25; co = np.zeros(3); cx, cz = sx, sz
    if rnd.random() < 0.45:
        cx = sx * rnd.uniform(0.55, 0.85); cz = sz * rnd.uniform(0.55, 0.85); h2 = rnd.uniform(2.5, 3.2)
        co = R0 @ np.array([rnd.uniform(-(sx - cx) / 2, (sx - cx) / 2), 0, rnd.uniform(-(sz - cz) / 2, (sz - cz) / 2)])
        p2 = tijolo if rnd.random() < 0.5 else parede(cor + 3)
        L.cubo(p2, bp + co + [0, topo + h2 / 2, 0], R0, (cx, h2, cz))
        L.cubo(laje, bp + co + [0, topo + h2 + 0.1, 0], R0, (cx + 0.3, 0.2, cz + 0.3)); topo += h2 + 0.2
    I = np.eye(3)
    if rnd.random() < 0.32:
        for k in range(4):
            c = R0 @ np.array([(-0.5 if k % 2 == 0 else 0.5) * (cx - 0.3), 0, (-0.5 if k < 2 else 0.5) * (cz - 0.3)])
            L.cil(M('Vergalhao', (0.3, 0.2, 0.16)), bp + co + c + [0, topo + 0.45, 0], I, (0.08, 0.45, 0.08), 6)
    if rnd.random() < 0.4:
        off = R0 @ np.array([rnd.uniform(-cx / 4, cx / 4), 0, rnd.uniform(-cz / 4, cz / 4)])
        L.cil(M('CaixaAgua', (0.18, 0.48, 0.82), rough=0.5), bp + co + off + [0, topo + 0.55, 0], I, (1.1, 0.45, 1.1))
    if rnd.random() < 0.12:
        off = R0 @ np.array([cx * 0.35, 0, -cz * 0.3])
        L.cil(M('Parabolica', (0.88, 0.88, 0.86)), bp + co + off + [0, topo + 0.5, 0], R0 @ rot_unity(-55), (0.9, 0.04, 0.9))
    if rnd.random() < 0.14:
        a = R0 @ np.array([0, 0, -sz / 2 - 0.35])
        L.cubo(ferro, bp + a + [0, sy * 0.78, 0], R0, (sx * 0.8, 0.03, 0.03))
        for k in range(3):
            c = CORES_FAVELA[(cor + k * 3) % 8]
            L.cubo(M('Roupa%d' % ((cor + k * 3) % 8), c), bp + a + R0 @ np.array([(k - 1) * sx * 0.25, 0, 0]) + [0, sy * 0.78 - 0.35, 0], R0, (0.6, 0.65, 0.03))
    elif rnd.random() < 0.18:
        c = CORES_FAVELA[(cor + 3) % 8]
        L.cubo(M('Toldo%d' % ((cor + 3) % 8), tuple(x * 0.85 for x in c)), W((0, sy * 0.55, -sz / 2 - 0.5)), R0 @ rot_unity(-15), (sx * 0.7, 0.12, 1.1))
    # ---- CasaAlma (com um sorteio próprio, para o "antes" e o "depois" terem as mesmas casas)
    if os.environ.get('SEM_ALMA'): return
    rnd = random.Random(int(abs(bp[0]) * 1000 + abs(bp[2]) * 7))
    segundo = cx != sx
    lajeY = sy + 0.25
    if rnd.random() < 0.35:
        c = CORES_FAVELA[(cor + 5) % 8]
        L.cubo(M('Rodape%d' % ((cor + 5) % 8), tuple(x * 0.8 for x in c)), W((0, 0.4, 0)), R0, (sx + 0.04, 0.8, sz + 0.04))
    if rnd.random() < 0.45:
        m = tijolo if rnd.random() < 0.5 else betao
        hx, hz, y = (sx + 0.3) / 2, (sz + 0.3) / 2, lajeY + 0.35
        L.cubo(m, W((0, y, -hz)), R0, (sx + 0.3, 0.7, 0.15)); L.cubo(m, W((0, y, hz)), R0, (sx + 0.3, 0.7, 0.15))
        L.cubo(m, W((-hx, y, -hz * 0.35)), R0, (0.15, 0.7, hz * 1.3)); L.cubo(m, W((hx, y, 0)), R0, (0.15, 0.7, sz + 0.3))
    if rnd.random() < (0.25 if segundo else 0.45):
        n = 1 + rnd.randrange(3)
        for k in range(n):
            v = np.array([(sx / 2 - 0.5) * (1 if k % 2 == 0 else -1), lajeY, -sz / 2 + 0.5 + k * 0.7])
            L.cil(M('Vaso', (0.72, 0.36, 0.2)), W(v + [0, 0.22, 0]), R0, (0.4, 0.22, 0.4), 8)
            L.esfera(M('Planta', (0.24, 0.62, 0.22)), W(v + [0, 0.75, 0]), R0, (0.75, 0.7, 0.75))
        if not segundo and rnd.random() < 0.6:
            pl = M('Plastico', (0.95, 0.95, 0.93), rough=0.4)
            for k in range(2):
                v = np.array([-0.5 + k * 1.1, lajeY, 0.2])
                L.cubo(pl, W(v + [0, 0.45, 0]), R0, (0.5, 0.08, 0.5)); L.cubo(pl, W(v + [0, 0.75, 0.22]), R0, (0.5, 0.55, 0.06))
            L.cil(M('MesaVermelha', (0.8, 0.14, 0.12)), W((0.05, lajeY + 0.35, -0.5)), R0, (0.7, 0.35, 0.7))
    if rnd.random() < 0.22 and sz > 3.2:
        deg = max(5, round(lajeY / 0.32)); passo = (sz - 0.6) / deg
        for k in range(deg):
            y = (k + 1) * lajeY / deg
            L.cubo(betao, W((-sx / 2 - 0.55, y / 2, -sz / 2 + 0.3 + passo * (k + 0.5))), R0, (1.0, y, passo))
    if rnd.random() < 0.28:
        lado = 1 if rnd.random() < 0.5 else -1
        L.cubo(M('ArCond', (0.92, 0.92, 0.9)), W((lado * (sx / 2 + 0.2), sy * rnd.uniform(0.55, 0.8), rnd.uniform(-sz / 4, sz / 4))), R0, (0.4, 0.55, 0.85))
    if rnd.random() < 0.5 and sx > 3.4:
        for w in (-1, 1):
            c0 = np.array([w * sx * 0.25, sy * 0.62, -sz / 2 - 0.06])
            L.cubo(betao, W(c0 + [0, -0.52, -0.06]), R0, (1.1, 0.08, 0.22))
            for b in range(5): L.cubo(ferro, W(c0 + [-0.44 + b * 0.22, 0, 0]), R0, (0.04, 1.0, 0.04))
            L.cubo(ferro, W(c0 + [0, 0.5, 0]), R0, (1.0, 0.05, 0.05)); L.cubo(ferro, W(c0 + [0, -0.48, 0]), R0, (1.0, 0.05, 0.05))
    if segundo and rnd.random() < 0.35:
        c0 = co + R0 @ np.array([0, 0, -cz / 2 - 0.6])
        L.cubo(betao, bp + c0 + [0, lajeY + 0.06, 0], R0, (cx * 0.8, 0.12, 1.2))
        n = round(cx * 0.8 / 0.25)
        for b in range(n + 1): L.cubo(ferro, bp + c0 + R0 @ np.array([-cx * 0.4 + b * 0.25, 0, -0.55]) + [0, lajeY + 0.55, 0], R0, (0.04, 0.9, 0.04))
        L.cubo(ferro, bp + c0 + R0 @ np.array([0, 0, -0.55]) + [0, lajeY + 1.0, 0], R0, (cx * 0.8, 0.06, 0.06))
    if rnd.random() < 0.12:
        L.cubo(M('Fibrocimento', (0.72, 0.7, 0.64)), bp + co + [0, topo + 0.38, 0], R0 @ rot_unity(6), (cx + 0.2, 0.05, cz + 0.2))
    if rnd.random() < 0.07 and sx > 3.5:
        c = CORES_FAVELA[(cor + 2) % 8]
        L.cubo(M('BiroscaInt', (0.12, 0.1, 0.09)), W((0, 1.0, -sz / 2 - 0.02)), R0, (sx * 0.6, 2.0, 0.04))
        L.cubo(M('Balcao%d' % ((cor + 2) % 8), c), W((0, 0.55, -sz / 2 - 0.35)), R0, (sx * 0.6, 1.1, 0.6))
        for k in range(6):
            mm = M('ToldoBranco', (0.96, 0.96, 0.94)) if k % 2 == 0 else M('Toldo%d' % ((cor + 2) % 8), c)
            L.cubo(mm, W((-sx * 0.35 + (k + 0.5) * sx * 0.7 / 6, 2.5, -sz / 2 - 0.8)), R0 @ rot_unity(-20), (sx * 0.7 / 6, 0.08, 1.6))
        L.cubo(M('PlacaBirosca', (0.98, 0.86, 0.2)), W((0, 3.0, -sz / 2 - 0.08)), R0, (sx * 0.55, 0.6, 0.1))


def fio(L, a, b):
    a, b = np.array(a, float), np.array(b, float); d = np.linalg.norm(a - b); barriga = min(max(d * 0.08, 0.2), 1.6)
    ant = a; m = M('Fio', (0.05, 0.05, 0.06))
    for k in range(1, 9):
        t = k / 8; q = a + (b - a) * t + np.array([0, -barriga * 4 * t * (1 - t), 0])
        dv = q - ant; l = np.linalg.norm(dv)
        if l > 0.01:
            yaw = math.degrees(math.atan2(dv[0], dv[2])); pit = -math.degrees(math.atan2(dv[1], math.hypot(dv[0], dv[2])))
            L.cubo(m, (ant + q) / 2, rot_unity(pit, yaw, 0), (0.06, 0.06, l + 0.02))
        ant = q


def poste(L, o):
    p = np.array(o['p'], float); R0 = rot_unity(0, o['r'], 0); I = np.eye(3)
    bet = M('PosteBetao', (0.6, 0.6, 0.58), 'betao')
    L.cil(bet, p + [0, 4.5, 0], I, (0.32, 4.5, 0.32)); L.cubo(bet, p + [0, 8.3, 0], R0, (2.4, 0.16, 0.16))
    L.cil(M('Transformador', (0.42, 0.45, 0.43), metal=0.5), p + R0 @ np.array([0.45, 7.2, 0.3]), I, (0.6, 0.5, 0.6))
    for k in range(7):
        a = k * 0.9; L.esfera(M('Fio', (0.05, 0.05, 0.06)), p + [math.cos(a) * 0.32, 6 + (k % 3) * 0.35, math.sin(a) * 0.32], rot_unity(0, k * 40), (0.5, 0.28, 0.42), 8)


def generico(L, o):
    t = o['t']; tipo, _, tex = t.partition(':'); p = np.array(o['p'], float); s = o['s']; R0 = rot_unity(0, o['r'], 0)
    c = cor_int(o.get('c', 0xffffff))
    brilha = (o.get('c', 0) >> 24) & 1
    m = M('G_%s_%06x_%d' % (tex or 'liso', o.get('c', 0xffffff) & 0xffffff, brilha), c if not tex else (1, 1, 1), tex or None, **({'emis': c} if brilha else {}))
    if tipo == 'g_caixa': L.cubo(m, p + [0, s[1] / 2, 0], R0, s, (max(1, s[0] / 4), max(1, s[1] / 4)) if tex else (1, 1))
    elif tipo == 'g_cil': L.cil(m, p + [0, s[1] / 2, 0], R0, (s[0], s[1] / 2, s[2]))
    elif tipo == 'g_esf': L.esfera(m, p + [0, s[1] / 2, 0], R0, s)
    elif tipo in ('g_cone', 'g_pir'):
        if s[1] < 0: L.cone(m, p, R0 @ rot_unity(180), (s[0], -s[1], s[2]), pir=tipo == 'g_pir')
        else: L.cone(m, p, R0, s, pir=tipo == 'g_pir')
    elif tipo == 'g_rocha': L.malha_rocha(m, p + [0, s[1] * 0.16, 0], R0, s, int(abs(round(o['p'][0] * 7 + o['p'][2] * 13))) % 8)
    elif tipo == 'g_cilh': L.cil(m, p + [0, s[1] / 2, 0], R0 @ rot_unity(90), (s[0], s[2] / 2, s[1]))


def palmeira(L, o, rnd):
    p = np.array(o['p'], float); h = 7 * (o['s'][1] if o['s'][1] > 0.3 else 1)
    L.cil(M('Tronco', (0.5, 0.38, 0.25)), p + [0, h / 2, 0], np.eye(3), (0.4, h / 2, 0.4), 8)
    for k in range(7):
        L.esfera(M('Folha', (0.2, 0.55, 0.2)), p + [0, h, 0] + rot_unity(0, k * 51) @ np.array([0, 0, 1.6]), rot_unity(-15, k * 51), (0.8, 0.15, 3.4), 8)


def arvore(L, o):
    p = np.array(o['p'], float); h = 4 * max(0.6, o['s'][1])
    L.cil(M('Tronco', (0.5, 0.38, 0.25)), p + [0, h * 0.35, 0], np.eye(3), (0.35, h * 0.35, 0.35), 8)
    L.esfera(M('Copa', (0.22, 0.5, 0.2)), p + [0, h * 0.85, 0], np.eye(3), (h * 0.8, h * 0.7, h * 0.8))


def main():
    nome, idx, saida = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    alt = float(sys.argv[4]) if len(sys.argv) > 4 else 9.0
    raio = float(sys.argv[5]) if len(sys.argv) > 5 else 110.0
    frente = int(sys.argv[6]) if len(sys.argv) > 6 else 14
    d = json.load(open(os.path.join(MAPAS, nome + '.json')))
    A = np.array(d['amostras'], float).reshape(-1, 4); P = A[:, :3]; Wd = A[:, 3]; N = len(P)
    cam = P[idx % N]; alvo = P[(idx + frente) % N]
    if os.environ.get('CAM'):   # câmara à mão: CAM="x,y,z" ALVO="x,y,z" (coordenadas do Unity)
        cam = np.array([float(v) for v in os.environ['CAM'].split(',')]); alvo = np.array([float(v) for v in os.environ['ALVO'].split(',')]); alt = 0.0
    centro = (cam + alvo) / 2
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L = Lote(); rnd = random.Random(5)
    # terreno
    t = d['terreno']; n = t['res']
    H = np.frombuffer(open(os.path.join(MAPAS, nome + '_altura.bytes'), 'rb').read(), '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
    st = max(1, n // 160); vs, fs = [], []; idxs = {}
    for iz in range(0, n, st):
        for ix in range(0, n, st):
            x = t['x0'] + ix / (n - 1) * t['tam']; z = t['z0'] + iz / (n - 1) * t['tam']
            if math.hypot(x - centro[0], z - centro[2]) > raio * 1.6: continue
            idxs[(ix, iz)] = len(vs); vs.append((x, H[iz, ix] - 0.05, z))
    for (ix, iz), k in idxs.items():
        a, b, c = idxs.get((ix + st, iz)), idxs.get((ix + st, iz + st)), idxs.get((ix, iz + st))
        if a is not None and b is not None and c is not None: fs.append([k, c, b, a])
    L.malha(M('Terreno', (0.36, 0.5, 0.25)), vs, fs, [(0, 0)] * len(vs))
    # estrada
    vs, fs, us = [], [], []
    for i in range(N):
        q = P[i]; nx = P[(i + 1) % N] - P[i - 1]; nx[1] = 0; nx /= np.linalg.norm(nx) + 1e-9
        nr = np.array([nx[2], 0, -nx[0]])
        vs += [q + nr * Wd[i] + [0, 0.05, 0], q - nr * Wd[i] + [0, 0.05, 0]]; us += [(0, i * 0.3), (1, i * 0.3)]
        if i < N - 1: fs.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
    L.malha(M('Asfalto', (0.22, 0.22, 0.24)), vs, fs, us)
    for o in d['objs']:
        p = o['p']
        far = math.hypot(p[0] - centro[0], p[2] - centro[2]) > raio
        if o['t'] in ('fio', 'poste_gato') and os.environ.get('SEM_ALMA'): continue
        if o['t'] == 'fio':
            if math.hypot(o['s'][0] - centro[0], o['s'][2] - centro[2]) > raio and far: continue
            fio(L, o['p'], o['s']); continue
        if far and o['t'] != 'espectro_gigante' and max(abs(v) for v in o['s']) < 20: continue
        t_ = o['t']
        if t_ == 'casa': casa(L, o, rnd)
        elif t_ == 'poste_gato': poste(L, o)
        elif t_.startswith('g_') and not t_.startswith('g_kr') and not t_.startswith('g_luz'): generico(L, o)
        elif t_ == 'espectro_gigante':
            h = o['s'][1]; pp = np.array(p, float); R0 = rot_unity(0, o['r'], 0); mm = M('EspManto', (0.09, 0.03, 0.16)); oo = M('EspOlho', (1, 0.2, 1), emis=(1, 0.3, 1))
            L.esfera(mm, pp + [0, h * 0.35, 0], R0, (h * 0.38, h * 0.72, h * 0.22)); L.esfera(mm, pp + [0, h * 0.8, 0], R0, (h * 0.24, h * 0.27, h * 0.24))
            for sx in (-1, 1): L.esfera(oo, pp + R0 @ np.array([sx * h * 0.045, h * 0.81, h * 0.115]), R0, (h * 0.05, h * 0.022, h * 0.02))
        elif t_.startswith('painel:'):
            tex = t_[7:]; R0 = rot_unity(0, o['r'], 0); pp = np.array(p, float)
            L.cubo(M('Painel_' + tex, (1, 1, 1), tex), pp + R0 @ np.array([0, o['s'][1] / 2, 0.05]), R0, (o['s'][0], o['s'][1], 0.02))
        elif t_ == 'palmeira': palmeira(L, o, rnd)
        elif t_ == 'arvore': arvore(L, o)
        elif t_ == 'candeeiro': L.cil(M('Ferro', (0.16, 0.16, 0.18)), np.array(p) + [0, 3, 0], np.eye(3), (0.15, 3, 0.15), 6)
    L.criar(lambda nm: material(nm, *MATDEF[nm][:2], **MATDEF[nm][2]))
    # câmara atrás do kart, a olhar para a frente da pista
    sc = bpy.context.scene
    cb = para_blender(np.array([cam + [0, alt, 0]]))[0]; ab = para_blender(np.array([alvo + [0, 0 if os.environ.get('CAM') else 1.5, 0]]))[0]
    camd = bpy.data.cameras.new('cam'); camd.lens = 22; camd.clip_end = 2000
    co = bpy.data.objects.new('cam', camd); sc.collection.objects.link(co); co.location = cb
    dv = ab - cb; co.rotation_mode = 'XYZ'
    co.rotation_euler = (math.atan2(math.hypot(dv[0], dv[1]), -dv[2]), 0, math.atan2(dv[1], dv[0]) - math.pi / 2)
    sc.camera = co
    sol = bpy.data.lights.new('sol', 'SUN'); sol.energy = 3.5; so = bpy.data.objects.new('sol', sol); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    mp.inputs['Rotation'].default_value = (0, math.radians(-90), 0)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], sky.inputs['Vector'])
    nt.links.new(sky.outputs['Fac'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].color = (0.8, 0.9, 1, 1); ramp.color_ramp.elements[1].color = (0.16, 0.45, 0.92, 1)
    nt.links.new(ramp.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = 1.0
    if os.environ.get('NOITE'):
        ramp.color_ramp.elements[0].color = (0.25, 0.08, 0.35, 1); ramp.color_ramp.elements[1].color = (0.03, 0.01, 0.07, 1); sol.energy = 0.6; sol.color = (0.75, 0.6, 1)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = saida
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
