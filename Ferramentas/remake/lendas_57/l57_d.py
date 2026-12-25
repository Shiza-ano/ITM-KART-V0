from chapa import *

def pena(s, a, b, w, cores, n=9, curva=(0, 0, 0)):
    """pena/folha: lâmina com raque e 3 cores"""
    a, b = V(a), V(b); d = (b - a); L = d.length; lat = d.cross(V((0, 1, 0))).normalized() * w; no = d.cross(lat).normalized(); VV = []; c = V(curva)
    for i in range(n + 1): t = i / n; p = a + d * t + c * math.sin(t * math.pi); la = math.sin(min(1, t * 1.5 + .12) * math.pi * .5) * (1 - max(0, (t - .72) / .28) ** 2 * .96); VV += [p - lat * la, p + no * .9, p + lat * la, p - no * .6]
    for (i0, i1), m in zip(((0, n // 2), (n // 2, n - 2), (n - 2, n)), cores):
        s.malha(VV, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(i0, i1) for j in range(4)], m, 60)
def paralamas(s, eixo, m, L=(26, 30), larg=None, sobe=5, borda=None, xi=None):
    """guarda-lamas soltos tipo anos 40: concha que cobre o pneu"""
    y, z, R, W, x = RF if eixo == 'f' else RT; w = (larg or W + 5) / 2
    for q in (1, -1):
        n = 22; m_ = 12; VV = []
        for i in range(n + 1):
            a = -18 + 206 * i / n; ca, sa = math.cos(rd(a)), math.sin(rd(a)); ext = (L[0] if ca > 0 else L[1]); ry = ext + (R + sobe - ext) * 0; cy, cz = y + ca * ext, z + max(-.32, sa) * (R + sobe); f = 1 - .35 * max(0, -sa + .0) * 2
            for j in range(m_ + 1):
                u = j / m_ * 2 - 1; cv = (1 - abs(u) ** 2.6) ** .6; k = 1 - .30 * (1 - cv); VV.append((q * (x + u * w * f), y + (cy - y) * k, z + (cz - z) * k))
        o = s.malha(VV, [(i * (m_ + 1) + j, i * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j) for i in range(n) for j in range(m_)], None, 60, 'pl', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.4; md.offset = 1; aplicar(o); s.p(o, m, 60)
        if borda: s.fio([VV[i * (m_ + 1) + m_] for i in range(n + 1)], .75, borda)

def abre(s, borda, banco, ripa, almof):
    '''habitáculo corrido até à frente, com painel do condutor e um banco de passageiros'''
    s.cockpit(None, 4, 52, 134, 16, 'CARB', borda, 9); s.bvh.clear(); s.caixa((0, 6, 15), (50, 128, 2), .4, 'MADE'); s.caixa((0, 14, 31), (50, 9, 10), 2.5, banco, rot=(-12, 0, 0)); s.caixa((0, 17, 23), (50, 3, 16), .8, banco)
    for x in (-7, 0, 7): s.torno([(3.0, 0), (3.0, .8), (2.5, .8), (2.4, .4), (0, .4)], 'CROMO', (x, 8.6, 33), (72, 0, 0), 18); s.p(cil((x, 8.4, 33), 2.2, .5, rot=(72, 0, 0), v=16), 'NEON')
    for y0 in (40,):
        if almof: [s.caixa((x, y0, 27), (8.2, 15, 6), 2.4, almof if k % 2 else 'CORPO') for k, x in enumerate((-20.5, -12.3, -4.1, 4.1, 12.3, 20.5))]; [s.caixa((x, y0 - 8, 38), (8.2, 5, 18), 2.2, almof if k % 2 else 'CORPO', rot=(-8, 0, 0)) for k, x in enumerate((-20.5, -12.3, -4.1, 4.1, 12.3, 20.5))]
        else: [s.caixa((0, y0 - 6 + k * 3.4, 27), (48, 2.8, 1.8), .5, ripa) for k in range(5)]; [s.caixa((0, y0 - 8.6 - k * .6, 31 + k * 4), (48, 1.6, 3), .5, ripa) for k in range(5)]
        s.caixa((0, y0, 20), (46, 14, 9), 1, 'MADE')
def frentao(s, y, z, x, h, m, aro, n, teto_m, teto=False):
    '''para-brisas alto da frente, dividido em n vidros, com pala por cima'''
    dy = -4
    for q in (1, -1): s.tubo([(q * x, y - 7, z - 3), (q * (x - 1), y - 7 + dy * .5, z + h * .5), (q * (x - 3), y - 7 + dy, z + h)], 2.2, m, res=2); s.tubo([(q * x, y - 7, z), (q * (x + 1), y - 24, z), ], 1.6, m, res=1)
    B = [(u * x, y - 7 * abs(u) ** 1.6, z - 1) for u in np.linspace(-1, 1, 17)]; T = [(u * (x - 3), y + dy - 7 * abs(u) ** 1.6, z + h) for u in np.linspace(-1, 1, 17)]
    s.malha(B + T, [(k, k + 1, 18 + k, 17 + k) for k in range(16)], 'VIDROC', 60); s.fio(T, 1.7, m); s.fio(B, 1.5, aro)
    for k in range(1, n): i = 16 * k / n; i = int(round(i)); s.fio([B[i], T[i]], 1.3, aro)
    s.caixa((0, y - 2, z + h + 1.6), (x * 1.9, 12, 2.4), 1.1, teto_m, rot=(-8, 0, 0))
    if teto: s.casco([(y - 26, 40, z + h - 1, 42, z + h + .5, 41, z + h + 3, 31, z + h + 6, z + h + 7), (y - 8, 42, z + h - 1, 44, z + h + .5, 43, z + h + 3, 33, z + h + 7, z + h + 9), (y + 16, 36, z + h - 1, 38, z + h + .5, 37, z + h + 3, 28, z + h + 6, z + h + 7)], teto_m, (.8, .8, 1.5, 4), (6, 2), re=1.5, nv=26, corpo=False); [s.tubo([(q * 40, y - 22, z - 1), (q * 40, y - 22, z + h)], 1.5, aro, res=1) for q in (1, -1)]

@kart('FUSCA DE CARNAVAL', 'carochas "Cal Look" de rua com o motor à vista', corpo='ff3fb8', det='ffd21f', escuro='5a1060', jante='ffd21f', neon='ff8af0')
def k_fusca(s):
    c = s.casco([(-104, 24, 14, 32, 27, 29, 38, 20, 42, 43), (-86, 33, 9, 41, 27, 38, 42, 26, 48, 50), (-60, 36, 7, 43, 26, 41, 40, 30, 47, 48), (-30, 40, 7, 45, 23, 43, 36, 36, 39, 39.5), (0, 40, 7, 45, 22, 43, 35, 36, 37.5, 38), (30, 37, 7, 42, 23, 39, 36, 30, 39.5, 41), (58, 28, 9, 34, 25, 31, 36, 22, 40.5, 43), (84, 22, 11, 28, 24, 25, 33, 17, 36.5, 38.5), (100, 16, 15, 20, 23, 18, 28, 12, 30, 31)], r=(6, 14, 12, 14), arco=(14, 8), re=6)
    s.habit(larg=44, borda='CROMO'); s.fundo('CARB', 70)
    for ax in 'ft': paralamas(s, ax, 'AZULC' if False else 'ESC2' if 'ESC2' in s.M else s.M.setdefault('TURQ', s.cor('turquesa', '18c4d8', .2, .3)), (25, 27) if ax == 'f' else (27, 29), sobe=7, borda='DET')
    for q in (1, -1): s.placa(redondo([(-40, -7), (34, -7), (34, 7), (-40, 7)], 3), 2.6, 'TURQ', (q * 48, 0, 9), (0, 0, 90)) if False else s.caixa((q * 48, -4, 9), (13, 74, 3), 1.4, 'TURQ'); s.fio([(q * 54.4, -40, 9), (q * 54.4, 32, 9)], .7, 'DET'); [s.caixa((q * 48, -34 + k * 7.5, 10.8), (9, 2, 1), .4, 'PRETO', seg=1) for k in range(9)]
    for q in (1, -1):
        s.farol(q * 40, 84, 27, 7.4, 'LED', 'CROMO', rot=(-78, 0, -q * 4), fundo=9); s.torno([(7.6, 0), (8.6, -1), (8.4, -5), (5, -10), (0, -12)], 'TURQ', (q * 40, 84, 27), (-78, 0, -q * 4), 30)
        s.farol(q * 40, -100, 26, 4.6, 'FAROLIN', 'CROMO', rot=(78, 0, 0), fundo=5); s.p(esfera((q * 40, 58, 41.5), (2.2, 4.4, 1.8), 14, 8), 'LARANJA')
    # frisos, capô, tampa, para-choques com arcos
    s.junta([(0, 26), (0, 100)], 'c', .7, 'CROMO', off=.2); s.junta([(-26, 26), (-24, 60), (-14, 92), (0, 98), (14, 92), (24, 60), (26, 26)], 'c'); s.jl([(-80, 30), (40, 30), (66, 29)], r=.8, m='CROMO', off=.2); s.jl([(26, 35), (25, 13), (-30, 13), (-36, 34)])
    for y, z, k in ((106, 14, 1), (-110, 15, -1)):
        s.tubo([(-46, y - k * 16, z), (-34, y - k * 3, z), (0, y + k * 1.5, z), (34, y - k * 3, z), (46, y - k * 16, z)], 2.3, 'CROMO', res=8); s.tubo([(-24, y - k * 1, z), (-24, y - k * 1, z + 8), (-18, y, z + 10), (18, y, z + 10), (24, y - k * 1, z + 8), (24, y - k * 1, z)], 1.4, 'CROMO', res=5)
    # confete em estrelas e losangos na chapa
    import random; g = random.Random(8); CO = ('DET', 'TURQ', 'LARANJA', 'BRANCO', 'ALF')
    for k in range(46):
        d = g.choice('ccde'); a, b = (g.uniform(-30, 30), g.choice([g.uniform(28, 92), g.uniform(-96, -64)])) if d == 'c' else (g.uniform(-34, 44), g.uniform(14, 27)); r = g.uniform(1.4, 3.2)
        P = [((r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5 + k), (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5 + k)) for i in range(10)] if k % 2 else [(0, r), (r * .6, 0), (0, -r), (-r * .6, 0)]
        s.dec([(a + x, b + y) for x, y in P], d, CO[k % 5], off=.3, passo=2)
    # máscara de carnaval na frente, motor boxer cromado, leque de penas
    M = [(0, 23), (8, 28), (17, 29), (24, 25), (17, 18), (8, 18.5), (0, 21)]
    o = s.placa([(x, z) for x, z in M] + [(-x, z) for x, z in M[::-1][1:-1]], 1.6, 'OURO', (0, 104, 0), (90, 0, 0), .4); s.par(lambda q: s.placa([(q * 5, 23.4), (q * 11, 26), (q * 17, 25), (q * 11, 20.6)], 2.4, 'ESC', (0, 104, 0), (90, 0, 0), .2)); s.esf((0, 105.4, 28), 2.2, 'GEMA', 14, 8)
    for k in range(5): a = rd((k - 2) * 24); pena(s, (math.sin(a) * 3, 103, 28), (math.sin(a) * 20, 97, 28 + math.cos(a) * 17), 3, (('ALF', 'DET', 'ROSA'), ('DET', 'LARANJA', 'TURQ'), ('TURQ', 'ROSA', 'DET'))[k % 3])
    s.caixa((0, -96, 26), (30, 18, 14), 3, 'ACO'); s.p(cil((0, -106, 34), 9, 5, rot=(90, 0, 0), v=30), 'CROMO'); s.torno([(9.4, 0), (8, 1.6), (7, .4), (0, .8)], 'DET', (0, -108.6, 34), (90, 0, 0), 30); s.toro((0, -109, 34), 4, .8, 'PRETO', (90, 0, 0)); [s.p(cil((q * 15, -98, 38), 4, 7, v=18), 'CROMO') for q in (1, -1)]; [s.p(cil((q * 15, -98, 42.6), 4.6, 2.4, v=18), 'ROSA') for q in (1, -1)]
    for q in (1, -1): [s.tubo([(q * 14, -92 - k * 5, 22), (q * 24, -98 - k * 4, 18), (q * 20, -112, 14 + k * 1)], 1.8, 'CROMO') for k in range(2)]; s.torno([(1.8, 0), (2.6, 8), (4.6, 20), (4.2, 20.4), (0, 14)], 'CROMO', (q * 20, -110, 15), (62, 0, 0), 22)
    for cam, (n, r0, r1, w, yy) in enumerate(((13, 14, 58, 6.4, -78), (10, 12, 44, 6, -74), (7, 10, 30, 5, -71))):
        for k in range(n): a = rd(-74 + 148 * k / (n - 1)); C3 = ((('TURQ', 'AZUL', 'DET'), ('ALF', 'TURQ', 'ROSA'), ('DET', 'LARANJA', 'VERM')), (('ROSA', 'CORPO', 'DET'), ('LARANJA', 'DET', 'TURQ')), (('DET', 'BRANCO', 'CORPO'), ('TURQ', 'BRANCO', 'AZUL')))[cam]; pena(s, (math.sin(a) * r0 * .7, yy, 44 + math.cos(a) * r0 * .6), (math.sin(a) * r1 * .95, yy - 14, 42 + math.cos(a) * r1), w, C3[k % len(C3)])
    s.torno([(12, 0), (12, 2), (9, 3.4), (0, 4)], 'OURO', (0, -69, 47), (-90, 0, 0), 30); s.esf((0, -65, 47), 4.6, 'GEMA', 20, 10)
    s.parabrisas(17, 56, 15, 62, aro='CROMO', curva=8); s.espelhos(14, 42, m='CROMO'); s.banco('BRANCO', 'DET'); s.volante(m='BRANCO', d='CROMO'); s.rodas('prato', 'TURQ', 'CROMO', 'DET', 'BRANCO')

@kart('KOMBI DA PRAIA', 'carrinhas "samba" de 1963 rebaixadas', corpo='18b5a4', det='fff6e0', escuro='0e4a44', jante='fff6e0', neon='60ffe0')
def k_kombi(s):
    pin = lambda x, y, z: 'DET' if z > 32 else None
    c = s.casco([(-100, 44, 14, 50, 26, 49, 42, 38, 52, 52), (-84, 47, 8, 52, 26, 51, 44, 40, 53, 53), (-56, 48, 7, 52.5, 26, 51, 44, 41, 52, 52), (-20, 48, 7, 52, 26, 51, 43, 42, 48, 48), (10, 48, 7, 52, 26, 51, 43, 42, 47, 47), (50, 48, 7, 52.5, 26, 51, 43, 41, 47, 47), (80, 47, 8, 51, 26, 49, 42, 38, 46, 46.5), (98, 42, 12, 46, 26, 43, 39, 32, 42, 43)], r=(6, 10, 7, 8), arco=(18, 10), re=8, pinta=pin, ang=40)
    s.cavas(); abre(s, 'CROMO', 'CORPO', 'BRANCO', 'DET'); s.fundo('CARB'); s.flare('f', 'CORPO', 1.6, 4.5, False, borda='CROMO'); s.flare('t', 'CORPO', 1.6, 4.5, False, borda='CROMO')
    # V da frente em creme com friso cromado, faróis e emblema
    s.dec([(-44, 33), (44, 33), (34, 30), (16, 22), (5, 12), (-5, 12), (-16, 22), (-34, 30)], 'f', 'DET', off=.2, aro='CROMO', ra=.7); s.dec(arc(0, 28, 8.6, 0, 345, 24), 'f', 'CORPO', off=.7, aro='CROMO', ra=1); s.letra('ITM', 'f', 0, 28, 8, 'DET', off=1.4)
    for q in (1, -1): p, n = s.proj(q * 31, 22.5, 'f'); s.farol(p.x, p.y, p.z, 6.4, 'LED', 'CROMO', rot=(-90, 0, -q * 16)); p, n = s.proj(q * 34, 32, 'f'); s.esf((p.x, p.y, p.z), (3, 1.6, 1.6), 'LARANJA', 14, 8); s.farol(q * 43, -106, 26, 4, 'FAROLIN', 'CROMO', rot=(90, 0, 0), fundo=3)
    s.jl([(-96, 32), (84, 32)], r=.9, m='CROMO', off=.1); s.jl([(-96, 14), (-90, 14)]) if False else None
    # janelas pequenas a toda a volta
    for k, (a, b) in enumerate(((-90, -75), (-71, -56), (-52, -37), (-33, -18), (-14, 1), (5, 20), (24, 40), (44, 60))): s.dl(ret(a, 35, b, 42.6), 'VIDRO', off=.3, r=2, aro='CROMO', ra=.5)
    s.df([(4, 36.5), (22, 36.5), (28, 40.5), (4, 41.4)], 'VIDRO', off=.3, r=2, aro='CROMO', ra=.5); s.dec(ret(-24, 36, 24, 46), 't', 'VIDRO', off=.3, r=3, aro='CROMO', ra=.5); s.junta([(-26, 33), (-26, 15), (26, 15), (26, 33)], 't')
    s.jl([(24, 33), (24, 12), (-8, 12), (-8, 33)]); s.jl([(-38, 33), (-38, 14), (-8, 14)]); s.dl(ret(18, 26, 22, 27.6, .6), 'CROMO', off=.8)
    for a, b, r, m in ((6, 21, 5, 'ROSA'), (-24, 20, 6.4, 'LARANJA'), (-50 + 82, 27, 3, 'ROSA')):   # flores
        for d in 'de':
            if s.proj(a, b, d)[0]: P = [((r * (.62 + .38 * math.cos(5 * rd(t)))) * math.cos(rd(t)) + a, (r * (.62 + .38 * math.cos(5 * rd(t)))) * math.sin(rd(t)) + b) for t in range(0, 360, 10)]; s.dec(P, d, m, off=.3, passo=2); s.dec(arc(a, b, r * .3, 0, 330, 12), d, 'OURO', off=.6, passo=2)
    for y, z, k in ((104, 11, 1), (-112, 13, -1)): s.tubo([(-50, y - k * 24, z), (-40, y - k * 6, z), (0, y + k * 1.5, z), (40, y - k * 6, z), (50, y - k * 24, z)], 3, 'CROMO', res=8, lados=6)
    for q in (1, -1): s.saida((q * 24, -114, 9), 3)
    # tejadilho cortado: estrutura com pranchas, cortinas e coluna de som
    for q in (1, -1): s.tubo([(q * 40, -96, 50), (q * 40, -94, 74), (q * 40, -86, 78), (q * 40, -56, 78), (q * 40, -50, 72), (q * 40, -50, 48)], 1.8, 'CROMO', res=6); s.tubo([(q * 40, -72, 49), (q * 40, -72, 78)], 1.2, 'CROMO', res=1)
    [s.tubo([(-40, y, 78), (40, y, 78)], 1.4, 'CROMO', res=1) for y in (-86, -72, -57)]
    def toldo(k): return 'DET' if k % 2 else 'CORPO'
    for k in range(10): x = -40 + k * 8.9; s.caixa((x, -92.6, 71), (8.9, 1.2, 13), .5, toldo(k), rot=(-6, 0, 0), seg=1)
    def prancha(x, cor, risca, L=112, w=9.5, yc=-52, z=82, ang=0):
        P = [(w * math.sin(math.pi * min(1, (t * .94 + .03)) ** .8) ** .62, (t - .5) * L) for t in np.linspace(0, 1, 26)]; P = P + [(-a, b) for a, b in P[::-1]]; o = s.placa(P, 2.6, cor, (x, yc, z), (5, 0, ang), 1.1, 40); s.placa([(1.6, -L * .47), (1.6, L * .47), (-1.6, L * .47), (-1.6, -L * .47)], 3.0, risca, (x, yc, z), (5, 0, ang), .2)
        s.placa([(-7, 0), (3, 0), (-6, 9)], 1.4, risca, (x, yc - L * .42, z - 5), (90, 0, 90), .3)
    prancha(-24, 'ROSA', 'BRANCO'); prancha(0, 'DET', 'LARANJA', 120); prancha(24, 'AZUL', 'OURO')
    for q in (1, -1): s.caixa((q * 28, -78, 58), (16, 14, 18), 2, 'MADE'); s.torno([(6, 0), (5.6, 1), (2, .2), (0, 1)], 'PRETO', (q * 28, -70.8, 57), (-90, 0, 0), 24); s.toro((q * 28, -70.6, 57), 6, .7, 'NEON', (90, 0, 0))
    frentao(s, 78, 46, 43, 25, 'DET', 'CROMO', 2, 'DET'); s.espelhos(66, 49, m='CROMO'); s.banco('COURO', 'DET', z=22); s.volante(m='DET', d='CROMO', z=48, r=10.5); s.rodas('prato', 'JANTE', 'CROMO', 'DET', 'BRANCO')

@kart('ELÉTRICO 67', 'elétricos do Porto transformados em hot rod', corpo='f2b81a', det='c8102e', escuro='4a3010', jante='c8102e', neon='ffe080')
def k_eletrico(s):
    pin = lambda x, y, z: 'CREME' if z > 34 else None; s.M['CREME'] = s.cor('creme', 'fff3d6', .1, .3)
    c = s.casco([(-104, 36, 13, 41, 26, 40, 44, 34, 47, 47), (-92, 44, 8, 48, 26, 47, 45, 40, 48, 48), (-60, 47, 7, 51, 26, 50, 45, 43, 48, 48), (0, 47, 7, 51, 26, 50, 45, 43, 48, 48), (60, 47, 7, 51, 26, 50, 45, 43, 48, 48), (92, 44, 8, 48, 26, 47, 46, 40, 50, 50), (106, 36, 13, 41, 26, 40, 45, 34, 49, 49)], r=(4, 5, 4, 4), arco=(26, 24), re=3, pinta=pin, ang=36)
    s.cavas(); abre(s, 'MADE', 'MADE', 'MAD', None); s.fundo('CARB'); s.flare('f', 'PRETOB', 1.6, 5, True); s.flare('t', 'PRETOB', 1.6, 5, True)
    s.jl([(-92, 34), (92, 34)], r=1, m='OURO', off=.1); s.jl([(-92, 23.5), (92, 23.5)], r=.7, m='DET', off=.1); s.junta([(-38, 34), (38, 34)], 'f', 1, 'OURO', off=.1); s.junta([(-38, 34), (38, 34)], 't', 1, 'OURO', off=.1)
    for k in range(9): a = -84 + k * 19.4; s.dl(ret(a, 36, a + 15.6, 44), 'VIDRO', off=.3, r=1.6, aro='MADE', ra=.7)
    for d in 'ft': s.dec(ret(-12, 36, 12, 46), d, 'VIDRO', off=.3, r=1.5, aro='MADE', ra=.7); s.df(ret(15.5, 36, 31, 45), 'VIDRO', d, off=.3, r=1.5, aro='MADE', ra=.7)
    for k in range(7): [s.dl(ret(-30 + k * 9.5 - .3, 11, -30 + k * 9.5 + .3, 22), 'ESC', off=.3) for _ in (0,)]
    # farol único gigante, número, grelha salva-vidas, para-choques
    p, n = s.proj(0, 26, 'f'); s.farol(0, p.y + 1, 26, 9.6, 'LED', 'CROMO', rot=(-90, 0, 0), fundo=6); s.df(ret(20, 25, 30, 31), 'PRETOB', off=.4, r=1, aro='OURO') ; [s.letra('67', 'f', q * 25, 28, 6, 'CREME', off=.9) for q in (1, -1)]
    s.lados(lambda q, d: (s.dec(arc(0, 17, 8, 0, 345, 23), d, 'CREME', off=.4, aro='OURO'), s.letra('67', d, 0, 17, 10, 'DET', off=.9)))
    pts = [(-46, 84, 7), (-34, 106, 6), (0, 118, 5), (34, 106, 6), (46, 84, 7)]; s.tubo(pts, 2, 'DET', res=8); s.tubo([(x * .92, y - 3, 14) for x, y, z in pts], 1.6, 'DET', res=8)
    for k in range(13): u = -1 + k / 6; s.tubo([(u * 40, 116 - 24 * u * u - 2, 14), (u * 41.5, 118 - 26 * abs(u) ** 2.2, 5)], 1.0, 'DET', res=1)
    s.tubo([(-44, -88, 12), (-30, -110, 12), (0, -116, 12), (30, -110, 12), (44, -88, 12)], 2.6, 'CROMO', res=8)
    for q in (1, -1): s.farol(q * 24, -108, 26, 4.4, 'FAROLIN', 'OURO', rot=(90, 0, -q * -14)); s.saida((q * 12, -118, 9), 3.8, 'COBRE', fogo=True); s.caixa((q * 55, -4, 9), (9, 58, 2.6), 1, 'MADE'); s.tubo([(q * 52, 24, 14), (q * 54, 26, 30), (q * 53, 26, 44)], 1, 'OURO'); s.tubo([(q * 52, -34, 14), (q * 54, -36, 30), (q * 53, -36, 44)], 1, 'OURO')
    # tejadilho traseiro com clarabóia, trólei com faíscas, bobine à vista, sino
    te = s.casco([(-104, 34, 70, 36, 71, 35, 73, 28, 76, 77), (-90, 42, 69, 44, 70.5, 43, 73, 33, 77, 79), (-66, 42, 69, 44, 70.5, 43, 73, 33, 77, 79), (-54, 40, 69, 42, 70.5, 41, 72.6, 31, 76, 78)], 'CREME', (.8, .8, 1.5, 4), (3, 8), re=1.5, nv=26, corpo=False); s.caixa((0, -80, 81), (34, 34, 5), 1.6, 'DET'); [s.caixa((q * 17.2, -92 + k * 8, 81), (.8, 5.4, 2.8), .3, 'NEON', seg=1) for q in (1, -1) for k in range(4)]
    for q in (1, -1): [s.tubo([(q * 40, y, 47), (q * 40, y, 71)], 1.5, 'OURO', res=1) for y in (-58, -78, -96)]
    s.caixa((0, -82, 58), (26, 22, 18), 3, 'ESC'); [s.toro((0, -91 + k * 4.6, 58), 9.4, 1.5, 'COBRE', (90, 0, 0), 30, 8) for k in range(5)]; s.torno([(7, 0), (5, 2), (0, 3)], 'NEON', (0, -70, 58), (-90, 0, 0), 24)
    s.torno([(6, 0), (6, 3), (3, 5), (0, 5)], 'ACO', (0, -84, 83), (0, 0, 0), 20); s.tubo([(0, -84, 86), (0, -104, 102), (0, -128, 118)], 1.4, 'ACO', res=2); s.toro((0, -129, 119.5), 3.2, 1, 'COBRE', (0, 90, 0)); [s.placa([(0, 0), (3, 6), (1.4, 6), (5, 14), (-1, 7.4), (.8, 7.4), (-2, 2)], .9, 'NEON', (0, -129, 122), (90, 0, a)) for a in (0, 70, 130)]
    s.torno([(0, 8), (3, 7.6), (4.4, 4), (5.6, .6), (6, 0), (0, 0)], 'OURO', (0, 92, 80), (0, 0, 0), 26); s.esf((0, 92, 79.6), 1.8, 'OURO', 12, 8)
    frentao(s, 82, 48, 41, 23, 'CREME', 'OURO', 3, 'CREME', teto=True); s.espelhos(62, 49, m='OURO'); s.banco('COURO', 'OURO', z=22); s.volante(m='OURO', d='DET', z=48); s.rodas('malha', 'JANTE', 'OURO', 'OURO', 'CREME')

@kart('TRONO', 'limusinas reais dos anos 30 com guarda-lamas em onda', corpo='b00c22', det='ffc93c', escuro='3a0610', jante='f0b93a', neon='ffc93c', metalico=.4)
def k_trono(s):
    c = s.casco([(-106, 22, 16, 30, 26, 28, 34, 16, 37, 38), (-88, 32, 10, 40, 26, 38, 40, 24, 45, 47), (-60, 37, 7, 42, 25, 41, 40, 32, 43, 44), (-30, 39, 7, 42, 23, 41, 37, 36, 38.5, 39), (0, 38, 7, 41, 22, 40, 36, 35, 37.5, 38), (28, 32, 7, 35, 23, 33, 37, 26, 40, 42), (60, 24, 8, 27, 24, 25, 37, 18, 40, 42.5), (90, 19, 9, 21, 24, 19.5, 36, 13, 39, 41.5)], r=(4, 7, 5, 6), arco=(4, 14), re=2)
    s.habit(larg=44, borda='DET'); s.fundo('CARB', 70)
    # grelha-templo dourada
    s.placa(redondo([(-16, 8), (16, 8), (16, 40), (0, 48), (-16, 40)], 2), 7, 'DET', (0, 95, 0), (90, 0, 0), 1); s.placa([(-13, 11), (13, 11), (13, 38), (0, 44.4), (-13, 38)], 1.2, 'FENDA', (0, 99, 0), (90, 0, 0), .1); [s.caixa((x, 99.6, 11 + (27 + (6.4 * (1 - abs(x) / 13))) / 2), (1.1, 1.6, 27 + 6.4 * (1 - abs(x) / 13)), .4, 'CROMO', seg=1) for x in np.linspace(-11.4, 11.4, 11)]
    s.coroa((0, 95, 47), 5, 7, 'DET', 5)
    # guarda-lamas em onda, ligados pelo estribo
    for q in (1, -1):
        cam = [(100, 9), (99, 20), (90, 32), (74, 37), (56, 38), (40, 33), (24, 20), (8, 12), (-20, 10), (-36, 14), (-48, 28), (-62, 40), (-80, 41), (-98, 33), (-110, 20), (-113, 12)]; n = len(cam); ys = np.array([p[0] for p in cam], float); zs = np.array([p[1] for p in cam], float); t = np.linspace(0, n - 1, 70); Y = pchip(np.arange(n), ys, t); Z = pchip(np.arange(n), zs, t); VV = []; m_ = 12
        for i, (y, z) in enumerate(zip(Y, Z)):
            w = 13 + 3 * sm(0, 20, abs(y + 6) - 20) - 6 * sm(92, 104, y) - 6 * sm(104, 114, -y); xc = 41.5
            for j in range(m_ + 1): u = j / m_ * 2 - 1; VV.append((q * (xc + u * w), y, z - abs(u) ** 3 * 5 * sm(14, 30, z) - (abs(u) ** 6) * 1.5))
        o = s.malha(VV, [(i * (m_ + 1) + j, i * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j) for i in range(69) for j in range(m_)], None, 60, 'onda', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.8; md.offset = -1; aplicar(o); s.p(o, 'ESC', 60); s.fio([VV[i * (m_ + 1) + m_] for i in range(70)], .95, 'DET'); s.fio([V(VV[i * (m_ + 1) + 6]) + V((0, 0, .3)) for i in range(4, 66)], .55, 'DET')
        s.farol(q * 27, 92, 32, 7.6, 'LED', 'DET', rot=(-90, 0, 0), fundo=9); s.torno([(8, 0), (8.4, -2), (6, -9), (2.4, -13), (0, -14)], 'DET', (q * 27, 92, 32), (-90, 0, 0), 30); s.tubo([(q * 14, 88, 26), (q * 27, 86, 24)], 1.4, 'DET')
        s.farol(q * 41, 101, 28, 3.6, 'LUZ', 'DET', rot=(-80, 0, 0), fundo=5); s.farol(q * 41, -113, 22, 3.6, 'FAROLIN', 'DET', rot=(90, 0, 0), fundo=4)
        for k in range(4): s.tubo([(q * 26, 74 - k * 9, 28), (q * 32, 72 - k * 9, 26), (q * 35, 62 - k * 9, 16 - k * .4)], 2.3, 'DET', res=6, lados=6)   # escapes a sair do capô
        s.tubo([(q * 35, 58, 15), (q * 34, 0, 11), (q * 33, -60, 10), (q * 26, -112, 9)], 2.8, 'DET', res=3); s.saida((q * 26, -114, 9), 3.8, 'DET')
        s.p(cil((q * 44, 34, 27), 13.4, 9, rot=(90, 0, 0), v=30), 'PNEU') if False else None
        [s.junta([(k * 8 + 30, 26), (k * 8 + 33, 35)], 'd' if q > 0 else 'e', .7, 'DET', off=.2) for k in range(6)]; s.junta([(-90, 30), (-40, 30), (26, 30)], 'd' if q > 0 else 'e', .8, 'DET', off=.15); s.junta([(24, 34), (23, 14), (-30, 14), (-34, 35)], 'd' if q > 0 else 'e')
    s.junta([(0, 26), (0, 90)], 'c', .9, 'DET', off=.1); s.lados(lambda q, d: s.coroa((q * 41.6, -6, 20), 0.1, .1) if False else None)
    s.tubo([(-44, 100, 12), (0, 108, 12), (44, 100, 12)], 2, 'DET', res=6); s.tubo([(-40, -112, 14), (0, -118, 14), (40, -112, 14)], 2, 'DET', res=6)
    # trono: espaldar capitonê com talha, remates, dossel de coroa e braços de leão
    P = [(-19, 0), (19, 0), (20, 34), (17, 46), (9, 52), (0, 60), (-9, 52), (-17, 46), (-20, 34)]; s.placa(redondo(P, 3), 5, 'DET', (0, -58, 38), (80 + 14 - 4, 0, 0), 1.6); s.placa(redondo([(x * .82, 3 + z * .84) for x, z in P], 3), 3.4, 'VEL', (0, -55, 38), (90, 0, 0), 1.2)
    for j in range(5):
        for i in range(-2, 3):
            x = i * 6 + (3 if j % 2 else 0); z = 46 + j * 8
            if abs(x) < 13: s.esf((x, -52.9, z), 1.1, 'DET', 10, 6)
    for q in (1, -1): s.torno([(3, 0), (2.2, 6), (3.2, 10), (2.2, 14), (2.4, 38), (3.4, 41), (2, 44), (4, 49), (3, 53), (0, 56)], 'DET', (q * 21, -58, 36), (0, 0, 0), 20); s.tubo([(q * 22, -56, 50), (q * 23, -44, 49), (q * 23, -32, 46)], 2.4, 'DET'); s.esf((q * 23, -31, 46), 3.4, 'DET', 16, 10); s.esf((q * 23, -31, 49), 2.6, 'GEMA', 14, 8)
    s.coroa((0, -58, 98), 9.5, 13, 'DET', 7)
    # capa de veludo com arminho
    o = s.malha([(q_, y, z) for (y, z) in ((-62, 78), (-76, 60), (-92, 50), (-112, 42), (-128, 30)) for q_ in np.linspace(-1, 1, 13) * (18 + (-62 - y) * .34)], [(i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j) for i in range(4) for j in range(12)], None, 60, 'capa', add=False)
    for v in o.data.vertices: v.co.z += 2.0 * math.sin(v.co.x * .42) * sm(62, 100, -v.co.y)
    subsurf(o, 1); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.2; aplicar(o); s.p(o, 'VEL', 60); s.tubo([(x, -128, 30 + 2 * math.sin(x * .42)) for x in np.linspace(-40, 40, 17)], 3.4, 'BRANCO', res=3); [s.caixa((x, -131, 30 + 2 * math.sin(x * .42)), (1, 1.4, 2.6), .3, 'PRETO', seg=1) for x in range(-36, 37, 8)]
    s.parabrisas(18, 46, 12, 60, aro='DET', curva=6); s.banco('VEL', 'DET'); s.volante(m='DET', d='GEMA'); s.rodas('arame', 'JANTE', 'DET', 'VERM', 'BRANCO')

@kart('CHUVEIRO', 'speedsters de banheira dos anos 50', corpo='f6f8fb', det='2b6fd8', escuro='bcd6ee', jante='e8b43a', neon='40e0ff', metalico=.05)
def k_chuveiro(s):
    c = s.casco([(-102, 34, 18, 44, 30, 45, 40, 38, 44, 44.5), (-84, 40, 10, 50, 28, 49, 41, 42, 44, 44), (-56, 43, 7, 52, 26, 50, 40, 43, 42, 42), (-20, 42, 7, 47, 23, 47, 37, 42, 38.5, 38.5), (10, 42, 7, 47, 23, 47, 36, 41, 37.5, 37.5), (40, 43, 7, 51, 23, 49, 37, 36, 37, 38), (66, 42, 8, 51, 24, 48, 36, 28, 35, 37), (92, 30, 13, 39, 24, 36, 32, 20, 32.5, 34)], r=(9, 16, 6, 12), arco=(18, 16), re=7)
    s.cavas(); s.habit(larg=46, comp=78, borda='CROMO', rr=18); s.fundo('CARB', 72); s.flare('f', 'CORPO', 1.8, 8, False, borda='OURO'); s.flare('t', 'CORPO', 1.8, 9, False, borda='OURO')
    # rebordo de banheira (rolo) à volta do habitáculo
    R = [];
    for a in range(0, 360, 10): ca, sa = math.cos(rd(a)), math.sin(rd(a)); x = 26 * math.copysign(abs(ca) ** .6, ca); y = -24 + 43 * math.copysign(abs(sa) ** .6, sa); p, _ = s.proj(x * 1.0, y, 'c'); R.append((x, y, (p.z if p and p.z > 30 else 39) + 1.6))
    s.fio(R, 3.4, 'CORPO', True, 4)
    # pintura bicolor azul e azulejo xadrez na soleira
    s.dl([(-44, 12), (30, 12), (36, 19), (-44, 24)], 'DET', off=.2); s.jl([(-44, 24.6), (36, 19.6)], r=.6, m='OURO', off=.2); [s.dl(ret(-42 + k * 5 + (2.5 if j else 0), 13 + j * 2.5, -39.5 + k * 5 + (2.5 if j else 0), 15.5 + j * 2.5), 'BRANCO', off=.4) for j in range(2) for k in range(14)]
    s.jl([(-96, 33), (-40, 31), (44, 31), (84, 28)], r=.8, m='CROMO', off=.1)
    # frente: ralo como grelha, faróis redondos, torneiras
    p, n = s.proj(0, 21, 'f'); s.torno([(9.6, -1), (9.6, 1.4), (8.4, 2), (0, 1.2)], 'CROMO', p, (-84, 0, 0), 36); [s.p(cil((r * math.cos(k * math.tau / m), p.y + 1.9, 21 + r * math.sin(k * math.tau / m)), .9, 1, rot=(90, 0, 0), v=10), 'FENDA') for r, m in ((3, 6), (6, 12)) for k in range(m)]
    for q in (1, -1):
        p, n = s.proj(q * 33, 26, 'f'); s.farol(p.x, p.y - 1, p.z, 6.6, 'LED', 'CROMO', rot=(-80, 0, -q * 22)); p, n = s.proj(q * 33, 30, 't'); s.farol(p.x, p.y + .5, p.z, 4.4, 'FAROLIN', 'CROMO', rot=(90, 0, 0), fundo=2)
        s.torno([(3, 0), (3.4, 3), (2, 6), (1.6, 8), (0, 8)], 'OURO', (q * 11, 52, 38), (0, 0, 0), 20); [s.tubo([(q * 11 - 5 * math.cos(rd(a)), 52 - 5 * math.sin(rd(a)), 46.4), (q * 11 + 5 * math.cos(rd(a)), 52 + 5 * math.sin(rd(a)), 46.4)], 1.1, 'OURO', res=1) for a in (0, 90)]; s.p(cil((q * 11, 52, 47.6), 2, 1.2, v=16), 'VERM' if q > 0 else 'AZUL')
        for (y, z, u) in ((92, 14, 1), (-100, 14, -1)): s.tubo([(q * 26, y - u * 8, 14), (q * 32, y, 9), (q * 34, y + u * 4, 4)], 3, 'OURO', raios=[1.4, 1, 1.2], res=6); s.esf((q * 34, y + u * 5, 3.4), 3.6, 'OURO', 16, 10)
        s.saida((q * 22, -112, 15), 4, 'OURO')
    s.tubo([(0, 58, 38), (0, 57, 48), (0, 50, 53), (0, 42, 51), (0, 40, 46)], 2.6, 'OURO', res=8, lados=7)
    # espuma, bolhas, pato piloto de capacete no capô
    import random; g = random.Random(3)
    for k in range(30): a = g.uniform(20, 160); s.esf((g.uniform(-19, 19), g.uniform(8, 16) - 0, 37 + g.uniform(-2, 2)), g.uniform(2, 4.4), 'BRANCO', 14, 8)
    for k in range(14): s.esf((g.uniform(-40, 40), g.uniform(-124, -90), g.uniform(48, 84)), g.uniform(1.2, 3.8), 'VIDROC', 14, 8)
    L = V((0, 78, 38)); s.esf(L + V((0, 0, 2)), (8, 10, 6.6), 'PATO', 24, 14); s.tubo([L + V((0, -8, 4)), L + V((0, -13, 9))], 3.2, 'PATO', raios=[1.4, .2]); s.esf(L + V((0, 6, 11)), 6, 'PATO', 24, 14); s.esf(L + V((0, 12.4, 10)), (3.6, 3.4, 1.4), 'BICO', 16, 8); [s.esf(L + V((q * 3.2, 10.6, 12.8)), 1.3, 'PRETO', 12, 8) for q in (1, -1)]; s.esf(L + V((0, 5, 13)), (6.3, 6.4, 5), 'DET', 24, 12); s.toro(L + V((0, 8.4, 13.4)), 5.6, .9, 'BRANCO', (70, 0, 0)); [s.esf(L + V((q * 7.4, -1, 3)), (2, 5.6, 3.6), 'PATO', 14, 8, rot=(0, 0, q * 8)) for q in (1, -1)]
    # chuveiro: varão oval com cortina e cabeça de chuva; asa de toalha
    s.tubo([(18, -72, 40), (19, -78, 70), (16, -76, 92), (8, -62, 99), (0, -52, 99)], 2.2, 'OURO', res=8, lados=7); s.torno([(2, 8), (4, 5), (12, 2), (12.6, 0), (11.6, -.8), (0, -.8)], 'OURO', (0, -50, 92), (-8, 0, 0), 32); [s.fio([(r * math.cos(k * math.tau / 7 + r), -50 + r * math.sin(k * math.tau / 7 + r), 90), (r * math.cos(k * math.tau / 7 + r), -50 + r * math.sin(k * math.tau / 7 + r), 74 - (k % 3) * 4)], .5, 'NEON') for r in (4, 9) for k in range(7)]
    OV = [(30 * math.cos(rd(a)), -78 + 17 * math.sin(rd(a)), 80) for a in range(170, 371, 8)]; s.fio(OV, 1.3, 'OURO'); [s.tubo([(q * 29, -80, 40), (q * 30, -80, 80)], 1.4, 'OURO', res=1) for q in (1, -1)]; VV = []; N = 90
    for i in range(N + 1): a = rd(176 + 188 * i / N); w = 1 + .05 * math.sin(i * .9); [VV.append((30 * w * k_ * math.cos(a), -78 + 17 * w * k_ * math.sin(a), z)) for z, k_ in ((79, 1), (62, 1.02), (46, 1.06))]
    o = s.malha(VV, [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(N) for j in range(2)], None, 60, 'cort', add=False); o.data.materials.append(s.M['BRANCO']); o.data.materials.append(s.M['DET'])
    for k, p in enumerate(o.data.polygons): p.material_index = ((k // 2) // 7) % 2
    s.p(o, None, 60); s.parabrisas(24, 56, 12, 56, aro='CROMO', curva=12); s.espelhos(20, 46, m='CROMO'); s.banco('DET', 'BRANCO', cinto='OURO'); s.volante(m='CROMO', d='DET', y=3); s.rodas('arame', 'JANTE', 'CROMO', 'DET', 'BRANCO')

@kart('BARCO RABELO', 'lanchas italianas de mogno e o barco rabelo do Douro', corpo='7a3a18', det='f2e6c8', escuro='3a1c0c', jante='e0b070', neon='ffb040')
def k_rabelo(s):
    s.M['MOGNO'] = s.cor('mogno', '8a3c14', .1, .12); s.M['CLARO'] = s.cor('madeira_clara', 'd89a54', .05, .2)
    tab = lambda x, y, z: None
    c = s.casco([(-106, 34, 16, 42, 28, 43, 38, 34, 41, 41.5), (-88, 42, 9, 50, 27, 49, 39, 38, 41.5, 42), (-60, 45, 7, 53, 26, 50, 39, 40, 40.5, 41), (-24, 43, 7, 48, 23, 47, 37, 40, 38, 38.5), (10, 42, 7, 47, 22, 46, 37, 38, 38.5, 39), (44, 40, 7, 50, 23, 47, 39, 32, 40.5, 42), (72, 30, 9, 43, 24, 38, 40.5, 24, 42.5, 45), (96, 12, 14, 19, 27, 17, 41, 9, 44, 47), (110, 2, 24, 4, 34, 3.6, 43, 2, 46, 49)], 'MOGNO', r=(5, 9, 1.4, 6), arco=(2, 8), re=1.6)
    s.cavas(); s.habit(larg=42, borda='CROMO'); s.fundo('CARB', 70); s.flare('f', 'MOGNO', 1.8, 7, False, borda='CROMO'); s.flare('t', 'MOGNO', 1.8, 8, False, borda='CROMO')
    # convés em ripas claras com juntas finas, friso cromado, linha de água creme
    for x in np.arange(-33, 34, 4.4): s.dec([(x - 1.9, 26), (x + 1.9, 26), ((x + 1.9) * .62, 88), ((x - 1.9) * .62, 88)], 'c', 'CLARO', off=.2) if abs(x) < 30 else None; s.dec([(x - 1.9, -62), (x + 1.9, -62), (x * .96 + 1.8, -108), (x * .96 - 1.8, -108)], 'c', 'CLARO', off=.2)
    s.jl([(-102, 37), (-40, 36.6), (40, 37.8), (76, 39.6), (106, 42)], r=1.1, m='CROMO', off=.2); s.dl([(-44, 9), (36, 9), (36, 13), (-44, 13)], 'DET', off=.2); s.dl([(80, 14), (100, 22), (106, 28), (100, 27), (80, 20)], 'DET', off=.2); s.jl([(-44, 18), (36, 18)], r=.4, m='ESC'); s.jl([(-44, 27), (40, 28), (90, 33)], r=.35, m='ESC')
    s.tubo([(0, 109, 47), (0, 116, 58), (0, 114, 72), (0, 104, 79), (0, 96, 76), (0, 97, 70), (0, 102, 70)], 3.4, 'MOGNO', raios=[1.3, 1.1, 1, .8, .6, .45, .3], res=8, lados=8); s.tubo([(0, 110.8, 47), (0, 118.6, 58), (0, 116.6, 73)], .9, 'CROMO')
    for q in (1, -1): p, n = s.proj(q * 25, 34, 'f'); s.farol(p.x, p.y + 1, p.z, 5, 'LED', 'CROMO', rot=(-90, 0, -q * 40), fundo=5); s.farol(q * 34, -112, 32, 4, 'FAROLIN', 'CROMO', rot=(90, 0, 0)); s.saida((q * 24, -114, 17), 4.2, 'CROMO'); s.saida((q * 14, -114, 17), 4.2, 'CROMO'); s.tubo([(q * 16, 96, 46), (q * 19, 92, 52), (q * 24, 70, 52), (q * 30, 48, 50), (q * 30, 44, 42)], 1.1, 'CROMO')
    s.letra('RABELO', 't', 0, 32, 8, 'DET', off=.6); s.lados(lambda q, d: s.letra('PORTO', d, -4, 23, 8, 'DET', off=.5))
    # pipas de vinho atrás, vela-aileron
    from lendas56c import barrica
    for q in (1, -1): barrica(s, (q * 14, -84, 50), 10.5, 27, (90, 0, 0), 'CLARO', 'ACO'); barrica(s, (q * 29, -80, 48), 0.1, .1, (90, 0, 0)) if False else None
    barrica(s, (0, -84, 66), 10, 27, (90, 0, 0), 'CLARO', 'ACO'); s.letra
    s.tubo([(0, -60, 40), (0, -62, 118)], 2.4, 'ESC', raios=[1.2, .7], res=1); s.esf((0, -62, 119), 3, 'OURO', 14, 8); s.tubo([(-40, -64, 112), (0, -66, 115), (40, -64, 112)], 1.7, 'ESC', raios=[.6, 1, .6])
    N = 24; VV = []
    for i in range(N + 1):
        for j in range(13): u = i / N * 2 - 1; v = j / 12; VV.append((u * (38 + 4 * v), -64 - 20 * math.sin(math.pi * (.12 + v * .8)) * (1 - .5 * u * u), 112 - v * 40 - (3 * (1 - u * u))))
    o = s.malha(VV, [(i * 13 + j, i * 13 + j + 1, i * 13 + 14 + j, i * 13 + 13 + j) for i in range(N) for j in range(12)], None, 60, 'vela', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .8; aplicar(o); o.data.materials.append(s.M['DET']); o.data.materials.append(s.M['VERM'])
    for p in o.data.polygons: p.material_index = int((p.center.x + 45) // 11.2) % 2
    s.p(o, None, 60); [s.fio([(q * 41, -66, 74), (q * 40, -88, 42)], .5, 'CORDA') for q in (1, -1)]; [s.fio([(q * 38, -64, 111), (q * 30, 46, 48)], .45, 'CORDA') for q in (1, -1)]
    s.toro((44, 0, 0), 0.1, .1, 'BRANCO') if False else None
    s.parabrisas(17, 56, 14, 52, aro='CROMO', curva=15); s.banco('BRANCO', 'VERM'); s.volante(m='CLARO', d='CROMO'); s.rodas('arame', 'JANTE', 'CROMO', 'VERM', 'DET')
