from chapa import *
from l57_b import desportivo

def escamas(s, P0, d, nx, ny, px, py, r, m, o=None, off=.5, inv=False):
    """escamas em telha sobre a chapa"""
    for j in range(ny):
        for i in range(nx):
            a = P0[0] + (i + (.5 if j % 2 else 0)) * px; b = P0[1] + j * py; q, n = s.proj(a, b, d, o)
            if q is None: continue
            t = V((0, -1, 0)) if d == 'c' else V((0, -1, 0)); t = (t - n * t.dot(n)).normalized(); l = n.cross(t).normalized()
            VV = [q + l * r * .5 - t * r * .6 + n * .1, q + l * r * .62 + t * r * .2 + n * off, q + t * r * .95 + n * (off + .5), q - l * r * .62 + t * r * .2 + n * off, q - l * r * .5 - t * r * .6 + n * .1, q + n * (off + .9)]
            s.malha(VV, [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], m, 20)

@kart('DRAGÃO', 'supercarros italianos de motor central', corpo='c8101a', det='ffc93c', escuro='4a0508', jante='f0b93a', neon='ff8a1f', metalico=.45)
def k_dragao(s):
    c = s.casco(desportivo(h=1.5, bico=0, cauda=2, cint=3), arco=(14, 6), r=(3, 4, 1.4, 4), ang=28); s.cavas(); s.habit(larg=42); s.fundo('CARB'); s.flare('f', 'CORPO', 1.8, 7, False, borda='DET'); s.flare('t', 'CORPO', 1.8, 8, False, borda='DET')
    # cabeça: focinho, sobrancelhas, olhos, dentes, bigodes, cornos
    fo = s.casco([(66, 13, 24, 17, 30, 15, 39, 8, 41, 42), (84, 12, 20, 17, 27, 15, 37, 8, 40, 41), (100, 10, 17, 14.5, 23, 13, 31, 7, 34, 35), (116, 8, 15, 11.5, 20, 10, 27, 5, 29.5, 30), (124, 6, 15, 9, 19, 8, 24, 4, 26, 26.5)], 'CORPO', (2, 4, 2, 3), (2, 0), re=3, nv=36, corpo=False)
    for q in (1, -1):
        s.tubo([(q * 6, 86, 41), (q * 12, 94, 39), (q * 15.5, 104, 33)], 2.3, 'DET', raios=[1.2, 1, .4]); p, n = s.proj(97 if False else 96, 30.5, 'd' if q > 0 else 'e', fo)
        s.dec([(89, 29.5), (97, 28), (104, 27), (99, 32), (91, 34)], 'd' if q > 0 else 'e', 'PRETOB', o=fo, off=.4, aro='DET', ra=.5); s.dec([(91.5, 30.4), (97, 29), (102, 28), (98, 31.4), (92, 33)], 'd' if q > 0 else 'e', 'OLHO_AM', o=fo, off=.8, passo=2); s.dec([(96, 29.4), (97, 29.2), (97.4, 31.6), (96.4, 32)], 'd' if q > 0 else 'e', 'FENDA', o=fo, off=1.2, passo=1.5)
        s.p(esfera((q * 5.4, 123.5, 25.5), (2.4, 3, 1.9), 16, 8, rot=(0, 0, q * -20)), 'CORPO'); s.p(cil((q * 5.8, 126, 25.6), 1.1, 1, rot=(90, 0, 0), v=12), 'NEON')
        s.tubo([(q * 9, 72, 40), (q * 16, 60, 52), (q * 20, 42, 60), (q * 27, 30, 71)], 3.4, 'DET', raios=[1.2, 1, .7, .06], res=8, lados=7); s.tubo([(q * 14, 74, 36), (q * 24, 64, 41), (q * 32, 52, 50)], 2.2, 'DET', raios=[1.2, .8, .06], res=6)
        s.tubo([(q * 8, 122, 21), (q * 20, 128, 18), (q * 30, 121, 25), (q * 38, 123, 30)], .9, 'DET', raios=[1.3, 1, .7, .1], res=6)
        for k in range(7): y = 119 - k * 6.2; p, n = s.proj(y, 18.6 + k * .55, 'd' if q > 0 else 'e', fo); s.p(cil((p.x + q * .1, y, p.z - 1.8), 1.5 if k % 3 else 2, 4.4 if k % 3 else 6.4, rot=(180, 0, 0), v=8, r2=.1), 'LOUCA')
        # guelras/entradas e escamas nos ombros
        s.dec([(-42, 14), (-30, 12), (-24, 28), (-38, 33)], 'd' if q > 0 else 'e', 'FENDA', aro='DET', r=2); [s.junta([(-40 + k * 3.6, 15), (-36 + k * 3.2, 30)], 'd' if q > 0 else 'e', .7, 'DET', off=.4) for k in range(4)]
        # asas dobradas em nervuras = aileron
        pt = [(q * 34, -70, 40), (q * 46, -78, 78), (q * 62, -96, 92), (q * 74, -118, 84)]; s.tubo(pt, 2.6, 'DET', raios=[1.3, 1.1, .8, .3], res=8, lados=6); b0 = V((q * 34, -92, 42)); mb = []
        for (t, e) in ((pt[3], (q * 74, -118, 84)), (0, (q * 60, -120, 70)), (0, (q * 47, -120, 58)), (0, (q * 35, -112, 46))):
            mb.append(V(e)); s.tubo([V(pt[1]), V(pt[1]).lerp(V(e), .55) + V((0, 0, 5)), V(e)], 1.2, 'DET', raios=[1, .8, .3], res=5, lados=4)
        G = 9; T = [V(pt[1]).lerp(V(pt[2]), .5)] ; VV = []; FF = []
        ar = [V(pt[2])] ; per = [V(pt[2])] + mb + [V((q * 34, -72, 42))]
        for a, b in zip(per, per[1:]):
            for k in range(5): t = k / 5; m_ = a.lerp(b, t); m_ = m_.lerp(V(pt[1]), .18 * math.sin(math.pi * t)); VV.append(m_)
        VV.append(per[-1]); o0 = len(VV); VV.append(V(pt[1]))
        o = s.malha(VV, [(k, k + 1, o0) for k in range(o0 - 1)], None, 60, 'memb', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .9; aplicar(o); s.p(o, 'MEMB', 40)
        s.saida((q * 24, -111, 16), 4.4, 'OURO', fogo=True)
    escamas(s, (-24, 30), 'c', 9, 6, 6, 6.2, 5, 'ESC', off=.4); escamas(s, (-8, 68), 'c', 4, 5, 5.4, 5.6, 4.6, 'DET', fo, .4); escamas(s, (-26, -106), 'c', 10, 5, 5.6, 6, 5, 'ESC', off=.4)
    for k in range(6): s.p(cil((0, -66 - k * 8.4, 45 - k * .3), 3.6 - k * .3, 11 - k * .9, rot=(28, 0, 0), v=4, r2=.1), 'DET')
    s.tubo([(0, -104, 34), (0, -122, 40), (6, -134, 52), (2, -140, 64)], 5, 'CORPO', raios=[1.2, .9, .6, .3], res=8, lados=7); s.placa([(-6, 0), (0, 16), (6, 0), (0, -4)], 2, 'DET', (2, -140, 66), (80, 0, 0))
    s.df([(34, 8), (44, 9), (43, 15), (35, 14)], 'FENDA', aro='DET'); s.lip(104, 98, 4.4, 24, 14, vivo='DET'); s.saia(48, vivo='DET')
    s.dec([(-46, 28), (46, 28), (45, 32), (-45, 32)], 't', 'PRETOB', off=.3); [s.df([(8 + k * 7, 28.7), (13 + k * 7, 28.7), (14.4 + k * 7, 31.3), (9.4 + k * 7, 31.3)], 'FAROLIN', 't', off=.6) for k in range(5)]; s.difusor(-110, 74, vivo='DET')
    s.parabrisas(16, 50, 11, 44, aro='DET'); s.banco('VEL', 'DET'); s.volante(d='DET'); s.rodas('y', 'JANTE', 'PRETOB', 'VERM')

@kart('BANANA', 'supercarros cor de papaia e o Lotus dos anos 60 de cauda aberta', corpo='ffd21f', det='7a3e1e', escuro='4a2a10', jante='26282e', neon='ffe14a')
def k_banana(s):
    c = s.casco([(-106, 40, 20, 46, 32, 43, 40, 26, 43, 44), (-90, 46, 11, 53, 28, 49, 41, 28, 43, 44), (-68, 47, 7, 54, 26, 50, 41, 28, 41, 42), (-40, 42, 6.5, 46, 21, 43, 36, 32, 37, 38), (-6, 41, 6.5, 44, 19, 42, 32, 34, 34.5, 35), (28, 43, 6.5, 47, 20, 44, 32, 28, 34, 35), (58, 47, 6.5, 53, 21, 49, 34, 22, 34, 35.5), (84, 41, 9, 46, 20, 42, 31, 18, 33, 35), (104, 26, 18, 30, 26, 27, 33, 12, 36.5, 38)], r=(5, 8, 5, 8), arco=(20, 8), re=5)
    s.cavas(); s.habit(larg=42); s.fundo('CARB'); s.flare('f', 'CORPO', 1.8, 7, False, borda='ESC'); s.flare('t', 'CORPO', 1.8, 8, False, borda='ESC')
    # talo na frente (tomada de ar) e manchas
    s.tubo([(0, 100, 37), (0, 113, 42), (0, 124, 51), (0, 129, 57)], 6, 'CORPO', raios=[1.5, 1.05, .8, .8], res=8, lados=8); s.p(cil((0, 130.6, 59.6), 5.2, 5, rot=(-32, 0, 0), v=8), 'ESC'); s.p(cil((0, 132, 61.8), 4, 1.2, rot=(-32, 0, 0), v=8), 'DET')
    import random; g = random.Random(5)
    for k in range(34):
        d = g.choice('ccde'); a, b, r = (g.uniform(-30, 30), g.choice([g.uniform(26, 96), g.uniform(-104, -66)]), g.uniform(.9, 2.4)) if d == 'c' else (g.uniform(-40, 40), g.uniform(14, 30), g.uniform(.8, 2))
        if s.proj(a, b, d)[0]: s.dec(arc(a, b, r * 1.6, 0, 320, 8, r), d, 'DET', off=.2, passo=1.6)
    for x in (-16, 0, 16): s.junta([(x * 1.5, 26), (x * 1.25, 70), (x * .55, 98)], 'c', .5, 'ESC')
    # cara de mau: olhos-farol com sobrolho, sorriso-grelha
    for q in (1, -1):
        s.df([(9, 24), (25, 25), (26, 33), (12, 30.5)], 'PRETOB', off=.4, r=2, aro='ESC') if q > 0 else None
        p, n = s.proj(q * 18, 28, 'f'); s.farol(p.x, p.y, p.z, 3.4, 'LED', 'CROMO', rot=(-88, 0, -q * 20), fundo=1)
    s.dec([(-20, 18.5), (0, 16.6), (20, 18.5), (15, 13), (0, 10.6), (-15, 13)], 'f', 'FENDA', off=.3, r=1, aro='ESC'); [s.junta([(x, 12), (x, 17.3)], 'f', .7, 'LOUCA', off=.6) for x in (-12, -8, -4, 0, 4, 8, 12)]
    s.lip(100, 86, 4.6, 26, 18, vivo='CORPO')
    # cascas abertas = asas traseiras (banana descascada) à volta da polpa/motor
    for (ang, L, w) in ((38, 46, 13), (-38, 46, 13), (105, 40, 12), (-105, 40, 12), (0, 40, 12)):
        VV = []; n = 12; m = 7
        for i in range(n + 1):
            t = i / n; ab = 14 + 34 * t ** 1.3; y = -86 - L * t * (1 - .35 * t); la = w * (1 - t ** 2.2) + .6
            for j in range(m):
                u = j / (m - 1) * 2 - 1; A = rd(ang) + u * la / max(ab, 12); rr = ab - .18 * abs(u) ** 2 * la; VV.append((rr * math.sin(A), y, 34 + rr * math.cos(A) * .95))
        FF = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n) for j in range(m - 1)]
        for off, mt in ((0, 'CORPO'), (-1, 'BRANCOB')):
            o = s.malha([V(v) + V((0, 0, 0)) for v in VV], FF, None, 60, 'casca', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.5; md.offset = -1 if off == 0 else 1; aplicar(o)
            if mt == 'BRANCOB': s.M['BRANCOB'] = s.cor('polpa', 'fff2c0', 0, .6)
            s.p(o, mt, 60)
    s.torno([(13, 0), (13.4, 8), (12, 20), (9, 30), (5, 37), (0, 39)], 'BRANCOB', (0, -88, 34), (90, 0, 0), 5, 10)
    for q in (1, -1): s.saida((q * 27, -110, 22), 4.4, 'CROMO'); s.df([(33, 31), (43, 30), (42, 35.6), (34, 36.6)], 'FAROLIN', 't', off=.5, r=2, aro='PRETOB') if q > 0 else None
    s.difusor(-108, 70, 9); s.saia(45, vivo='ESC', y0=-42); s.jl([(26, 33), (24, 12), (-34, 12), (-37, 35)]); s.lados(lambda q, d: (s.dec(arc(-6, 22, 8, 0, 345, 23), d, 'BRANCO', off=.4, aro='ESC'), s.letra('7', d, -6, 22, 12, 'ESC', off=.8)))
    s.parabrisas(17, 50, 12, 48, aro='ESC'); s.espelhos(12, 42); s.banco('COURO', 'CORPO'); s.volante(d='CORPO'); s.gaiola(-60, 38, 27, 18, 'ESC'); s.rodas('malha', 'JANTE', 'CROMO', 'CORPO')

@kart('NINJA', 'supercarros furtivos de faces cortadas', corpo='6a22e0', det='c9a0ff', escuro='140c26', jante='1b1c22', neon='c050ff', metalico=.6)
def k_ninja(s):
    c = s.casco([(-104, 44, 16, 50, 28, 46, 36, 34, 38, 38), (-88, 48, 9, 54.5, 25, 51, 39, 36, 42, 42), (-66, 49, 6.5, 55, 25, 51, 40, 35, 42, 42), (-38, 44, 6.5, 48, 18, 47, 36, 38, 37, 37), (-6, 42, 6.5, 44, 16, 45.5, 32, 38, 34, 34), (26, 46, 6.5, 48, 17, 48, 31, 36, 33, 33), (58, 49, 6, 54, 21, 51, 33, 29, 30, 30), (86, 47, 6, 50, 14, 46, 23, 24, 21.5, 23), (110, 40, 6.5, 42, 9.5, 38, 13, 16, 13, 14)], r=(1, 1.6, .7, 1.4), arco=(12, 3), ang=18, re=1.2)
    s.cavas(f=2.6); s.habit(larg=42, rr=6); s.fundo('CARB'); s.flare('f', 'PRETOB', 1.8, 5, False); s.flare('t', 'PRETOB', 1.8, 5.5, False)
    # máscara: faixa preta a toda a largura com olhos em Y
    s.dec([(-44, 11.5), (-40, 21.5), (-14, 17), (0, 15.4), (14, 17), (40, 21.5), (44, 11.5), (30, 8), (12, 12), (-12, 12), (-30, 8)], 'f', 'PRETOB', off=.3)
    s.df([(22, 14.2), (40, 18.8), (39.6, 20.4), (21, 16)], 'NEON', off=.7); s.df([(30, 15), (32.4, 15.8), (38, 10.4), (35.4, 10.2)], 'NEON', off=.7); [s.df([(17 + k * 5, 8.4), (20 + k * 5, 8), (22 + k * 5, 11), (18.6 + k * 5, 11.6)], 'FENDA', off=.65) for k in range(3)]
    s.lip(112, 98, 4.2, 28, 14, vivo='NEON')
    # facetas pintadas de preto no capô e shuriken
    s.df([(13, 30), (30, 34), (24, 62), (18, 84), (10, 60)], 'PRETOB', 'c', off=.25); s.df([(16, 36), (26, 38), (21, 56)], 'FENDA', 'c', off=.5, aro='NEON', ra=.4)
    st = []; [st.append(((9 if k % 2 == 0 else 2.6) * math.sin(k * math.pi / 4 + .2), 72 + (9 if k % 2 == 0 else 2.6) * math.cos(k * math.pi / 4 + .2))) for k in range(8)]; s.dec(st, 'c', 'CROMO', off=.6, passo=2); s.dec(arc(0, 72, 1.5, 0, 330, 10), 'c', 'FENDA', off=.9, passo=1.5)
    s.dl([(-46, 10), (-30, 9), (-10, 30), (-20, 34), (-44, 26)], 'PRETOB', off=.25); s.dl([(-40, 13), (-32, 12), (-20, 25), (-36, 22)], 'FENDA', off=.5, aro='NEON', ra=.45); s.jl([(-10, 30), (28, 12), (40, 13)], r=.7, m='NEON', off=.2)
    s.saia(48, vivo='NEON', y0=-44)
    # traseira em lâminas, escape hexagonal, bainhas de katana
    s.dec([(-47, 26), (47, 26), (41, 34), (-41, 34)], 't', 'PRETOB', off=.3); s.df([(6, 29.4), (26, 29.4), (30, 27.4), (44, 27.4), (43, 29), (31, 29), (27, 31), (6, 31)], 'NEON', 't', off=.7); [s.df([(10 + k * 6, 13), (14 + k * 6, 13), (16 + k * 6, 23), (12 + k * 6, 23)], 'FENDA', 't', off=.4) for k in range(5)]
    for q in (1, -1): s.saida((q * 8, -108, 18), 5, 'PRETOB', c=9); s.placa([(-112, 34), (-80, 40), (-88, 50), (-118, 58)], 1.6, 'CORPO', (q * 43, 0, 0), (90, 0, 90), .3); s.fio([(q * 44, -84, 49.6), (q * 44, -117, 57.6)], .6, 'NEON')
    s.asa(-108, 58, 88, 14, 'CARB', 'CORPO', 14, None, None, .1); s.difusor(-108, 78, 7, vivo='NEON')
    for q in (1, -1):
        a, b = V((q * 26, -66, 34)), V((-q * 22, -76, 100)); u = (b - a).normalized(); e = [math.degrees(t) for t in u.to_track_quat('Z', 'Y').to_euler()]
        s.tubo([a, a + u * 42], 2.2, 'PRETOB', res=1, lados=6); [s.p(cil(a + u * t, 2.7, 1.6, rot=e, v=14), 'OURO') for t in (3, 30, 41)]; s.p(cil(a + u * 44, 5, 1.4, rot=e, v=8), 'OURO'); s.p(cil(a + u * 56, 1.9, 23, rot=e, v=10), 'CORPO'); [s.p(cil(a + u * (47 + k * 3), 2.15, .8, rot=e, v=8), 'PRETOB') for k in range(8)]; s.p(cil(a + u * 68, 2.4, 2, rot=e, v=12), 'OURO')
    s.tubo([(4, -72, 66), (14, -86, 60), (10, -100, 66), (20, -116, 58)], 1.6, 'VERM', raios=[1, 1.2, 1, .3]); s.tubo([(4, -72, 66), (-4, -90, 58), (4, -104, 56), (0, -122, 50)], 1.6, 'VERM', raios=[1, 1.2, 1, .3])
    s.parabrisas(18, 54, 11, 40, 'VIDRO', 'PRETOB', curva=14); s.espelhos(13, 44, m='PRETOB'); s.banco('BANCO', 'NEON'); s.volante(d='CORPO'); s.rodas('turbina', 'CORPO', 'PRETOB', 'NEON')

@kart('NAVE HOVER', 'cunhas futuristas italianas dos anos 70 em inox escovado', corpo='c4ccd6', det='3a8aff', escuro='1a1c26', jante='2b2e36', neon='40c8ff', metalico=.95)
def k_nave(s):
    c = s.casco([(-104, 42, 18, 48, 27, 45, 35, 38, 38, 38.5), (-84, 45, 12, 51, 26, 47, 38, 39, 41, 42), (-60, 46, 10, 52, 25, 47, 38, 39, 40.5, 41), (-30, 46, 10, 51, 24, 47, 35, 39, 37, 37), (0, 46, 10, 51, 23.5, 47, 33, 39, 35, 35), (30, 46, 10, 51, 23, 47, 31, 39, 33, 33.5), (60, 45, 10, 50, 21.5, 46, 27, 38, 28, 28.5), (90, 43, 11, 47, 18.5, 44, 22, 36, 22.4, 22.6), (112, 39, 13, 43, 16, 41, 17.6, 33, 17.8, 18)], r=(1.5, .8, 1, 1.5), arco=(6, 2), ang=20, re=1)
    s.habit(larg=42, rr=6); s.caixa((0, -4, 9), (70, 176, 5), 2, 'ESC')
    s.jl([(-104, 27), (-60, 25), (0, 23.5), (60, 21.5), (90, 18.5), (108, 16.3)], r=1.1, m='PRETOB', off=0); s.jl([(-104, 27), (-60, 25), (0, 23.5), (60, 21.5), (90, 18.5), (108, 16.3)], r=.4, m='NEON', off=1)
    s.dec([(-42, 13.6), (42, 13.6), (41, 17), (-41, 17)], 'f', 'PRETOB', off=.3); s.dec([(-40, 15), (40, 15), (39.6, 15.9), (-39.6, 15.9)], 'f', 'LED', off=.7); s.df([(26, 14.2), (32, 14.2), (32, 16.6), (26, 16.6)], 'LUZ', off=.8)
    s.junta([(-37, 27), (-34, 100), (34, 100), (37, 27)], 'c'); [s.junta([(-22, 40 + k * 5), (22, 40 + k * 5)], 'c', 1.0, 'PRETOB', off=.1) for k in range(7)]; s.df([(27, 30), (33, 30), (31, 98), (29, 98)], 'DET', 'c', off=.2)
    s.dec([(-10, 86), (10, 86), (12, 96), (-12, 96)], 'c', 'FENDA', aro='NEON', ra=.5)
    # rodas deitadas: anéis de levitação
    for (y, z, R, W, x) in (RF, RT):
        for q in (1, -1):
            L = (q * 47, y, 9); rot = (0, q * 9, 0); r = R * 1.15; s.torno([(r * .6, -4), (r, -4.6), (r * 1.08, -2), (r * 1.08, 2), (r, 4.4), (r * .66, 4.8), (r * .6, 3)], 'PRETOB', L, rot, 40, 30); s.torno([(r * 1.085, -1), (r * 1.11, 0), (r * 1.085, 1)], 'NEON', L, rot, 40); s.torno([(r * .61, -3.6), (r * .4, -4.6), (0, -4.8)], 'NEON', L, rot, 30)
            s.torno([(r * .58, 3), (r * .5, 5), (r * .2, 6.4), (0, 6.6)], 'JANTE', L, rot, 30, 30); [s.p(cil((L[0] + r * .82 * math.cos(k * math.tau / 10), y + r * .82 * math.sin(k * math.tau / 10), 13.9 - q * r * .82 * math.cos(k * math.tau / 10) * .158), 1.3, .8, rot=rot, v=6), 'CROMO') for k in range(10)]
            s.tubo([(q * 32, y, 16), (q * 40, y, 15), (q * 46, y, 14)], 2.6, 'ACO', res=2); s.torno([(r * .95, 0), (r * .7, -5), (0, -5)], 'NEON', (q * 48, y, 4), rot, 24) if False else None
    # portas de gaivota levantadas
    for q in (1, -1):
        for (P, m, dx) in ((redondo([(-34, 0), (24, 0), (20, 20), (-6, 30), (-30, 28)], 2), 'CORPO', 0), (redondo([(-28, 13), (17, 13), (14, 20), (-7, 27.4), (-26, 25.6)], 2), 'VIDRO', 1.2)):
            o = s.placa(P, 2.4 if m == 'CORPO' else 1, m, (0, 0, 0), (0, 0, 0), .4); o.rotation_euler = (rd(90), 0, rd(90)); bpy.context.view_layer.update(); aplicar(o); ativo(o); bpy.ops.object.transform_apply(rotation=True, location=False); o.rotation_euler = (0, q * 28, 0) if False else (0, rd(q * 14), 0); o.location = (q * (45.4 + dx), -2, 32)
        s.tubo([(q * 41, -24, 33), (q * 49.5, -26, 46)], 1.3, 'CROMO', res=1); s.tubo([(q * 41, 14, 32), (q * 49, 14, 44)], 1.3, 'CROMO', res=1); s.jl([(24, 32), (22, 12), (-34, 12), (-37, 34)]) if q > 0 else None
    # traseira: dois reatores, bobinas, tubos
    s.dec(ret(-42, 24, 42, 33, 1), 't', 'PRETOB', off=.3); [s.df(ret(8 + k * 8.4, 26, 15 + k * 8.4, 31.4), 'FAROLIN' if k < 3 else 'LUZ', 't', off=.6) for k in range(4)]
    for q in (1, -1):
        s.torno([(7, -26), (10, -22), (11.4, -8), (11.4, 6), (9.6, 12), (8.8, 11), (8, 2), (0, 0)], 'CORPO', (q * 24, -92, 50), (90, 0, 0), 36, 30); s.torno([(7.8, 3), (4, 5), (0, 5.4)], 'NEON', (q * 24, -92, 50), (90, 0, 0), 28); [s.toro((q * 24, -100 + k * 6, 50), 11.6, 1.1, 'DET' if k % 2 else 'PRETOB', (90, 0, 0), 36, 8) for k in range(4)]
        s.tubo([(q * 24, -66, 50), (q * 30, -50, 46), (q * 40, -40, 38)], 2.4, 'ACO'); s.caixa((q * 24, -86, 42), (8, 22, 10), 2, 'ESC')
    s.caixa((0, -84, 46), (22, 24, 13), 2.4, 'ESC'); [s.toro((0, -92 + k * 5, 53), 6, 1.2, 'NEON' if k % 2 else 'COBRE', (90, 0, 0), 28, 8) for k in range(4)]; s.torno([(5, 0), (5, 4), (3, 7), (0, 7.6)], 'NEON', (0, -84, 58), (0, 0, 0), 24)
    s.parabrisas(20, 60, 15, 36, 'VIDRO', 'PRETOB', curva=3); s.banco('BANCO', 'NEON'); s.volante(d='NEON'); s.gaiola(-58, 36, 27, 19, 'ACO', trave=False); s.letra('ITM', 't', 0, 20.5, 6, 'PRETOB', off=.5)
