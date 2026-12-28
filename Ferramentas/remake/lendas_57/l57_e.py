from chapa import *
from l57_b import desportivo
from l57_d import paralamas
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/remake/lendas_56')
import random
def rocha(s, loc, t, m, g, seg=2):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=seg, radius=1); 
    for v in b.verts: k = 1 + g.uniform(-.22, .22); v.co = V((v.co.x * t[0] * k, v.co.y * t[1] * k, v.co.z * t[2] * k)) + V(loc)
    me = bpy.data.meshes.new('r'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); return s.p(o, m, 12)

@kart('KART VULCÃO', 'muscle cars americanos de 1970 com compressor no capô', corpo='2a2a30', det='ff5a1a', escuro='141418', jante='3a3a42', neon='ff6a10', metalico=.5)
def k_vulcao(s):
    c = s.casco([(-110, 46, 14, 52, 26, 50, 37, 40, 40, 40), (-90, 48, 8, 54, 25, 51, 41, 38, 42, 42), (-66, 49, 7, 55, 26, 51, 42, 38, 42, 42), (-36, 47, 7, 50, 22, 49, 37, 41, 38, 38), (-4, 47, 7, 50, 22, 48, 35, 41, 36.5, 36.5), (28, 48, 7, 51, 22, 49, 35.5, 39, 37, 37.5), (58, 49, 7, 54, 23, 51, 37, 36, 37, 38), (88, 48, 8, 52, 21, 50, 34.5, 34, 35, 36), (108, 46, 9, 50, 20, 48, 32, 34, 33, 33.5)], r=(3, 4, 1.6, 4), arco=(8, 3), rake=(.25, .05), ang=26)
    s.cavas(); s.habit(larg=44); s.fundo('CARB'); s.flare('f', 'CORPO', 2.2, 8, True, borda='NEON'); s.flare('t', 'CORPO', 2.4, 9, True, borda='NEON')
    # frente: grelha a toda a largura com brasa por dentro e 4 faróis
    s.dec(ret(-45, 17, 45, 28.5, 3), 'f', 'FENDA', off=.25, r=2, aro='CROMO', ra=.9); s.dec(ret(-18, 18.6, 18, 27), 'f', 'NEON', off=.4, r=1); [s.junta([(-18, 18.6 + k * 1.7), (18, 18.6 + k * 1.7)], 'f', .65, 'PRETOB', off=.8) for k in range(1, 5)]
    for q in (1, -1): [(lambda p: s.farol(p.x, p.y + .4, p.z, 4.2, 'LED', 'CROMO', rot=(-90, 0, -q * 6), fundo=2))(s.proj(q * x, 23, 'f')[0]) for x in (26.5, 37.5)]
    s.lip(110, 98, 5, 24, 8, vivo='NEON'); s.dec(ret(-30, 9.5, 30, 14, 1), 'f', 'FENDA', off=.3, aro='CARB')
    # placas de basalto com fendas de lava: polígonos sobre a chapa, com brasa entre eles
    g = random.Random(11)
    def lava(d, x0, y0, x1, y1, px, py):
        s.dec(ret(x0, y0, x1, y1), d, 'NEON', off=.12, passo=4); nx = int(round((x1 - x0) / px)); ny = int(round((y1 - y0) / py)); G = [[((x0 + (x1 - x0) * i / nx) + (g.uniform(-.32, .32) * px if 0 < i < nx else 0), (y0 + (y1 - y0) * j / ny) + (g.uniform(-.32, .32) * py if 0 < j < ny else 0)) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx):
                P = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; cx = sum(p[0] for p in P) / 4; cy = sum(p[1] for p in P) / 4; k = g.uniform(.80, .90); s.dec([(cx + (a - cx) * k, cy + (b - cy) * k) for a, b in P], d, 'BASALTO' if g.random() < .6 else 'CORPO', off=g.uniform(.7, 1.3), passo=4, r=.8)
    s.M['BASALTO'] = s.cor('basalto', '35333a', .1, .7)
    for q in (1, -1): x = sorted((q * 15, q * 37)); lava('c', x[0], 30, x[1], 98, 11, 10)
    for d in 'de': lava(d, -40, 11, 34, 31, 9.5, 7)
    lava('c', -36, -108, 36, -88, 10, 10)
    s.junta([(-38, 27), (-37, 60), (-35, 100), (35, 100), (37, 60), (38, 27)], 'c')
    s.corta(c, s.caixa((0, 60, 52), (26, 34, 40), 3)); s.bvh.clear(); s.v8(60, 34, .86, True, 'DET'); [s.tubo([(q * 13, 50 + k * 6, 40), (q * 20, 50 + k * 6, 46), (q * 22, 49 + k * 6, 53)], 1.9, 'COBRE', res=5) for q in (1, -1) for k in range(4)]; [s.torno([(1.3, 0), (1.6, 2), (.9, 6), (0, 10)], 'CHAMA', (q * 22, 49 + k * 6, 53.4), (0, 0, 0), 12) for q in (1, -1) for k in range(4)]
    # cratera atrás
    s.torno([(27, 0), (22, 8), (17, 18), (13.4, 27), (11.6, 29), (9.6, 27.6), (8.4, 22), (0, 20)], 'BASALTO', (0, -84, 38), (0, 0, 0), 15, 10); s.torno([(8.6, 0), (0, .6)], 'CHAMA2', (0, -84, 60.4), (0, 0, 0), 20)
    for a in range(0, 360, 45): r0, r1 = 11.6, 24 + g.uniform(-2, 2); aa = rd(a + 10); s.tubo([(r0 * math.cos(aa), -84 + r0 * math.sin(aa), 66.4), ((r0 + 4) * math.cos(aa + .1), -84 + (r0 + 4) * math.sin(aa + .1), 58), ((r0 + 7.4) * math.cos(aa - .08), -84 + (r0 + 7.4) * math.sin(aa - .08), 50), (r1 * math.cos(aa), -84 + r1 * math.sin(aa), 42)], 1.7, 'NEON', raios=[1.4, 1, 1.2, .8], res=4)
    # 28/12: sem pedras a voar; ficam pousadas na borda da cratera
    for k in range(7): a = k * math.tau / 7; rocha(s, (12.4 * math.cos(a), -84 + 12.4 * math.sin(a), 65.4), [g.uniform(2, 3.2)] * 3, 'BASALTO', g, 1)
    for (x, y, h) in ((-6, -84, 24), (5, -80, 30), (1, -90, 19)): s.torno([(3.4, 0), (4.4, h * .2), (2.4, h * .6), (0, h)], 'CHAMA', (x, y, 58), (0, 0, 0), 14)
    s.dec(ret(-46, 25, 46, 33.5, 3), 't', 'FENDA', off=.3, r=2, aro='CROMO', ra=.6); s.df(ret(8, 27, 43, 31.6), 'FAROLIN', 't', off=.6, r=1.5); [s.junta([(q * (14 + k * 6), 27), (q * (14 + k * 6), 31.6)], 't', .6, 'PRETOB', off=.8) for q in (1, -1) for k in range(5)]
    [s.saida((q * x, -115, 13), 4, 'COBRE', fogo=True) for q in (1, -1) for x in (24, 34)]; s.difusor(-112, 80, 7, vivo='NEON'); s.saia(51, vivo='NEON'); s.parabrisas(18, 56, 12, 50); s.banco('BANCO', 'NEON'); s.volante(d='NEON'); s.rodas('dupla', 'JANTE', 'PRETOB', 'NEON'); s.gaiola(-59, 38, 27, 19, 'PRETOB', trave=False)

@kart('TACO', 'lowriders californianos dos anos 60', corpo='d8941f', det='c8102e', escuro='8a4a14', jante='ffd84a', neon='ffb040', metalico=.2)
def k_taco(s):
    s.M['TORTI'] = s.cor('tortilha_viva', 'e8b04a', 0, .55)
    c = s.casco([(-112, 45, 15, 51, 26, 50, 37, 38, 39, 39), (-90, 47, 8, 54, 25, 52, 39, 38, 40, 40), (-66, 48, 7, 54.5, 25, 52, 39, 38, 40, 40), (-36, 47, 7, 50, 23, 50, 37, 40, 37.5, 37.5), (0, 47, 7, 50, 23, 50, 36, 40, 36.5, 36.5), (30, 47, 7, 51, 23, 50, 36, 38, 37, 37.5), (58, 48, 7, 53.5, 23, 51, 36, 36, 37, 38), (88, 47, 8, 52, 22, 50, 34, 35, 35.5, 36), (110, 44, 10, 49, 20, 47, 31, 34, 32.5, 33)], 'DET', r=(4, 4, 1.4, 4), arco=(6, 3), rake=(.2, -.15))
    s.cavas(); s.habit(larg=44, borda='CROMO'); s.fundo('CARB')
    for ax in 'ft': s.flare(ax, 'DET', 1.4, 4, False, borda='CROMO')
    # pintura lowrider: leques, chamas, risca de ouro
    for q in (1, -1):
        s.dec([(q * a, b) for a, b in ((4, 32), (20, 32), (31, 40), (28, 62), (31, 84), (22, 102), (14, 84), (17, 66), (8, 50))], 'c', 'CORPO', off=.2, aro='OURO', ra=.3); s.dec([(q * a, b) for a, b in ((8, 38), (18, 38), (24, 46), (21, 62), (24, 80), (20, 86), (19, 66), (12, 50))], 'c', 'LARANJA', off=.4)
    s.jl([(-106, 30), (106, 28)], r=1, m='CROMO', off=.1); s.dl([(-40, 12), (34, 12), (40, 20), (18, 26), (-10, 20), (-30, 26), (-42, 20)], 'CORPO', off=.2, aro='OURO', ra=.35); s.jl([(26, 35), (25, 11), (-34, 11), (-37, 36)]); s.lados(lambda q, d: s.letra('EL TACO', d, -4, 23, 9, 'BRANCO', off=.7))
    s.grelha([(-24, 16), (24, 16), (24, 27), (-24, 27)], 'f', 7, lam='CROMO', aro='CROMO', ra=1)
    for q in (1, -1): [(lambda p: s.farol(p.x, p.y + .5, p.z, 3.9, 'LED', 'CROMO', rot=(-90, 0, -q * 5), fundo=2))(s.proj(q * x, 22.6, 'f')[0]) for x in (30.4, 39.8)]
    for y, z, k in ((112, 12, 1), (-117, 14, -1)): s.tubo([(-50, y - k * 14, z), (-42, y - k * 3, z), (0, y, z), (42, y - k * 3, z), (50, y - k * 14, z)], 2.7, 'CROMO', res=8, lados=6)
    # concha de tortilha a crescer dos dois lados (de lado a lado do carro) com recheio
    for q in (1, -1):
        N, M_ = 70, 8; VV = []
        for i in range(N + 1):
            y = -112 + 214 * i / N; t = (y + 5) / 108; alt = 26 * max(0, 1 - abs((y + 58) / 60) ** 2.6) + 8 * max(0, 1 - abs((y - 66) / 44) ** 2.4)
            on = 1.6 * math.sin(i * .9) + .9 * math.sin(i * 2.1)
            for j in range(M_ + 1): v = j / M_; VV.append((q * (43 + 7 * math.sin(v * 1.9) + on * v * .6), y, 34.5 + (alt + on * .7 * (alt > 1)) * v))
        o = s.malha(VV, [(i * 9 + j, i * 9 + j + 1, i * 9 + 10 + j, i * 9 + 9 + j) for i in range(N) for j in range(M_)], None, 60, 'tort', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 2.6; md.offset = 0; aplicar(o); s.p(o, 'TORTI', 60); g = random.Random(q + 5)
        for k in range(26):
            i = g.randint(4, N - 4); j = g.randint(2, 7); p = V(VV[i * 9 + j])
            if p.z > 38: s.p(esfera(p + V((q * 1.0, 0, 0)), (.7, g.uniform(1, 2.6), g.uniform(.8, 1.8)), 10, 6), 'TORT_ESC')
    g = random.Random(4)
    for (ya, yb, z0) in ((-108, -66, 42), (34, 96, 38)):
        ondas = 26 if ya < 0 else 34
        for k in range(ondas): y = g.uniform(ya, yb); x = g.uniform(-34, 34); s.p(esfera((x, y, z0 + g.uniform(0, 3)), (g.uniform(3, 5), g.uniform(3, 5), 3), 12, 7), 'CARNE')
        for q in (1, -1):
            for k in range(9):    # folhas de alface onduladas
                y = ya + (yb - ya) * k / 8; VV = [(q * (30 + u * 2.6 + 1.6 * u * .5 * math.sin(v * 2.6 + k)), y + (v - 2) * 3.0, z0 + 2 + u * 1.5 + 1.0 * u * .6 * math.sin(v * 2.3 + k * 1.7)) for u in range(5) for v in range(6)]; o = s.malha(VV, [(a * 6 + b, a * 6 + b + 1, a * 6 + 7 + b, a * 6 + 6 + b) for a in range(4) for b in range(5)], None, 60, 'alf', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .8; aplicar(o); s.p(o, 'ALF', 60)
        for k in range(8 if ya < 0 else 9): s.caixa((g.uniform(-26, 26), g.uniform(ya + 4, yb - 4), z0 + 5 + g.uniform(0, 1.6)), (6, 6, 5), 1.2, 'KET', rot=(g.uniform(-30, 30), g.uniform(-30, 30), g.uniform(0, 90)))
        for k in range(26): s.caixa((g.uniform(-30, 30), g.uniform(ya + 3, yb - 3), z0 + 5 + g.uniform(0, 3)), (1.3, 9, 1.3), .4, 'MOST', rot=(g.uniform(-20, 20), g.uniform(-10, 10), g.uniform(0, 180)), seg=1)
    L = V((0, 66, 46)); s.torno([(24, 0), (25.5, 2.6), (24, 3.6), (13, 1.6), (10, 5), (8.4, 13), (5, 17), (0, 18)], 'PALHA', L, (-6, 0, 0), 40, 40); s.toro(L + V((0, .5, 4.6)), 10.6, 1.5, 'DET', (-6, 0, 0)); s.toro(L + V((0, 0, 3.2)), 24.6, 1, 'VERM', (-6, 0, 0), 44); [s.esf(L + V((24.8 * math.cos(a), 24.8 * math.sin(a), 1.4 - 2.6 * math.sin(a))), 1.7, 'BRANCO', 10, 6) for a in np.linspace(0, math.tau, 17)[:-1]]
    for q in (1, -1):
        s.tubo([(q * 57, 28, 11), (q * 57.6, 6, 9.6), (q * 57, -20, 10), (q * 55, -44, 15)], 4.4, 'DET', raios=[.95, 1.1, .85, .12], res=8, lados=8); s.torno([(4.6, 0), (4.9, 2), (2, 4), (1, 9), (0, 9)], 'PIMENTO', (q * 57, 27, 11), (-90, 0, 0), 16)
        s.df([(26, 24), (47, 24), (47, 30), (30, 31.5)], 'FAROLIN', 't', off=.5, r=1, aro='CROMO') if q > 0 else None; s.saida((q * 30, -119, 9), 3.6, 'CROMO'); s.tubo([(q * 40, -112, 40), (q * 44, -124, 62), (q * 42, -130, 92)], .6, 'CROMO', res=3)
    s.saida
    s.parabrisas(18, 58, 13, 60, aro='CROMO', curva=6); s.banco('BRANCO', 'DET'); s.volante(m='CROMO', d='DET', r=8.6); s.rodas('arame', 'JANTE', 'OURO', 'VERM', 'BRANCO')

@kart('PIZZA', 'pequenos italianos citadinos feitos forno a lenha', corpo='d0121f', det='ffc93c', escuro='5a2a10', jante='f6f2e6', neon='ff8a20')
def k_pizza(s):
    s.M['MASSA'] = s.cor('massa', 'd89038', 0, .6); s.M['QUEIJO'] = s.cor('queijo', 'ffc83a', 0, .3); s.M['TIJ'] = s.cor('tijolo', 'b0502e', 0, .8); s.M['CIM'] = s.cor('cimento', 'e6d8c0', 0, .8)
    c = s.casco([(-104, 40, 15, 47, 28, 46, 40, 34, 44, 44.5), (-86, 46, 8, 53, 27, 51, 43, 36, 46, 47), (-62, 47, 7, 54, 26, 51, 42, 38, 44, 44.5), (-34, 45, 7, 49, 23, 48, 37, 40, 38, 38), (0, 45, 7, 48, 23, 47, 35.5, 40, 36.5, 37), (30, 45, 7, 50, 23, 48, 37, 36, 39, 40), (58, 46, 7, 53, 24, 49, 38, 32, 40, 42), (82, 41, 9, 48, 24, 43, 35.5, 26, 37.5, 39.5), (98, 32, 13, 38, 24, 34, 31, 20, 32.5, 34)], r=(6, 10, 7, 9), arco=(16, 9), re=6)
    s.cavas(); s.habit(larg=44, borda='CROMO'); s.fundo('CARB'); s.flare('f', 'CORPO', 2, 8, True, borda='DET'); s.flare('t', 'CORPO', 2.2, 9, True, borda='DET')
    s.dl([(-44, 9), (32, 9), (38, 13), (-44, 13)], 'BRANCO', off=.2); s.dl([(-44, 13), (38, 13), (40, 16), (-44, 17)], 'PIMENTO', off=.2); s.jl([(26, 35), (24, 12), (-32, 12), (-36, 36)]); s.lados(lambda q, d: (s.dec(arc(-6, 26, 8.4, 0, 345, 24), d, 'BRANCO', off=.4, aro='DET'), s.letra('24H', d, -6, 26, 7.6, 'CORPO', off=.9)))
    for q in (1, -1): p, n = s.proj(q * 29, 27, 'f'); s.farol(p.x, p.y - .4, p.z, 7, 'LED', 'CROMO', rot=(-82, 0, -q * 18)); p, n = s.proj(q * 29, 17.4, 'f'); s.farol(p.x, p.y, p.z, 3, 'LUZ', 'CROMO', rot=(-90, 0, -q * 16), fundo=2)
    s.dec([(-15, 25), (15, 25), (11, 28), (-11, 28)], 'f', 'CROMO', off=.7, r=1); s.grelha([(-24, 11), (24, 11), (26, 17), (-26, 17)], 'f', 4, lam='CROMO', aro='CROMO'); s.lip(98, 84, 5, 22, 16, vivo='DET')
    # pizza inteira inclinada em cima do capô, com uma fatia a sair
    g = random.Random(9); C0 = V((0, 64, 43.5)); inc = -8
    def ponto(r, a, z=0): R = Matrix.Rotation(rd(inc), 3, 'X'); return C0 + R @ V((r * math.cos(a), r * math.sin(a), z))
    def fatia(a0, a1, dr=0, dz=0):
        am = (a0 + a1) / 2; off = V((math.cos(am) * dr, math.sin(am) * dr, dz)); n = 10; A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for (r, z0, z1, m) in ((27, -1.2, 1.0, 'MASSA'), (25.4, 1.0, 1.9, 'KET'), (24.4, 1.4, 2.6, 'QUEIJO')):
            VV = [ponto(0, 0, z0) + off] + [ponto(r, a, z0) + off for a in A] + [ponto(0, 0, z1) + off] + [ponto(r * (1 + .012 * math.sin(a * 17)), a, z1) + off for a in A]; k = n + 2
            s.malha(VV, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m, 40)
        s.tubo([ponto(27.6, a, 1.6) + off for a in A], 3.0, 'MASSA', res=2, lados=7)
        for (r, f, t) in ((18.5, .25, 'p'), (18, .75, 'p'), (10.4, .5, 'p'), (21.6, .5, 'm'), (13.6, .28, 'o'), (14, .74, 'm')):
            a = a0 + (a1 - a0) * f; L = ponto(r, a, 2.7) + off
            if t == 'p': s.p(cil(L, 3.0, 1.0, rot=(inc, 0, 0), v=20), 'SALS'); [s.esf(L + V((g.uniform(-1.6, 1.6), g.uniform(-1.6, 1.6), .5)), .4, 'CARNE', 8, 5) for _ in range(3)]
            elif t == 'm': s.p(esfera(L, (2.7, 1.3, .5), 12, 6, rot=(inc, 0, g.uniform(0, 180))), 'ALF')
            else: s.toro(L, 1.5, .75, 'PRETO', (inc, 0, 0), 18, 8)
    for k in range(8): fatia(k * math.tau / 8 + .02, (k + 1) * math.tau / 8 - .02, 0 if k != 1 else 6, 0 if k != 1 else 5)
    for k in range(5): p = ponto(0, 0, 2) ; a = math.tau / 8 * (1.15 + k * .17); s.tubo([ponto(20 - k, a, 2), ponto(22 - k, a, 2.4) + V((0, 0, 1.4)), ponto(24.5 - k, a, 4) + V((0, 0, 3.6))], .7, 'QUEIJO', res=3)
    # forno a lenha atrás: cúpula de tijolo, boca com fogo, chaminé
    N = V((0, -84, 42)); s.torno([(25, 0), (26, 3), (25.4, 10), (22, 19), (15, 26), (7, 29.4), (0, 30)], 'CIM', N, (0, 0, 0), 36, 40)
    for j, (r, z, tl) in enumerate(((26.1, 2.6, 0), (25.6, 8, 14), (23.4, 14, 26), (19.6, 19.6, 42), (14.2, 24.2, 58))):
        m_ = int(r * math.tau / 8.6)
        for k in range(m_): a = (k + (j % 2) * .5) * math.tau / m_; o = s.caixa((0, 0, 0), (7.4, 2.4, 4.6), .7, 'TIJ', seg=1); o.matrix_world = Matrix.Translation(N) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, r, z)) @ Matrix.Rotation(rd(tl), 4, 'X')
    B = [(12 * math.cos(rd(a)), 14 * math.sin(rd(a))) for a in range(0, 181, 12)]; s.placa(B, 5, 'FENDA', (0, -108.6, 43), (90, 0, 0), .2); [(lambda o: setattr(o, 'matrix_world', Matrix.Translation((14 * math.cos(rd(a)), -110, 43 + 16 * math.sin(rd(a)))) @ Matrix.Rotation(rd(a - 90), 4, 'Y').inverted()))(s.caixa((0, 0, 0), (5, 5, 5.6), .8, 'TIJ', seg=1)) for a in range(6, 180, 24)]
    for (x, h, r) in ((-5, 8, 3), (0, 12, 4), (5, 9, 3)): s.torno([(r * .7, 0), (r, h * .25), (r * .5, h * .7), (0, h)], 'CHAMA', (x, -111.6, 43.6), (0, 0, 0), 14); s.torno([(r * .4, 0), (r * .55, h * .2), (0, h * .6)], 'CHAMA2', (x, -113.4, 43.6), (0, 0, 0), 12)
    s.p(cil((0, -84, 77), 5, 14, v=24), 'COBRE'); s.torno([(7, 0), (7, 1.6), (0, 6)], 'COBRE', (0, -84, 86), (0, 0, 0), 24); s.toro((0, -84, 72), 5.4, 1.1, 'CROMO')
    for q in (1, -1): [s.p(cil((q * 33, -98 + k * 6.6, 47 + (k % 2) * 0), 3, 20, rot=(90, 0, 0), v=12), 'MAD') for k in range(1)]; s.farol(q * 38, -106, 32, 4.2, 'FAROLIN', 'CROMO', rot=(90, 0, -q * -8)); s.saida((q * 24, -112, 14), 4.4, 'COBRE', fogo=True)
    s.tubo([(30, -52, 44), (34, -78, 78), (37, -96, 104)], 1.3, 'MAD', res=1); s.placa(redondo([(-8, 0), (8, 0), (9, 14), (0, 20), (-9, 14)], 4), 1.2, 'ACO', (37, -96, 103), (112, 0, 0), .4); s.dec(ret(-13, 20, 13, 26, 1), 't', 'BRANCO', off=.5); s.letra('P1ZZA', 't', 0, 23, 5.4, 'CORPO', off=.9)
    s.parabrisas(18, 52, 13, 58, aro='CROMO', curva=10); s.espelhos(14, 44, m='CROMO'); s.banco('BRANCO', 'CORPO'); s.volante(m='MAD', d='CROMO'); s.rodas('te', 'JANTE', 'JANTE', 'VERM')
    for eixo in (RF, RT): [s.p(cil((q * (eixo[4] + eixo[3] / 2 + .6), eixo[0], eixo[1]), 2.4, 1, rot=(0, 90, 0), v=16), 'SALS') for q in (1, -1)]

@kart('DILIGÊNCIA DO XERIFE', 'hot rods Ford dos anos 30 e diligências do faroeste', corpo='8a4a1e', det='e8b84a', escuro='3a2010', jante='c98a40', neon='ffb040')
def k_diligencia(s):
    s.M['CABEDAL'] = s.cor('cabedal', '6a2e14', 0, .45)
    c = s.casco([(-104, 34, 20, 42, 30, 46, 48, 40, 50, 50), (-88, 36, 12, 44, 27, 50, 49, 42, 51, 51), (-60, 36, 9, 42, 25, 49, 46, 42, 48, 48), (-30, 36, 8, 41, 23, 46, 42, 41, 43, 43), (6, 36, 8, 40, 23, 44, 40, 39, 41, 41), (22, 32, 9, 35, 24, 34, 39, 28, 41, 42.5), (30, 22, 10, 24, 25, 22, 38, 15, 41, 43), (76, 17, 10, 19, 24, 17.5, 37, 12, 40, 42)], r=(4, 4, 2, 3), arco=(0, 8), re=2, ang=26)
    s.habit(larg=46, borda='DET'); s.fundo('CARB', 60)
    for q in (1, -1): s.caixa((q * 16, -4, 9), (5, 176, 6), 1.4, 'ESC'); s.tubo([(q * 40.35, 58.6, 13.4), (q * 14, 62, 13)], 2, 'CROMO', res=1); s.tubo([(q * 14, 74, 14), (q * 34, 60, 11)], 1.4, 'CROMO', res=1); s.farol(q * 24, 76, 29, 6.4, 'LED', 'DET', rot=(-90, 0, 0), fundo=8); s.torno([(6.8, 0), (7, -2), (4, -9), (0, -11)], 'DET', (q * 24, 76, 29), (-90, 0, 0), 26)
    # grelha de radiador alta com crânio de boi e chifres
    s.placa(redondo([(-15, 9), (15, 9), (17, 34), (11, 46), (-11, 46), (-17, 34)], 4), 7, 'DET', (0, 82, 0), (86, 0, 0), 1.4); s.placa(redondo([(-12, 12), (12, 12), (13.6, 33), (8.6, 42.6), (-8.6, 42.6), (-13.6, 33)], 3), 1.4, 'FENDA', (0, 86.2, 0), (86, 0, 0), .2); [s.caixa((x, 88, 27 - abs(x) * .16), (.9, 1.4, 29 - abs(x) * .7), .3, 'DET', seg=1) for x in np.linspace(-11, 11, 10)]
    H = V((0, 88, 47)); s.p(esfera(H, (8, 6, 7), 20, 12), 'LOUCA'); s.tubo([H, H + V((0, 7, -8)), H + V((0, 9, -17))], 5, 'LOUCA', raios=[1.2, .95, .8], res=6, lados=8); [s.esf(H + V((q * 4.4, 5.4, -1)), (2.2, 1.8, 2), 'FENDA', 12, 8) for q in (1, -1)]; [s.esf(H + V((q * 4.4, 6.3, -1)), .9, 'NEON', 10, 6) for q in (1, -1)]; [s.esf(H + V((q * 1.7, 13, -17)), (1.1, 1, 1.5), 'FENDA', 10, 6) for q in (1, -1)]
    for q in (1, -1): s.tubo([H + V((q * 6, 0, 3)), H + V((q * 20, 0, 5)), H + V((q * 34, 3, 12)), H + V((q * 38, 6, 26))], 3.4, 'BRANCO', raios=[1.15, 1, .7, .08], res=10, lados=8); s.torno([(4, -2), (4.4, 0), (4, 2)], 'CABEDAL', H + V((q * 9, 0, 3.4)), (0, 90, 0), 18)
    # motor à vista sob capô de cabedal com tachas
    s.corta(c, s.caixa((0, 52, 42), (60, 34, 12), 1)); s.bvh.clear(); s.v8(52, 27, .92, False, 'DET'); [s.torno([(2, 0), (3.6, 6), (3.2, 6.2), (0, 3)], 'DET', (x, 44 + k * 7, 41), (0, 0, 0), 16) for x in (-4, 4) for k in range(3)]
    for q in (1, -1):
        for k in range(4): s.tubo([(q * 13, 40 + k * 7, 30), (q * 22, 39 + k * 7, 27), (q * 27, 34 + k * 6, 17), (q * 30, 24, 12)], 2.1, 'CROMO', res=6, lados=6)
        s.tubo([(q * 30, 26, 12), (q * 36, 10, 10), (q * 36, -34, 10), (q * 38, -42, 11)], 3.4, 'CROMO', res=5, lados=7); s.saida((q * 38.6, -45, 11.2), 4.2, 'DET', rot=(90, 0, q * 20))
        # caixa da diligência: porta com almofada, janelas com cortina, talha dourada
        d = 'd' if q > 0 else 'e'; s.dec([(-26, 16), (0, 16), (2, 38), (-28, 38)], d, 'DET', off=.3, r=2); s.dec([(-24, 18), (-2, 18), (0, 36.4), (-26, 36.4)], d, 'CORPO', off=.5, r=2); s.dec(ret(-22, 26.6, -4, 35), d, 'CABEDAL', off=.8, r=3, aro='DET'); s.estrela((q * 43.6, -13, 22), 4.4, 'DET', (90, 0, 90), 1.6)
        for (a, b) in ((-92, -72), (-56, -36)): s.dec(ret(a, 32, b, 45), d, 'CABEDAL', off=.3, r=2, aro='DET', ra=.6); [s.junta([(a + 3 + k * 3.6, 33), (a + 3 + k * 3.6, 44)], d, .5, 'ESC', off=.5) for k in range(5)]
        s.junta([(-100, 28), (4, 27)], d, .9, 'DET', off=.1); [s.junta([(-98, z), (4, z)], d, .3, 'FENDA') for z in (22, 40)]; s.tubo([(q * 40, 4, 38), (q * 48, 5, 43), (q * 51, 6, 52.6)], 1.3, 'PRETO'); s.p(cil((q * 51, 6, 57), 3.2, 8, v=8), 'LUZ'); s.p(cil((q * 51, 6, 62.6), 4, 3, v=8, r2=1), 'DET'); s.p(cil((q * 51, 6, 52.6), 3.8, 1.4, v=8), 'DET')
        s.tubo([(q * 40, -98, 47), (q * 41, -98, 57), (q * 41, -62, 57), (q * 41, -60, 44)], 1.3, 'DET', res=3)
        s.tubo([(q * 34, -92, 14), (q * 40, -70, 20), (q * 34, -48, 14)], 1.6, 'ACO', res=5); s.tubo([(q * 34, -90, 11), (q * 40, -70, 15), (q * 34, -50, 11)], 1.6, 'ACO', res=5)
        s.farol(q * 34, -105, 38, 4, 'FAROLIN', 'DET', rot=(90, 0, 0)); 
    # bagagem: arca do tesouro, saco de dinheiro, estrela de xerife, laço
    s.caixa((0, -82, 58), (44, 26, 15), 1.6, 'MADE'); o = s.p(cil((0, -82, 65.6), 13, 44, rot=(0, 90, 0), v=28), 'MADE'); [s.torno([(13.4, -1.8), (13.8, 0), (13.4, 1.8)], 'DET', (x, -82, 65.6), (0, 90, 0), 30) for x in (-20, -7, 7, 20)]; s.caixa((0, -68, 64), (7, 2, 8), .8, 'DET'); [s.caixa((x, -82, 57), (3.4, 27, 15.6), .5, 'DET', seg=1) for x in (-20, 20)]
    s.torno([(0, 0), (8, 1), (10, 6), (8.4, 12), (3.6, 16), (3, 17.4), (5, 20), (0, 19)], 'PALHA', (31, -84, 50.4), (0, 0, 0), 22); s.letra; s.estrela((0, s.proj(0, 34, 't')[0].y - .9, 34), 11, 'DET', (90, 0, 0), 2.4); [s.toro((-32, -84, 53 + k * 2.2), 8 - k * .4, 1.2, 'CORDA', (0, 0, k * 40), 30, 8) for k in range(4)]
    s.parabrisas(12, 44, 14, 68, aro='DET', curva=4); s.banco('CABEDAL', 'DET'); s.volante(m='MAD', d='DET'); s.rodas('madeira', 'JANTE', 'DET', 'VERM')

@kart('ESQUELETO T-REX', 'rat rods de estrada feitos no deserto', corpo='f0e6cc', det='5a7a3a', escuro='2a261c', jante='8a7a5a', neon='c8ff4a', metalico=0)
def k_trex(s):
    s.M['OSSOE'] = s.cor('osso_escuro', 'b8a884', 0, .6); s.M['FERRUGE'] = s.cor('ferrugem_viva', '8a4422', .4, .7)
    c = s.casco([(-96, 24, 12, 30, 24, 29, 36, 22, 38, 38), (-60, 30, 8, 37, 24, 38, 38, 34, 39, 39), (-20, 30, 8, 37, 22, 38, 36, 35, 37, 37), (12, 28, 8, 34, 22, 35, 35, 31, 36.5, 37), (30, 20, 9, 24, 22, 23, 35, 17, 38, 39), (66, 14, 10, 17, 22, 16, 33, 11, 36, 37)], 'FERRUGE', r=(3, 3, 2, 3), arco=(0, 4), ang=26)
    s.habit(larg=42, comp=66, y=-26, borda='CORPO'); s.fundo('CARB', 56)
    for q in (1, -1): s.caixa((q * 14, 0, 9), (5, 190, 6), 1.2, 'ESC'); s.tubo([(q * 40, 58.6, 13.4), (q * 12, 60, 13)], 2.6, 'CORPO', raios=[1.3, .9], res=2); s.tubo([(q * 40, -68, 16), (q * 14, -64, 15)], 3, 'CORPO', raios=[1.3, .9], res=2)
    # coluna vertebral + costelas a abraçar o carro
    for k in range(12):
        y = 34 - k * 0 if False else -100 + k * 4.6; z = 40 + 3 * math.sin(k * .3)
        s.torno([(3.4, -2), (4.2, 0), (3.4, 2)], 'CORPO', (0, y, z), (90, 0, 0), 16); s.p(cil((0, y - .6, z + 6), 1.9, 9, rot=(-24, 0, 0), v=8, r2=.5), 'CORPO')
    for k, y in enumerate((22, 9, -5, -19, -33, -47)):
        r = 1 - abs(k - 2.4) * .045
        for q in (1, -1): s.tubo([(q * 33, y - 2, 40), (q * 46 * r, y + 2, 38), (q * 52 * r, y + 5, 26), (q * 46 * r, y + 8, 13), (q * 32, y + 10, 8)], 2.5, 'CORPO', raios=[1.25, 1.1, 1, .8, .45], res=8, lados=8); s.esf((q * 33, y - 2, 40), 3.6, 'CORPO', 14, 8)
    # motor + escapes-osso, crânio por cima da frente
    s.corta(c, s.caixa((0, 50, 42), (50, 30, 14), 1)); s.bvh.clear(); s.v8(48, 26, .84, True, 'DET')
    for q in (1, -1):
        for k in range(4): s.tubo([(q * 12, 38 + k * 6, 28), (q * 20, 37 + k * 6, 29), (q * 25, 34 + k * 6, 38), (q * 27, 30 + k * 6, 46)], 1.9, 'FERRUGE', res=6); s.saida((q * 27.3, 29.6 + k * 6, 47.4), 2.2, 'CORPO', rot=(26, q * 8, 0), c=3)
    K_ = s.casco([(66, 13, 30, 19, 38, 18, 48, 11, 52, 53), (78, 15, 29, 22, 37, 21, 48, 12, 53, 54), (90, 14, 27, 20, 33, 18, 44, 9, 48.6, 49.4), (106, 12, 25, 16.4, 30, 14.6, 38.6, 8, 42, 43), (120, 9.6, 24, 13, 28, 11.6, 35, 6, 38, 38.6), (127, 7, 25, 10, 28, 9, 33, 4.6, 35.4, 36)], 'CORPO', (2, 3, 2.4, 4), (2, 3), re=3, nv=50, corpo=False, ang=36)
    J = s.casco([(68, 11, 13, 15, 16, 14.6, 19, 9, 20, 20), (90, 11, 9, 15, 13, 14.4, 17, 9, 18, 18), (110, 9, 9.6, 12.4, 13, 12, 16.6, 7, 17.4, 17.4), (122, 6, 11, 9, 14, 8.6, 17, 4.6, 18, 18)], 'CORPO', (2, 2, 1.4, 2), (3, 0), re=2, nv=30, corpo=False)
    for q in (1, -1):
        d = 'd' if q > 0 else 'e'; s.dec(arc(80, 43, 6.4, 0, 340, 18, 5.2), d, 'FENDA', o=K_, off=.4, aro='CORPO', ra=1.6); p, n = s.proj(80.5, 42.6, d, K_); s.esf((p.x - q * .6, p.y, p.z), (1.6, 3.4, 3.2), 'NEON', 16, 10); s.dec(arc(94, 38, 4, 0, 340, 14, 3.4), d, 'FENDA', o=K_, off=.4, aro='CORPO', ra=1); s.dec(arc(70, 38, 3, 0, 340, 14, 5), d, 'FENDA', o=K_, off=.4, aro='CORPO', ra=1); s.dec(arc(119, 33, 2.4, 0, 340, 12, 1.6), d, 'FENDA', o=K_, off=.4, aro='CORPO', ra=.7)
        s.tubo([(q * 14, 70, 50), (q * 19, 78, 51.4), (q * 17, 88, 48.6)], 2.4, 'CORPO', raios=[.7, 1.2, .5])
        for k in range(11):
            y = 124 - k * 4.4; L_ = (3.4, 5.6, 7.4, 6, 8, 5.4, 7, 5, 6, 4, 3.4)[k]; x = 10.2 + min(k, 6) * .95; s.p(cil((q * x, y, 27.6 - L_ / 2 + k * .25), 1.7, L_, rot=(180 + 8, 0, 0), v=8, r2=.12), 'LOUCA')
            if k < 9: s.p(cil((q * (8 + min(k, 6) * .9), y - 3.6, 17.5 + 2), 1.4, 5 if k % 2 else 6.6, v=8, r2=.1), 'LOUCA')
        s.tubo([(q * 13, 70, 17), (q * 18, 66, 26), (q * 17, 66, 38)], 3, 'CORPO', raios=[1, .8, 1]); s.fio([(q * 16.4, 66, 34), (q * 16.4, 74, 22)], .8, 'ACO')
        s.farol(q * 24, 78, 22, 5, 'LED', 'FERRUGE', rot=(-90, 0, 0), fundo=6); s.tubo([(q * 15, 66, 20), (q * 24, 74, 17)], 1.3, 'FERRUGE')
        # bracinhos no volante da frente e correntes
        s.tubo([(q * 24, 26, 36), (q * 34, 36, 40), (q * 33, 46, 46)], 1.7, 'CORPO', raios=[1.3, .8, 1.1]); [s.p(cil((q * (33 + u * 1.8), 48, 47), 1, 5, rot=(-60, 0, 0), v=8, r2=.1), 'LOUCA') for u in (-.8, .8)]
        s.farol(q * 24, -101, 28, 4.4, 'FAROLIN', 'FERRUGE', rot=(90, 0, 0)); s.dl
    # cauda-aileron de vértebras
    pts = [V((0, -96 - 4.6 * k, 40 + .34 * k * k * .9)) for k in range(12)]
    for k, p in enumerate(pts): r = 4.4 - k * .3; s.torno([(r * .8, -2), (r, 0), (r * .8, 2)], 'CORPO', p, (90 - k * 6, 0, 0), 14); s.p(cil(p + V((0, 1.4, r + 2.4)), 1.5 - k * .08, 7 - k * .4, rot=(-20 - k * 6, 0, 0), v=8, r2=.3), 'CORPO'); [s.p(cil(p + V((q * (r + 2), 0, 0)), 1.3 - k * .07, 6 - k * .4, rot=(0, 90 * q, 0), v=8, r2=.3), 'CORPO') for q in (1, -1)]
    [s.placa([(-7, 0), (0, 22), (7, 0), (0, 3)], 2, 'CORPO', (q * 6, -148, 78), (70, 0, q * -40)) for q in (1, -1)] if False else None
    s.asa(-104, 62, 84, 13, 'FERRUGE', 'CORPO', 12, None, None, 12); [s.tubo([(q * 20, -90, 38), (q * 22, -104, 61)], 2.6, 'CORPO', raios=[1.3, .9], res=1) for q in (1, -1)]
    for k in range(5): s.dec([(-10 + k * 5 - 1, -90 + k * 2), (-10 + k * 5 + 1, -90 + k * 2), (-10 + k * 5, -78)], 'c', 'DET', off=.3) if False else None
    s.banco('COURO', 'CORPO'); s.volante(m='CORPO', d='NEON'); s.gaiola(-60, 38, 28, 19, 'FERRUGE'); s.rodas('off', 'JANTE', 'FERRUGE', 'NEON')
