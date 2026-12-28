"""LENDAS 5.7 (PROPOSTA de 25/12/2026, ainda NÃO está no jogo): carroçarias de chapa com linhas de carro a sério.
Cada estação do casco tem 5 linhas (soleira, cintura, ombro, borda do capô, centro) com cantos de raio próprio; faróis, grelhas, vidros e pintura
são 'decalques' projetados na chapa; guarda-lamas alargados que assentam na carroçaria; jantes modeladas raio a raio."""
import sys
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/remake/lendas_56')
from nucleo import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
TINTA = {}; F = {}; NOMES = {}
def kart(nome, insp, **t):
    def d(f): k = f.__name__[2:]; F[k] = f; TINTA[k] = t; NOMES[k] = (nome, insp); return f
    return d
def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def arc(cx, cy, r, a0, a1, n=8, ry=None): return [(cx + r * math.cos(rd(a0 + (a1 - a0) * i / n)), cy + (ry or r) * math.sin(rd(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def esp_x(P): return [(-x, y) for x, y in P][::-1]
def redondo(P, r, n=4):
    """cantos arredondados num polígono 2D"""
    R = []; k = len(P)
    for i in range(k):
        a, b, c = (V((*P[j % k], 0)) for j in (i - 1, i, i + 1)); u, v = a - b, c - b; q = min(r, u.length * .45, v.length * .45); p0, p1 = b + u.normalized() * q, b + v.normalized() * q
        for j in range(n + 1): t = j / n; w = p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t; R.append((w.x, w.y))
    return R
def ret(x0, y0, x1, y1, r=0):
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; return redondo(P, r) if r else P

class C(K):
    def __init__(s, nome):
        super().__init__(nome); s.bvh = {}
        s.M['PRETOB'] = s.cor('preto_brilho', '0b0c10', .1, .08); s.M['FENDA'] = s.cor('fenda', '050506', 0, .9); s.M['CROMO'] = s.cor('cromo', 'e8ecf2', 1, .06); s.M['LED'] = s.cor('led', 'ffffff', 0, .2, 5)
        s.M['TRAV'] = s.cor('travao', 'd8dde5', .9, .35); s.M['ACO'] = s.cor('aco', '6a7280', .9, .3); s.M['COURO'] = s.cor('couro', '7a4424', 0, .5); s.M['VIDROC'] = s.cor('vidro_claro', '9fd8f0', .0, .05); s.M['DETESC'] = s.cor('det_esc', '3a3d46', .7, .3)
    # ------------------------------------------------------------ casco
    def casco(s, L, m='CORPO', r=(3, 5, 2.2, 5), arco=(12, 6), rake=(0, 0), re=2.4, nv=90, ang=32, pinta=None, corpo=True, sub=3, simples=False):
        """L: linhas (y, xsol, zsol, xcint, zcint, xomb, zomb, xcap, zcap, zcentro)"""
        A = np.array(sorted(L), float); ya, yb = A[0, 0], A[-1, 0]; ys = np.linspace(ya, yb, nv + 1); D = [pchip(A[:, 0], A[:, k], ys) for k in range(1, 10)]
        def seccao(i):
            xs, zs, xc, zc, xo, zo, xk, zk, zz = (d[i] for d in D); P = [(0, zs), (xs, zs), (xc, zc), (xo, zo), (xk, zk), (0, zz)]; R = [P[0]]; rr = list(r)
            for j in range(1, 5):
                a, b, c = (V((*q, 0)) for q in P[j - 1:j + 2]); u, v = a - b, c - b; q = min(rr[j - 1], u.length * .48, v.length * .48); p0 = b + u.normalized() * q if u.length > 0 else b; p1 = b + v.normalized() * q if v.length > 0 else b
                ant = V((*R[-1], 0))
                for k in range(1, sub + 1): w = ant.lerp(p0, k / sub); R.append((w.x, w.y))
                for k in range(1, 5): t = k / 4; w = p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t; R.append((w.x, w.y))
            ant = V((*R[-1], 0)); fim = V((*P[5], 0))
            for k in range(1, sub + 2): w = ant.lerp(fim, k / (sub + 1)); R.append((w.x, w.y))
            return R
        an = []
        for i, y in enumerate(ys): an.append((y, seccao(i), 0))
        fr, tr = [], []
        for t in (30, 60, 80):
            fr.append((yb + re * math.sin(rd(t)), an[-1][1], re * (1 - math.cos(rd(t))))); tr.append((ya - re * math.sin(rd(t)), an[0][1], re * (1 - math.cos(rd(t)))))
        an = tr[::-1] + an + fr; VV = []; FF = []; n = len(an[0][1]); N = 2 * n - 2
        for (y, S, en) in an:
            zm = (S[0][1] + S[-1][1]) / 2; xm = max(p[0] for p in S); hz = max(1, (S[-1][1] - S[0][1]) / 2); T = []
            for (x, z) in S:
                x2 = x * (1 - en / max(xm, en * 1.2)); z2 = zm + (z - zm) * (1 - en / max(hz, en * 1.2)); wf = sm(20, yb, y); wt = sm(-20, ya, y) if y < -20 else 0; wt = sm(20, -ya, -y)
                yy = y - arco[0] * (x2 / 52) ** 2 * wf + arco[1] * (x2 / 52) ** 2 * wt + rake[0] * (z2 - 15) * wf ** 3 + rake[1] * (z2 - 15) * wt ** 3; T.append((x2, yy, z2))
            VV += T + [(-x, a, b) for (x, a, b) in T[-2:0:-1]]
        for i in range(len(an) - 1):
            for j in range(N): FF.append((i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j))
        for i in (0, len(an) - 1):   # tampas em grelha (quads)
            b = i * N
            for j in range(n - 1): a0, a1, c1, c0 = b + j, b + j + 1, b + (N - j - 1) % N, b + (N - j) % N; FF.append(tuple(dict.fromkeys((a0, a1, c1, c0))))
        o = s.malha(VV, [f for f in FF if len(f) > 2], m, ang, 'casco', add=False)
        if pinta: s.pinta(o, pinta)
        s.p(o, None, ang)
        if corpo: s.corpo = o
        return o
    def cavas(s, o=None, f=2.4, fr=True, tr=True, x0=26):
        o = o or s.corpo
        for ok, (y, z, R, W, x) in ((fr, RF), (tr, RT)):
            if ok:
                for q in (1, -1): s.corta(o, cil((q * (x0 + 25), y, z), R + f, 50, rot=(0, 90, 0), v=56), 'FENDA')
        return o
    def arv(s, o):
        if o.name not in s.bvh or s.bvh[o.name][1] != len(o.data.vertices):
            bpy.context.view_layer.update(); s.bvh[o.name] = (BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]), len(o.data.vertices))
        return s.bvh[o.name][0]
    def proj(s, a, b, d, o=None):
        """d: f frente (x,z) · t trás (x,z) · d/e lado direito/esquerdo (y,z) · c cima (x,y)"""
        O, D = {'f': ((a, 260, b), (0, -1, 0)), 't': ((a, -260, b), (0, 1, 0)), 'd': ((260, a, b), (-1, 0, 0)), 'e': ((-260, a, b), (1, 0, 0)), 'c': ((a, b, 260), (0, 0, -1))}[d]
        q, n, i, _ = s.arv(o or s.corpo).ray_cast(V(O), V(D)); q = None if q and ((d == 'd' and q.x < 6) or (d == 'e' and q.x > -6)) else q; return (q, n if n.dot(V(D)) < 0 else -n) if q else (None, V(D) * -1)
    # ------------------------------------------------------------ decalques
    def dec(s, P, d, m, off=.35, o=None, passo=3.2, aro=None, ra=.5, r=0, esp=None):
        """contorno 2D projetado na chapa: vidro, farol, grelha, risca... aro = material do friso à volta; esp = relevo (volume)"""
        if r: P = redondo(P, r)
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            a, b = V(a), V(b); n = max(1, int((b - a).length / passo)); Q += [a.lerp(b, k / n) for k in range(n)]
        nb = len(Q); xs = [q.x for q in Q]; ys = [q.y for q in Q]
        def dentro(p):
            c = False
            for i in range(nb):
                a, b = Q[i], Q[i - 1]
                if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: c = not c
            return c
        G = []; y = min(ys) + passo / 2
        while y < max(ys):
            x = min(xs) + passo / 2
            while x < max(xs):
                p = V((x, y))
                if dentro(p) and min((p - q).length for q in Q) > passo * .45: G.append(p)
                x += passo
            y += passo
        vs, _, fs, *_ = delaunay_2d_cdt(Q + G, [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-5)
        W = []; ok = []; nn = []; ant = None
        for v in vs:
            q, n = s.proj(v.x, v.y, d, o); W.append(q); nn.append(n); ok.append(q is not None)
        fs = [f for f in fs if all(ok[i] for i in f)]
        if not fs: print('DEC VAZIO', s.nome, m, P[0], d); return None
        us = sorted({i for f in fs for i in f}); ix = {a: k for k, a in enumerate(us)}; VV = [W[a] + nn[a] * off for a in us]; FF = [tuple(ix[i] for i in f) for f in fs]
        ob = s.malha(VV, FF, None, 45, 'dec', add=False)
        for p in ob.data.polygons: pass
        import bmesh; b = bmesh.new(); b.from_mesh(ob.data); b.normal_update(); Dn = {'f': V((0, 1, 0)), 't': V((0, -1, 0)), 'd': V((1, 0, 0)), 'e': V((-1, 0, 0)), 'c': V((0, 0, 1))}[d]
        if sum((f.normal.dot(Dn) for f in b.faces)) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
        e = [q for q in b.edges if q.is_boundary]; ge = bmesh.ops.extrude_edge_only(b, edges=e); nv_ = [v for v in ge['geom'] if isinstance(v, bmesh.types.BMVert)]
        for v in nv_: v.co -= Dn * (off + .5) * 1.0
        bmesh.ops.recalc_face_normals(b, faces=b.faces) if False else None; b.to_mesh(ob.data); b.free(); s.p(ob, m, 40)
        if aro:
            pts = [s.proj(q.x, q.y, d, o) for q in Q]; pts = [p + n * (off * .6) for p, n in pts if p is not None]; s.fio(pts, ra, aro, True)
        return ob
    def fio(s, pts, r, m, fecha=False, lados=1):
        cu = bpy.data.curves.new('f', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = lados; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = fecha
        for a, b in zip(sp.points, pts): a.co = (*b, 1)
        ob = bpy.data.objects.new('f', cu); bpy.context.collection.objects.link(ob); ativo(ob); bpy.ops.object.convert(target='MESH'); return s.p(bpy.context.object, m, 60)
    def junta(s, P, d, r=.32, m='FENDA', o=None, off=.02, fecha=False):
        """linha de painel (porta, capô): segue a chapa"""
        W = []; P = P + P[:1] if fecha else P
        for a, b in zip(P, P[1:]):
            a, b = V(a), V(b); n = max(1, int((b - a).length / 2.6)); W += [a.lerp(b, k / n) for k in range(n)]
        W.append(V(P[-1])); W = [s.proj(q.x, q.y, d, o) for q in W]; T = [[]]
        for p, n in W:
            if p is None or (T[-1] and (p - T[-1][-1]).length > 9): T.append([])
            if p is not None: T[-1].append(p + n * off)
        for t in T:
            if len(t) > 1: s.fio(t, r, m)
    def lados(s, f):
        for q, d in ((1, 'd'), (-1, 'e')): f(q, d)
    def dl(s, P, m, **k): s.dec(P, 'd', m, **k); s.dec(P, 'e', m, **k)
    def df(s, P, m, d='f', **k): s.dec(P, d, m, **k); s.dec(esp_x(P), d, m, **k)
    def jl(s, P, **k): s.junta(P, 'd', **k); s.junta(P, 'e', **k)
    def letra(s, t, d, a, b, tam, m, off=.5, o=None, ang=0, esp_=1.0):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = tam; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3; cu.offset = tam * .02; ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); ativo(ob); bpy.ops.object.convert(target='MESH'); ob = bpy.context.object
        ca, sa = math.cos(rd(ang)), math.sin(rd(ang)); esp = -1 if d in 'fd' and d == 'f' or d == 'x' else 1
        import bmesh; bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces); [(bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 2.4], cuts=1), bmesh.ops.triangulate(bm, faces=bm.faces)) for _ in range(2)]
        mau = []
        for v in bm.verts:
            x, y = v.co.x * esp_ , v.co.y; x, y = x * ca - y * sa, x * sa + y * ca
            if d == 'f': x = -x
            if d == 'e': x = -x
            if d == 'cf': x, y = -x, -y
            q, n = s.proj(a + x, b + y, d[0], o)
            if q is None: mau.append(v)
            else: v.co = q + n * off
        bmesh.ops.delete(bm, geom=mau, context='VERTS'); bm.normal_update(); Dn = {'f': V((0, 1, 0)), 't': V((0, -1, 0)), 'd': V((1, 0, 0)), 'e': V((-1, 0, 0)), 'c': V((0, 0, 1))}[d[0]]
        for f in bm.faces:
            if f.normal.dot(Dn) < 0: f.normal_flip()
        bm.to_mesh(ob.data); bm.free(); return s.p(ob, m, 40)
    # ------------------------------------------------------------ mecânica
    def volante(s, y=5, z=43, m='PRETO', d='DET', r=9.5, inc=62, col=True):
        """a coluna desce para dentro do painel (antes saía pelo para-brisas)"""
        super().volante(y, z, m, d, r, inc, False)
        if col: s.tubo([(0, y + .6, z - .6), (0, y + 4.5, z - 12)], 1.5, 'PRETO', res=2)
    def flare(s, eixo='f', m='CORPO', abre=1.6, alt=9, parafusos=True, a0=-6, a1=186, o=None, borda=None, corte=1.):
        """alargador do guarda-lamas: sai da chapa e fecha à volta do pneu"""
        y, z, R, W, x = RF if eixo == 'f' else RT; X = x + W / 2 + abre; R0 = R + 2.4
        for q in (1, -1):
            VV = []; n = 6; aa = np.linspace(a0, a1, 41); vivo = []; cab = []
            for a in aa:
                ca, sa = math.cos(rd(a)), math.sin(rd(a)); R1 = R0 + alt * (1 - .25 * abs(ca) ** 6); h, nn = s.proj(y + R1 * ca, z + R1 * sa, 'd' if q > 0 else 'e', o); xb = abs(h.x) - .8 if h else x + 4
                xb = max(min(xb, X - 1.0), x + 1.5); zb = z + R1 * sa; tp, _n = s.proj(q * xb, y + R1 * ca, 'c', o); R1z = min(zb, tp.z + .25) if tp and sa > .3 else zb   # 28/12: nunca salta para o meio do capô
                pr = [(R0, X - 5), (R0, X - .5), (R0 + .7, X), (R0 + alt * .30, X - .3), (R0 + (R1 - R0) * .8 * corte, xb + (X - xb) * .55), (R1, xb)]
                for (rr, xx) in pr: VV.append((q * xx, y + rr * ca, R1z if rr == R1 else z + rr * sa))
                vivo.append((q * (X + .05), y + (R0 + .6) * ca, z + (R0 + .6) * sa)); cab.append((q * (xb + (X - xb) * .62), y + (R0 + alt * .66) * ca, z + (R0 + alt * .66) * sa))
            FF = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(40) for j in range(n - 1)]; FF += [tuple(range(n)), tuple(40 * n + j for j in range(n))]
            s.malha(VV, FF, m, 38)
            if borda: s.fio(vivo, .7, borda)
            if parafusos:
                for k in range(4, 37, 8): s.esf(cab[k], (1.25, 1.25, 1.25), 'METAL', 10, 6)
    def roda(s, y, z, R, W, x, est, cj, cb='CROMO', pinca='DET', faixa=None, ombro=.62):
        """pneu com ombro e sulcos, aro fundo, disco perfurado, pinça e raios modelados"""
        h = W / 2
        for q in (1, -1):
            L = (q * x, y, z); rot = (0, 90 * q, 0); Mx = Matrix.Translation(V(L)) @ Matrix.Rotation(rd(90 * q), 4, 'Y')
            t = [(R * .70, -h * .8), (R * .80, -h * .98), (R * .93, -h * .95), (R * .99, -h * .78), (R, -h * .6)]
            for c in (-.42, 0, .42): t += [(R, h * (c - .07)), (R * .96, h * (c - .05)), (R * .96, h * (c + .05)), (R, h * (c + .07))]
            t += [(R, h * .6), (R * .99, h * .78), (R * .93, h * .95), (R * .80, h * .98), (R * .70, h * .8)]; s.torno(t, 'PNEU', L, rot, 48, 25)
            if faixa: s.torno([(R * .79, h * .985), (R * .885, h * .985), (R * .885, h * .93)], faixa, L, rot, 48)
            ra = R * .72; s.torno([(ra, -h * .75), (ra, h * .80), (ra * 1.02, h * .94), (ra * .965, h * .97), (ra * .93, h * .90), (ra * .90, h * .5), (ra * .88, -h * .5), (0, -h * .55)], cb, L, rot, 48, 30)
            s.torno([(ra * .70, -h * .1), (ra * .70, h * .04), (ra * .3, h * .06), (0, h * .06)], 'TRAV', L, rot, 36)
            for k in range(10): a = k * math.tau / 10; s.p(cil(Mx @ V((ra * .52 * math.cos(a), ra * .52 * math.sin(a), h * .055)), .45, .5, rot=rot, v=8), 'FENDA')
            pc = [(ra * f * math.cos(rd(a)), ra * f * math.sin(rd(a))) for f, aa in ((.86, range(-24, 25, 8)), (.5, range(24, -25, -8))) for a in aa]; o = s.placa(pc, h * .3, pinca, (0, 0, 0), (0, 0, 0), .5, 40); o.matrix_world = Mx @ Matrix.Translation((0, 0, h * .06))
            def raio(a, w0, w1, z0, z1, r0=.12, r1=.94, tor=0, m=cj, e=.13, n=5):
                VV = []
                for k in range(n + 1):
                    f = k / n; rr = ra * (r0 + (r1 - r0) * f); w = ra * (w0 + (w1 - w0) * f) / 2; zz = h * (z0 + (z1 - z0) * f ** 1.8); aa = a + tor * f; c, sn = math.cos(aa), math.sin(aa); ep = h * e
                    for (u, dz) in ((-w, -ep), (-w * .72, ep * .7), (w * .72, ep * .7), (w, -ep)): VV.append(Mx @ V((rr * c - u * sn, rr * sn + u * c, zz + dz)))
                FF = [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for k in range(n) for j in range(4)] + [(0, 1, 2, 3), tuple(n * 4 + j for j in range(4))]; s.malha(VV, FF, m, 30)
            T = math.tau
            if est == 'te':       # 6 raios largos côncavos
                for k in range(6): raio(k * T / 6, .30, .24, .38, .86)
            elif est == 'dupla':  # 5 raios duplos
                for k in range(5):
                    for u in (-.13, .13): raio(k * T / 5 + u, .13, .12, .36, .88)
            elif est == 'malha':  # BBS: malha cruzada
                for k in range(12): raio(k * T / 12, .07, .07, .5, .84, .22, .95, .32); raio(k * T / 12, .07, .07, .5, .84, .22, .95, -.32)
                for k in range(24): s.p(cil(Mx @ V((ra * .97 * math.cos(k * T / 24), ra * .97 * math.sin(k * T / 24), h * .93)), .5, .8, rot=rot, v=6), 'CROMO')
            elif est == 'turbina':
                for k in range(16): raio(k * T / 16, .10, .20, .55, .84, .2, .95, .55, e=.06)
            elif est == 'y':
                for k in range(7): raio(k * T / 7, .15, .12, .36, .7, .12, .62); raio(k * T / 7, .10, .09, .64, .88, .52, .95, .20); raio(k * T / 7, .10, .09, .64, .88, .52, .95, -.20)
            elif est == 'arame':
                for k in range(20): raio(k * T / 20, .025, .025, .75, .8, .14, .94, .28, 'CROMO', .02, 2); raio(k * T / 20 + .1, .025, .025, .45, .8, .14, .94, -.28, 'CROMO', .02, 2)
            elif est == 'prato':  # calota cheia (Kombi/Fusca)
                s.torno([(ra * .93, h * .80), (ra * .82, h * .93), (ra * .62, h * .93), (ra * .5, h * .86), (0, h * .84)], cj, L, rot, 48); s.torno([(ra * .46, h * .84), (ra * .43, h * 1.02), (ra * .28, h * 1.14), (0, h * 1.19)], 'CROMO', L, rot, 40)
                for k in range(8): a = k * T / 8 + .2; s.p(cil(Mx @ V((ra * .73 * math.cos(a), ra * .73 * math.sin(a), h * .925)), ra * .065, .6, rot=rot, v=10), 'FENDA')
            elif est == 'madeira':
                s.torno([(ra * .93, h * .55), (ra * .93, h * .9), (ra * .78, h * .9), (ra * .78, h * .55)], 'MADE', L, rot, 40)
                for k in range(10): raio(k * T / 10, .12, .10, .72, .72, .15, .82, 0, 'MAD', .1, 2)
            elif est == 'off':
                for k in range(8): raio(k * T / 8, .24, .20, .55, .78, .2, .95)
                for k in range(16): a = k * T / 16; s.p(cil(Mx @ V((ra * .96 * math.cos(a), ra * .96 * math.sin(a), h * .95)), .8, 1.1, rot=rot, v=6), 'METAL')
            if est != 'prato':
                s.torno([(ra * .25, h * .2), (ra * .25, h * .56), (ra * .2, h * .64), (ra * .11, h * .66), (ra * .10, h * .82), (0, h * .86)], cj if est != 'madeira' else 'OURO', L, rot, 24); s.torno([(ra * .1, h * .83), (ra * .06, h * .9), (0, h * .92)], pinca, L, rot, 16)
                for k in range(5): a = k * T / 5 + .3; s.p(cil(Mx @ V((ra * .175 * math.cos(a), ra * .175 * math.sin(a), h * .66)), .55, .9, rot=rot, v=6), 'CROMO')
            if est == 'off' or faixa == 'TACOS':
                for k in range(22):
                    a = k * T / 22
                    for u in (-1, 1): o = s.p(cubo((0, 0, 0), (h * .62, 2.6, 2.2)), 'PNEU'); o.matrix_world = Mx @ Matrix.Rotation(a + (T / 44 if u > 0 else 0), 4, 'Z') @ Matrix.Translation((R * 1.0, 0, u * h * .55)) @ Matrix.Rotation(rd(90), 4, 'Y')
    def rodas(s, est='te', cj='JANTE', cb='CROMO', pinca='DET', faixa=None, tras=None): s.roda(*RF, est, cj, cb, pinca, faixa); s.roda(*RT, tras or est, cj, cb, pinca, faixa)
    def habit(s, y=-24, larg=44, comp=72, fundo=16, borda='PRETO', rr=12, o=None):
        s.cockpit(o, y, larg, comp, fundo, 'CARB', borda, rr); s.bvh.clear(); s.caixa((0, -37, 17.6), (22, 24, 5), 1.2, 'ACO')   # calha do banco
        s.caixa((0, y + comp / 2 - 3.5, 29.6), (larg - 3, 9, 7), 2.5, 'PRETO', rot=(-12, 0, 0))              # painel com mostradores
        for x in (-7, 0, 7): s.torno([(3.0, 0), (3.0, .8), (2.5, .8), (2.4, .4), (0, .4)], 'CROMO', (x, y + comp / 2 - 8.4, 31.2), (72, 0, 0), 18); s.p(cil((x, y + comp / 2 - 8.6, 31.2), 2.2, .5, rot=(72, 0, 0), v=16), 'NEON')
    def parabrisas(s, y=20, larg=40, alt=11, inc=52, m='VIDROC', aro='PRETOB', o=None, curva=9):
        """viseira baixa de barchetta (28/12: mais à frente e mais direita, para o volante nunca a atravessar)"""
        y += 8; inc = max(inc, math.degrees(math.atan2(alt, max(1., y - 14.5))))
        n = 14; B = []; T = []
        for k in range(n + 1):
            u = k / n * 2 - 1; x = u * larg / 2; yy = y - curva * u * u; b, _ = s.proj(x, yy, 'c', o); z = b.z if b else 32; a = alt * (1 - .35 * abs(u) ** 3); B.append((x, yy, z - .3)); T.append((x * .94, yy - a / math.tan(rd(inc)), z + a))
        VV = B + T; ob = s.malha(VV, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)], None, 60, 'pb', add=False); md = ob.modifiers.new('s', 'SOLIDIFY'); md.thickness = .7; aplicar(ob); s.p(ob, m, 60); s.fio(T, .75, aro); s.fio(B, .8, aro)
    def espelhos(s, y=16, x=44, z=None, m='CORPO', alt=7):
        for q in (1, -1):
            b, _ = s.proj(q * (x - 4), y, 'c'); z0 = b.z if b else 33; s.tubo([(q * (x - 5), y, z0 - .5), (q * (x + 1), y - 1, z0 + alt * .7), (q * (x + 5), y - 2, z0 + alt)], .9, 'PRETOB', res=3)
            s.loftx((q * (x + 6), y - 2, z0 + alt + .5), 5.6, 3.2, 3.0, m); s.p(esfera((q * (x + 6), y - 4.4, z0 + alt + .5), (4.6, .9, 2.4), 18, 8), 'CROMO')
    def loftx(s, c, a, b, h, m):
        o = esfera(c, (a, b, h), 20, 12); return s.p(o, m, 60)
    def saida(s, p, r=3.4, m='CROMO', rot=(90, 0, 0), c=9, fogo=False, oval=1):
        """ponteira de escape com parede e interior preto"""
        s.torno([(r * .9, -c), (r, -c * .4), (r, 0), (r * .96, .5), (r * .82, .4), (r * .8, -1), (r * .78, -c * .5)], m, p, rot, 28); s.torno([(r * .8, -c * .45), (0, -c * .45)], 'FENDA', p, rot, 20)
        if fogo: R = Matrix.Rotation(rd(rot[2]), 3, 'Z') @ Matrix.Rotation(rd(rot[1]), 3, 'Y') @ Matrix.Rotation(rd(rot[0]), 3, 'X'); s.torno([(r * .6, -1), (r * .75, 3), (r * .45, 8), (0, 15)], 'CHAMA', p, rot, 14); s.torno([(r * .4, 0), (r * .45, 3), (0, 9)], 'CHAMA2', V(p) + R @ V((0, 0, .6)), rot, 12)
    def fundo(s, m='CARB', larg=78):
        s.placa(redondo([(-larg / 2, -44), (larg / 2, -44), (larg / 2, 37), (-larg / 2, 37)], 3), 2.4, m, (0, 0, 6.6)); s.caixa((0, -2, 7), (44, 190, 3), 1, m)
        for (y, z, R, W, x) in (RF, RT):
            s.cil((0, y, z), 1.8, x * 2 - 8, 'ACO', rot=(0, 90, 0), v=12)
            for q in (1, -1): s.tubo([(q * 20, y - 7, z - 3), (q * 34, y, z - 4)], 1.3, 'ACO', res=1, lados=4); s.tubo([(q * 20, y + 7, z + 4), (q * 34, y, z + 5)], 1.3, 'ACO', res=1, lados=4)
    def lip(s, y, larg, z=4.6, prof=20, curva=12, m='CARB', vivo=None, esp=1.6, aletas=True):
        P = [(-larg / 2, -prof)] + [(larg / 2 * u, -curva * u * u) for u in np.linspace(-1, 1, 21)] + [(larg / 2, -prof)]; s.placa(P, esp, m, (0, y, z), b=.35)
        if vivo: s.fio([(larg / 2 * u, y - curva * u * u + .3, z) for u in np.linspace(-1, 1, 21)], .75, vivo)
        if aletas:
            for q in (1, -1): s.placa([(-9, -1), (4, -1), (1, 8), (-9, 4)], 1.1, m, (q * larg / 2, y - curva - 4, z), (90, 0, 90), .3)
    def difusor(s, y=-108, larg=64, z=8, m='CARB', n=6, vivo=None):
        s.placa(ret(-larg / 2, -12, larg / 2, 14), 1.8, m, (0, y + 8, z - .5), (-17, 0, 0))
        for k in range(n): s.placa([(-11, -4), (12, -1), (12, 1.5), (-8, 5)], 1.0, m if not vivo or k not in (0, n - 1) else vivo, ((k - (n - 1) / 2) * larg / (n - .6), y + 6, z - 1), (90, 0, 90), .25)
    def saia(s, x=50, y0=-46, y1=38, z=6, m='CARB', vivo=None, h=5):
        for q in (1, -1):
            s.placa([(y0, 0), (y1, 0), (y1 - 2, h), (y0 + 6, h * 1.3)], 3.2, m, (q * x, 0, z - 1.5), (90, 0, 90), .6)
            if vivo: s.fio([(q * (x + 1.9), y0 + 1, z - .6), (q * (x + 1.9), y1 - 1, z - .6)], .6, vivo)
            s.placa([(y1 - 6, 0), (y1 + 1, 0), (y1 - 1, 9), (y1 - 5, 8)], 1, m, (q * (x + 2), 0, z - 1), (90, 0, 90), .25)
    def aileron(s, y, z, larg, corda=17, m='CARB', der='CORPO', pes=(-92, 38), px=26, cisne=True, flap=True, alt=14, inc=8, vivo=None):
        """asa GT com pescoço de cisne"""
        s.asa(y, z, larg, corda, m, der, inc, None, m if flap else None, alt)
        for q in (1, -1):
            if cisne: s.placa(redondo([(pes[0] - 5 - y, pes[1] - z - 2), (pes[0] + 9 - y, pes[1] - z - 2), (9, 2), (7, 9), (-1, 9.5), (-4, 3), (2, 4), (4, 1)], 1.2), 1.5, 'ACO' if m == 'CARB' else m, (q * px, y, z), (90, 0, 90), .3)
            else: s.placa([(pes[0] - 6 - y, pes[1] - z - 2), (pes[0] + 8 - y, pes[1] - z - 2), (5, 0), (-4, 0)], 1.6, m, (q * px, y, z), (90, 0, 90), .3)
        if vivo: s.fio([(-larg / 2, y - corda * .5, z - 1), (larg / 2, y - corda * .5, z - 1)], .6, vivo)
    def grelha(s, P, d, n=6, m='FENDA', lam='CARB', aro=None, dire='h', o=None, r=1.5, ra=.6):
        """boca preta com lâminas"""
        s.dec(P, d, m, off=.25, r=r, aro=aro, ra=ra, o=o); xs = [p[0] for p in P]; ys = [p[1] for p in P]
        from bisect import bisect
        for k in range(1, n):
            if dire == 'h':
                y = min(ys) + (max(ys) - min(ys)) * k / n; X = sorted(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(P, P[1:] + P[:1]) if (a[1] > y) != (b[1] > y))
                for a, b in zip(X[::2], X[1::2]): s.junta([(a + .8, y), (b - .8, y)], d, .5, lam, o, .5)
            else:
                x = min(xs) + (max(xs) - min(xs)) * k / n; Y = sorted(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:] + P[:1]) if (a[0] > x) != (b[0] > x))
                for a, b in zip(Y[::2], Y[1::2]): s.junta([(x, a + .6), (x, b - .6)], d, .5, lam, o, .5)
    def gaiola(s, y0=-60, z0=34, h=30, x=20, m='ACO', r=1.9, trave=True):
        s.tubo([(-x, y0, z0), (-x + .5, y0, z0 + h * .7), (-x + 6, y0, z0 + h), (x - 6, y0, z0 + h), (x - .5, y0, z0 + h * .7), (x, y0, z0)], r, m, res=5)
        for q in (1, -1): s.tubo([(q * (x - 4), y0, z0 + h * .9), (q * (x - 3), y0 - 26, z0 + 2)], r * .8, m, res=1)
        if trave: s.tubo([(-x + 1, y0, z0 + h * .3), (x - 3, y0, z0 + h * .85)], r * .6, m, res=1)
    def v8(s, y, z, e=1., compressor=True, tampa='DET'):
        s.motor(y, z, 'CROMO', tampa, e)
        if compressor:
            s.caixa((0, y, z + 13 * e), (13 * e, 22 * e, 9 * e), 1.6, 'ACO')
            for k in range(6): s.caixa((0, y - 9 * e + k * 3.6 * e, z + 14 * e), (14.4 * e, 1.2 * e, 8 * e), .4, 'CROMO', seg=1)
            s.caixa((0, y, z + 20 * e), (17 * e, 17 * e, 5 * e), 1.5, 'CROMO'); s.caixa((0, y + 1, z + 24.4 * e), (19 * e, 15 * e, 5 * e), 1.8, tampa, rot=(8, 0, 0))
            for x in (-5.5, 0, 5.5): s.cil((x * e, y + 9 * e, z + 24.8 * e), 2.1 * e, 1.2, 'FENDA', rot=(98, 0, 0), v=16)
def fazer(k): s = C(k); F[k](s); return s
