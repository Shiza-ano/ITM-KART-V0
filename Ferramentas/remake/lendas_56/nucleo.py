"""Núcleo dos karts LENDA 5.6 (feitos de raiz): carroçarias em 'loft' com guarda-lamas, cortes com forro, frisos colados à chapa, rodas torneadas."""
import sys, os, math, random
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/estilo_novo')
import bpy, numpy as np
from mathutils import Vector as V, Matrix
import karts_garagem as KG
from blender_comum import *
RF = (58.6, 13.35, 13.75, 21.6, 40.4); RT = (-68.1, 15.9, 16.3, 27.5, 40.35)
rd = math.radians

class K:
    """um kart em construção: M (materiais), pecas, e as ajudas"""
    def __init__(s, nome):
        limpar(); s.nome = nome; s.M = KG.materiais(); s.pecas = []; s.corpo = None
    def __getitem__(s, n): return s.M[n]
    def cor(s, n, h, metal=0., rug=.5, emis=0.): return mat(n, hexc(h), metal, rug, emis)
    def p(s, o, m=None, ang=40):
        if m is not None: dar(o, m if not isinstance(m, str) else s.M[m])
        suave(o, ang); s.pecas.append(o); return o
    def par(s, f):
        for q in (1, -1): f(q)

    # ---- formas
    def malha(s, V_, F, m=None, ang=40, nome='m', add=True):
        me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V_], [], F); me.update()
        o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        if m is not None: dar(o, m if not isinstance(m, str) else s.M[m])
        if add: s.p(o, None, ang)
        return o
    def loft(s, secs, m='CORPO', nu=44, nv=56, bojos=(), pinta=None, ang=50, add=True, eixo=None):
        """secs: (y, meia largura, z de baixo, z de cima, expoente[, dx]). bojos: (y, altura, largura, comprimento) = guarda-lamas."""
        S = np.array([list(q) + [0] * (6 - len(q)) for q in secs], float); S = S[np.argsort(S[:, 0])]
        t = np.linspace(0, 1, nv + 1); t = .5 - .5 * np.cos(t * math.pi) if nv > 20 else t
        t = .55 * t + .45 * np.linspace(0, 1, nv + 1)
        ys = S[0, 0] + (S[-1, 0] - S[0, 0]) * t
        C = [pchip(S[:, 0], S[:, k], ys) for k in range(1, 6)]
        VV = []; F = []
        for i, y in enumerate(ys):
            w, z0, z1, e, dx = (c[i] for c in C); zc = (z0 + z1) / 2; h = (z1 - z0) / 2
            for j in range(nu):
                a = j * math.tau / nu; ca, sa = math.cos(a), math.sin(a)
                x = w * math.copysign(abs(ca) ** (2 / e), ca); z = zc + h * math.copysign(abs(sa) ** (2 / e), sa)
                for (yb, alt, lar, com) in bojos:
                    g = math.exp(-((y - yb) / com) ** 4); q = min(1, max(0, (abs(x) / max(w, 1) - .52) / .34)); q = q * q * (3 - 2 * q)
                    if sa > -.2: z += alt * g * q
                    x += math.copysign(lar * g * q, x)
                VV.append((x + dx, y, z))
        n = nu
        for i in range(nv):
            for j in range(n):
                F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        for (i, y) in ((0, ys[0]), (nv, ys[-1])):
            F.append(tuple(i * n + j for j in range(n)))
        o = s.malha(VV, F, m, ang, 'loft', add=False)
        if pinta: s.pinta(o, pinta)
        if add: s.p(o, None, ang)
        return o
    def pinta(s, o, f):
        """f(centro) -> nome do material ou None; pinta faces sem acrescentar peças"""
        me = o.data; ind = {}
        for p in me.polygons:
            n = f(p.center.x, p.center.y, p.center.z)
            if n is None: continue
            m = s.M[n] if isinstance(n, str) else n
            if m.name not in ind:
                k = me.materials.find(m.name)
                if k < 0: me.materials.append(m); k = len(me.materials) - 1
                ind[m.name] = k
            p.material_index = ind[m.name]
        return o
    def corta(s, o, b, m='CARB'):
        """buraco com forro: as faces novas ficam com o material m"""
        dar(b, s.M[m] if isinstance(m, str) else m); aplicar(b); nm = b.data.materials[0]
        if o.data.materials.find(nm.name) < 0: o.data.materials.append(nm)
        md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = b; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
        aplicar(o); bpy.data.objects.remove(b, do_unlink=True); return o
    def caixa(s, loc, tam, r, m=None, rot=(0, 0, 0), seg=3, ang=40):
        o = cubo(loc, tam, rot); bevel(o, min(r, min(tam) * .49), seg); aplicar(o)
        return s.p(o, m, ang) if m is not None else o
    def cil(s, loc, r, h, m, rot=(0, 0, 0), v=28, r2=None, b=0):
        o = cil(loc, r, h, rot, v, r2=r2)
        if b: bevel(o, b, 2); aplicar(o)
        return s.p(o, m)
    def esf(s, loc, t, m, seg=24, an=14, rot=(0, 0, 0)):
        return s.p(esfera(loc, t if isinstance(t, (tuple, list)) else (t,) * 3, seg, an, rot), m, 60)
    def toro(s, loc, R, r, m, rot=(0, 0, 0), seg=40, ms=10): return s.p(toro(loc, R, r, rot, seg, ms), m, 60)
    def tubo(s, pts, r, m, raios=None, res=8, lados=5):
        pts = [V(q) for q in pts]; cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, lados - 3)
        cu.use_fill_caps = True; cu.resolution_u = res; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
        for i, (b, q) in enumerate(zip(sp.bezier_points, pts)):
            b.co = q; b.handle_left_type = b.handle_right_type = 'AUTO'
            if raios: b.radius = raios[i]
        o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); ativo(o); bpy.ops.object.convert(target='MESH')
        return s.p(bpy.context.object, m, 60)
    def torno(s, perfil, m, loc=(0, 0, 0), rot=(0, 0, 0), n=36, ang=35, add=True):
        """perfil: [(raio, altura)] rodado à volta do eixo Z local; fecha nas pontas se raio = 0"""
        VV = []; F = []; k = len(perfil)
        for i in range(n):
            a = i * math.tau / n
            for (r, h) in perfil: VV.append((r * math.cos(a), r * math.sin(a), h))
        for i in range(n):
            for j in range(k - 1): F.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1))
        o = s.malha(VV, F, None, ang, 'torno', add=False)
        import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
        o.location = loc; o.rotation_euler = [rd(q) for q in rot]; dar(o, s.M[m] if isinstance(m, str) else m)
        bpy.context.view_layer.update()
        return s.p(o, None, ang) if add else o
    def placa(s, pts, esp, m, loc=(0, 0, 0), rot=(0, 0, 0), b=.4, ang=35):
        """contorno 2D (x,y) com espessura em Z local"""
        n = len(pts); VV = [(x, y, -esp / 2) for x, y in pts] + [(x, y, esp / 2) for x, y in pts]
        F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        o = s.malha(VV, F, None, ang, 'placa', add=False)
        if b: bevel(o, min(b, esp * .45), 2, 40); aplicar(o)
        o.location = loc; o.rotation_euler = [rd(q) for q in rot]; bpy.context.view_layer.update(); return s.p(o, m, ang)

    # ---- colar à carroçaria
    def raio(s, o, a, d):
        mi = o.matrix_world.inverted(); ok, q, n, i = o.ray_cast(mi @ V(a), (mi.to_3x3() @ V(d)).normalized())
        return (o.matrix_world @ q, (o.matrix_world.to_3x3() @ n).normalized()) if ok else (None, None)
    def topo(s, x, y, o=None, z=None):
        q, n = s.raio(o or s.corpo, (x, y, 300), (0, 0, -1)); return q if q else V((x, y, z or 30))
    def lado(s, q, y, z, o=None):
        r, n = s.raio(o or s.corpo, (q * 300, y, z), (-q, 0, 0)); return r if r else V((q * 48, y, z))
    def frente(s, x, z, o=None, q=1):
        r, n = s.raio(o or s.corpo, (x, q * 400, z), (0, -q, 0)); return r if r else V((x, q * 100, z))
    def friso(s, pts, r, m, de='topo', o=None, res=4):
        """tubo colado à superfície: pts são (x,y) por cima, ou (q,y,z) de lado"""
        P = []
        for a, b in zip(pts, pts[1:]):
            for k in range(6): P.append(tuple(i + (j - i) * k / 6 for i, j in zip(a, b)))
        P.append(pts[-1]); W = [s.topo(*q, o=o) if de == 'topo' else s.lado(*q, o=o) for q in P]
        cu = bpy.data.curves.new('f', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); sp.points.add(len(W) - 1)
        for q, w in zip(sp.points, W): q.co = (*w, 1)
        ob = bpy.data.objects.new('f', cu); bpy.context.collection.objects.link(ob); ativo(ob); bpy.ops.object.convert(target='MESH'); return s.p(bpy.context.object, m, 60)

    # ---- peças de kart
    def pneu(s, y, z, R, W, x, estilo, cj, cd):
        for q in (1, -1):
            X = q * x; h = W / 2; rot = (0, 90 * q, 0); L = (X, y, z)
            s.torno([(R * .62, -h * .8), (R * .74, -h * .98), (R * .9, -h * .96), (R * .985, -h * .74), (R, -h * .4), (R, -h * .36), (R * .955, -h * .33), (R * .955, -h * .25), (R, -h * .22), (R, h * .22), (R * .955, h * .25), (R * .955, h * .33), (R, h * .36), (R, h * .4),
                     (R * .985, h * .74), (R * .9, h * .96), (R * .74, h * .98), (R * .62, h * .8)], 'PNEU', L, rot, 36, 25)
            for k in range(20):                                   # blocos do piso nos ombros
                a = (k + .5) * math.tau / 20
                for u in (-1, 1): s.p(cubo((X + u * h * .72, y + math.cos(a) * R * .965, z + math.sin(a) * R * .965), (h * .34, R * .16, R * .1), rot=(math.degrees(a) + 90, 0, 0)), 'PNEU')
            if estilo in ('branca', 'ouro'):                        # banda branca clássica
                s.torno([(R * .7, h * .985), (R * .86, h * 1.0), (R * .86, h * .9)], 'BRANCO' if estilo == 'branca' else 'OURO', L, rot, 36)
            s.torno([(R * .64, -h * .7), (R * .64, h * .86), (R * .6, h * .94), (R * .555, h * .9), (R * .53, h * .45), (0, h * .4)], cj, L, rot, 36)
            s.torno([(R * .43, h * .41), (R * .43, h * .5), (R * .2, h * .52)], 'METAL', L, rot, 28)      # disco
            n = dict(cinco=5, turbina=11, madeira=8, malha=10, branca=0, ouro=6, osso=5).get(estilo, 6)
            for k in range(n):
                a = k * math.tau / n; c = (X + q * h * .72, y + math.cos(a) * R * .33, z + math.sin(a) * R * .33)
                if estilo == 'osso': s.p(cil(c, R * .06, R * .46, rot=(90 - math.degrees(-a) + 0, 0, 0), v=10), cj)
                else:
                    lg = dict(turbina=.07, malha=.05, madeira=.09).get(estilo, .15)
                    o = cubo(c, (h * .2, R * lg, R * .5), rot=(math.degrees(a) + (90 if False else -90) , 0, 0)); 
                    if estilo == 'turbina': o.rotation_euler[2] = rd(24 * q)
                    bevel(o, R * .025, 1); aplicar(o); s.p(o, cj if estilo != 'madeira' else 'MAD')
            if estilo == 'branca': s.torno([(R * .5, h * .74), (R * .46, h * .86), (R * .3, h * .9), (R * .2, h * 1.02), (0, h * 1.06)], 'METAL', L, rot, 32)
            else: s.torno([(R * .17, h * .6), (R * .17, h * .9), (R * .12, h * .98), (0, h * 1.0)], cd, L, rot, 20)
    def rodas(s, estilo='cinco', cj='JANTE', cd='DET'):
        s.pneu(*RF, estilo, cj, cd); s.pneu(*RT, estilo, cj, cd)
    def banco(s, cor='BANCO', vivo='DET', y=-38, z=20, alto=38, larg=17, cinto='DET'):
        """baquet: concha em loft com abas, almofadas e cintos"""
        n = 11; m = 12; VV = []; F = []
        cam = [(18, 2.5, .72), (12, .5, .9), (4, 0, 1), (-5, 1, 1), (-9.5, 5, 1), (-12, 13, 1), (-14, 21, 1.02), (-15.6, 28, .92), (-16.8, 34, .7), (-17.4, alto, .55), (-17.6, alto + 5, .5), (-17.4, alto + 7, .42)]
        for (dy, dz, k) in cam:
            for i in range(n):
                u = (i / (n - 1) - .5) * 2; ab = abs(u) ** 5
                VV.append((u * larg * k, y + dy + ab * (6 if dz > 4 else 0), z + dz + ab * (7 if dz <= 4 else 0)))
        for a in range(m - 1):
            for i in range(n - 1): F.append((a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i))
        o = s.malha(VV, F, None, 60, 'banco', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 3.4; md.offset = 0; subsurf(o, 1); aplicar(o); s.p(o, cor, 60)
        borda = [VV[a * n] for a in range(m)] + [VV[(m - 1) * n + i] for i in range(2, n - 1, 2)] + [VV[a * n + n - 1] for a in range(m - 1, -1, -1)]
        s.tubo(borda, 1.15, vivo, res=3)
        for k in range(3): s.caixa((0, y - 9.6 - k * 1.9, z + 11 + k * 7.2), (19, 4.5, 6.4), 2.1, cor, rot=(-12, 0, 0))
        s.caixa((0, y + 4, z + 2.4), (22, 17, 4.6), 2.2, cor)
        for q in (1, -1): s.tubo([(q * 5, y - 15, z + 33), (q * 5.6, y - 8.2, z + 24), (q * 4.6, y - 4, z + 11), (q * 2, y + 1, z + 5.4)], 1.2, cinto, res=4, lados=4)
        s.cil((0, y + 1, z + 6), 2.6, 1.6, 'METAL', rot=(30, 0, 0), v=20)
    def volante(s, y=5, z=43, m='PRETO', d='DET', r=9.5, inc=62, col=True):
        R = Matrix.Rotation(rd(inc), 3, 'X'); c = V((0, y, z))
        s.toro(c, r, 1.5, m, rot=(inc, 0, 0), seg=36, ms=10); f = R @ V((0, 0, 1))
        for a in (0, 180, 270): u = R @ V((math.cos(rd(a)), math.sin(rd(a)), 0)); s.tubo([c - f * .8, c + u * r * .95], 1.1, 'METAL', res=2, lados=4)
        s.cil(c, 2.8, 2.4, d, rot=(inc, 0, 0), v=20, b=.5)
        if col: s.tubo([c, c - f * (22 if f.y < 0 else -22) + V((0, 0, 0))], 1.6, 'PRETO', res=2)
    def farol(s, x, y, z, r, m='LUZ', aro='METAL', rot=(-90, 0, 0), fundo=5):
        """farol torneado: copo, aro e lente abaulada"""
        s.torno([(r * .5, -fundo), (r * 1.05, -fundo * .4), (r * 1.12, 0), (r * 1.1, .9), (r * .93, 1.0), (r * .9, .1)], aro, (x, y, z), rot, 28)
        s.torno([(r * .92, .1), (r * .75, r * .2), (r * .4, r * .33), (0, r * .38)], m, (x, y, z), rot, 24)
    def escape(s, pts, r=3.2, m='METAL', boca=1.25):
        o = s.tubo(pts, r, m, res=8, lados=7); a, b = V(pts[-2]), V(pts[-1]); d = (b - a).normalized(); e = d.to_track_quat('Z', 'Y').to_euler(); rt = [math.degrees(q) for q in e]
        s.torno([(r * .9, -2), (r * boca, 0), (r * boca * 1.05, 4), (r * boca, 4.6), (r * boca * .82, 4.2), (r * boca * .8, 0), (0, -.5)], m, b, rt, 24)
        s.torno([(0, .8), (r * boca * .79, .8)], 'PRETO', b, rt, 20)
    def asa(s, y, z, larg, corda=17, m='CORPO', lat='DET', inc=10, apoio=None, m2=None, alt=12):
        """aileron com perfil de asa a sério, derivas e apoios"""
        def perfil(c, e, y0, z0, i):
            pts = []
            for k in range(13): t = k / 12; pts.append((-c * (t - .5), e * (1.48 * math.sqrt(t) - .63 * t - 1.758 * t * t + 1.42 * t ** 3 - .51 * t ** 4) * 1.4))
            for k in range(11, 0, -1): t = k / 12; pts.append((-c * (t - .5), -e * .35 * math.sin(math.pi * t)))
            ci, si = math.cos(rd(i)), math.sin(rd(i)); return [(y0 + a * ci + b * si, z0 - a * si + b * ci) for a, b in pts]
        def lam(c, e, y0, z0, i, mt):
            A = perfil(c, e, y0, z0, i); n = len(A); nx = 9; VV = []; F = []
            for ix in range(nx):
                u = ix / (nx - 1) * 2 - 1
                for (a, b) in A: VV.append((u * larg / 2, a, b + (1 - u * u) * 1.6))
            for ix in range(nx - 1):
                for j in range(n): F.append((ix * n + j, ix * n + (j + 1) % n, (ix + 1) * n + (j + 1) % n, (ix + 1) * n + j))
            F += [tuple(range(n)), tuple(range((nx - 1) * n, nx * n))]; s.malha(VV, F, mt, 45)
        lam(corda, 2.6, y, z, inc, m)
        if m2: lam(corda * .45, 1.6, y - corda * .62, z + 4.6, inc + 22, m2)
        for q in (1, -1):
            c = corda; s.placa([(-c * .95, -alt * .35), (c * .62, -alt * .5), (c * .72, alt * .1), (c * .3, alt * .42), (-c * .9, alt * .62)], 1.6, lat, (q * (larg / 2 + .6), y, z + 1), (90, 0, 90))
            if apoio: s.tubo([(q * larg * .24, y + 2, z - .5), (q * larg * .25, y + 7, z - 8), (q * larg * .24, apoio[0], apoio[1])], 1.7, 'PRETO', raios=[1, .9, 1.2])
    def retrovisores(s, y, z, x, m='CORPO'):
        for q in (1, -1):
            s.tubo([(q * (x - 6), y, z - 6), (q * x, y, z)], .9, 'PRETO', res=3); s.esf((q * (x + 2.5), y, z + .6), (4.6, 2.8, 2.9), m, 16, 10); s.p(cil((q * (x + 2.5), y - 2.4, z + .6), 2.6, .8, rot=(90, 0, 0), v=18), 'VIDRO')
    def difusor(s, y=-104, larg=62, z=6):
        s.caixa((0, y + 8, z), (larg, 20, 2.2), .8, 'CARB', rot=(-14, 0, 0))
        for k in range(5): s.placa([(-9, -3), (9, -1.5), (9, 1.5), (-9, 4)], 1.2, 'CARB', ((k - 2) * larg / 5.4, y + 6, z + .5), (90, 0, 90))
    def splitter(s, y=100, larg=88, z=5, vivo='DET', prof=16):
        pts = [(-larg / 2, -prof)] + [(larg / 2 * math.sin(rd(a)), prof * .5 * math.cos(rd(a))) for a in range(-90, 91, 12)] + [(larg / 2, -prof)]
        s.placa(pts, 1.8, 'CARB', (0, y - prof * .4, z)); 
        s.tubo([(larg / 2 * math.sin(rd(a)), y - prof * .4 + prof * .5 * math.cos(rd(a)), z + 1) for a in range(-90, 91, 15)], .7, vivo, res=3)
    def estrela(s, loc, r, m, rot=(0, 0, 0), esp=1.4, n=5):
        s.placa([((r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / n), (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / n)) for k in range(2 * n)], esp, m, loc, rot, .3)
    def coroa(s, loc, r, h, m='OURO', pontas=6, rot=(0, 0, 0), gemas=True, forro='VEL'):
        """coroa torneada com pontas curvas, bolas, aro de pérolas e veludo por dentro"""
        n = pontas * 8; VV = []; F = []
        R = Matrix.Rotation(rd(rot[0]), 3, 'X') @ Matrix.Rotation(rd(rot[1]), 3, 'Y')
        L = V(loc)
        for i in range(n):
            a = i * math.tau / n; u = (i % 8) / 8; pk = abs(math.cos(u * math.pi)) ** 2.2
            for (rr, hh) in ((r, 0), (r * 1.02, h * .3), (r * (1.04 + .14 * pk), h * (.42 + .5 * pk)), (r * (.96 + .14 * pk), h * (.42 + .5 * pk)), (r * .93, h * .3), (r * .91, 0)):
                VV.append(L + R @ V((rr * math.cos(a), rr * math.sin(a), hh)))
        for i in range(n):
            for j in range(6): F.append((i * 6 + j, ((i + 1) % n) * 6 + j, ((i + 1) % n) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6))
        s.malha(VV, F, m, 50)
        for k in range(pontas):
            a = k * math.tau / pontas; s.esf(L + R @ V((r * 1.14 * math.cos(a), r * 1.14 * math.sin(a), h * .98)), r * .13, m, 12, 8)
            if gemas: b = a + math.pi / pontas; s.esf(L + R @ V((r * 1.03 * math.cos(b), r * 1.03 * math.sin(b), h * .17)), r * .11, 'GEMA' if k % 2 else 'NEON', 10, 6)
        for hh in (.02, .32):
            e = (R @ V((0, 0, 1))).to_track_quat('Z', 'Y').to_euler(); s.toro(L + R @ V((0, 0, h * hh)), r * 1.01, r * .07, m, [math.degrees(q) for q in e], 36, 8)
        if forro: s.esf(L + R @ V((0, 0, h * .22)), (r * .88, r * .88, h * .5), forro, 24, 10, rot)
    def motor(s, y, z, m='METAL', c='DET', esc=1.):
        """V8 com tampas, trompetas e correia"""
        e = esc; s.caixa((0, y, z), (18 * e, 24 * e, 12 * e), 2, 'PRETO')
        for q in (1, -1):
            s.caixa((q * 9 * e, y, z + 6 * e), (9 * e, 25 * e, 6 * e), 2, c, rot=(0, q * 38, 0))
            for k in range(4): s.torno([(1.4 * e, 0), (1.5 * e, 5 * e), (2.7 * e, 8 * e), (2.3 * e, 7.6 * e), (1.1 * e, 4 * e)], m, (q * 3.4 * e, y + (k - 1.5) * 6 * e, z + 6 * e), (0, q * 8, 0), 16)
            for k in range(4): s.tubo([(q * 12 * e, y + (k - 1.5) * 6 * e, z + 1), (q * 17 * e, y + (k - 1.5) * 6 * e, z - 1), (q * 19 * e, y + (k - 1.5) * 5 * e - 5, z - 7 * e)], 1.5 * e, m, res=4)
        s.cil((0, y + 13 * e, z), 5 * e, 2 * e, m, rot=(90, 0, 0)); s.cil((5 * e, y + 13 * e, z + 7 * e), 3 * e, 2 * e, m, rot=(90, 0, 0))
    def cockpit(s, o=None, y=-24, larg=40, comp=74, fundo=17, m='CARB', borda='PRETO', rr=11):
        o = o or s.corpo; s.corta(o, s.caixa((0, y, fundo + 60), (larg, comp, 120), rr, seg=5), m)
        pts = []
        for a in range(0, 360, 12):
            ca, sa = math.cos(rd(a)), math.sin(rd(a)); x = larg / 2 * math.copysign(abs(ca) ** .42, ca); yy = y + comp / 2 * math.copysign(abs(sa) ** .42, sa)
            q = s.topo(x * 1.03, y + (yy - y) * 1.02, o); pts.append(q)
        cu = bpy.data.curves.new('b', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.3; cu.bevel_resolution = 2; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for a, b in zip(sp.points, pts): a.co = (*b, 1)
        ob = bpy.data.objects.new('b', cu); bpy.context.collection.objects.link(ob); ativo(ob); bpy.ops.object.convert(target='MESH'); s.p(bpy.context.object, borda, 60)
    def arcos(s, o=None, f=2.6, m='PRETO', vivo=None, larg=40):
        """cavas das rodas com forro e lábio"""
        o = o or s.corpo
        for (y, z, R, W, x) in (RF, RT):
            for q in (1, -1):
                s.corta(o, cil((q * (x + 2), y, z), R + f, larg if larg < 40 else W + 8, rot=(0, 90, 0), v=48), m)
            if vivo:
                for q in (1, -1):
                    pts = []
                    for a in range(-8, 190, 9):
                        yy, zz = y + (R + f + .5) * math.cos(rd(a)), z + (R + f + .5) * math.sin(rd(a)); h, n = s.raio(o, (q * 300, yy, zz), (-q, 0, 0))
                        if h and abs(h.x) > x - 2: pts.append(h)
                    if len(pts) > 5: s.tubo(pts, 1.1, vivo, res=2, lados=4)
    def chassis(s, larg=50, comp=170, m='CARB'):
        s.caixa((0, -4, 6), (larg, comp, 3), 1.2, m)
        for (y, z, R, W, x) in (RF, RT): s.cil((0, y, z), 2, x * 2 - 8, 'METAL', rot=(0, 90, 0), v=14)
    def chama(s, loc, r, c, rot=(90, 0, 0)):
        s.torno([(r * .8, 0), (r, c * .15), (r * .7, c * .5), (r * .25, c * .85), (0, c)], 'CHAMA', loc, rot, 16); s.torno([(r * .5, 0), (r * .6, c * .12), (r * .3, c * .4), (0, c * .62)], 'CHAMA2', (loc[0], loc[1] - .5, loc[2]), rot, 12)

def pchip(x, y, xs):
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x)
    if n == 2: return np.interp(xs, x, y)
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(n); m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a = 2 * h[i] + h[i - 1]; b = h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    out = np.zeros(len(xs))
    for k, q in enumerate(xs):
        i = min(n - 2, max(0, np.searchsorted(x, q) - 1)); t = (q - x[i]) / h[i]
        out[k] = (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return out
