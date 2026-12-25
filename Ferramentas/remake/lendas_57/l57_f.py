from chapa import *
from l57_b import desportivo
from lendas56d import blindagem, pistao, tubeira, cruz
import random
def lagarta(s, x, w, pts, passo=5.4, m='PRETO', dente='ACO'):
    """lagarta: elos ao longo de um contorno fechado (y,z)"""
    P = [V((0, *p)) for p in pts]; L = [(P[(i + 1) % len(P)] - P[i]).length for i in range(len(P))]; T = sum(L); n = int(T / passo)
    for k in range(n):
        d = k * T / n; i = 0
        while d > L[i]: d -= L[i]; i += 1
        a = P[i].lerp(P[(i + 1) % len(P)], d / L[i]); t = (P[(i + 1) % len(P)] - P[i]).normalized(); an = math.degrees(math.atan2(t.z, t.y))
        for q in (1, -1): s.caixa((q * x, a.y, a.z), (w, passo * .8, 2.4), .5, m, rot=(an, 0, 0), seg=1); nrm = V((0, t.z, -t.y)); s.caixa((q * x, a.y + nrm.y * 1.7, a.z + nrm.z * 1.7), (w * .86, 1.6, 1.8), .3, dente, rot=(an, 0, 0), seg=1)
def oval(y0, y1, z0, z1, sobe_f=0, n=8):
    r = (z1 - z0) / 2; zc = (z0 + z1) / 2; return [(y1 + r * math.sin(rd(a)) * 1.0, zc - r * math.cos(rd(a)) + sobe_f * max(0, math.sin(rd(a)))) for a in np.linspace(0, 180, n)] + [(y0 - r * math.sin(rd(a)), zc + r * math.cos(rd(a))) for a in np.linspace(0, 180, n)]

@kart('TRENÓ A JATO', 'Cadillacs de barbatanas de 1959', corpo='c81024', det='f4f6f8', escuro='5a0812', jante='e8b43a', neon='8fe8ff', metalico=.4)
def k_treno(s):
    c = s.casco([(-112, 45, 22, 50, 34, 50, 47, 40, 42, 42), (-88, 46, 17, 51, 32, 50, 48, 40, 43, 43), (-60, 46, 16, 50, 31, 49, 45, 40, 42, 42), (-24, 45, 15, 48, 29, 47, 41, 40, 40, 40), (10, 45, 15, 48, 28, 47, 40, 38, 40.5, 41), (50, 44, 16, 48, 29, 46, 41, 34, 42, 43), (84, 40, 19, 45, 30, 42, 40, 29, 41, 42), (106, 32, 24, 37, 32, 34, 38, 24, 39, 40)], r=(6, 5, 2, 5), arco=(14, 4), re=3)
    s.habit(larg=44, borda='OURO', fundo=20); s.caixa((0, -4, 14), (70, 190, 4), 1.5, 'ESC')
    # flanco branco com friso cromado e barbatanas com farolins-foguete
    s.dl([(-100, 27), (30, 25), (72, 32), (30, 34), (-100, 40)], 'DET', off=.2, aro='CROMO', ra=.7); s.lados(lambda q, d: s.letra('HO HO HO', d, -38, 32.4, 8, 'CORPO', off=.6)); s.jl([(26, 40), (24, 19), (-32, 19), (-35, 42)])
    for q in (1, -1):
        b = s.placa([(-122, 40), (-122, 72), (-114, 74), (-74, 48), (-60, 43)], 5, 'CORPO', (q * 46, 0, 0), (90, 0, 90), 1.6); s.fio([(q * 46, -60, 44), (q * 46, -74, 50), (q * 46, -114, 75.6), (q * 46, -122, 73.6)], 1.0, 'CROMO')
        for z in (54, 62): s.torno([(3.6, -3), (4.2, 0), (3.4, 5), (1.6, 10), (0, 12)], 'FAROLIN', (q * 46, -122, z), (90, 0, 0), 22); s.toro((q * 46, -122.6, z), 4.2, .8, 'CROMO', (90, 0, 0))
        for x in (24, 33.5): p, n = s.proj(q * x, 33, 'f'); s.farol(p.x, p.y + .4, p.z, 4.4, 'LED', 'CROMO', rot=(-90, 0, -q * 12), fundo=3)
        # patins com amortecedores e volutas
        A = [(q * 47, -108, 10), (q * 47, -100, 4.4), (q * 47, 0, 3.6), (q * 47, 84, 4), (q * 47, 112, 9), (q * 47, 126, 23), (q * 47, 119, 36), (q * 47, 108, 34), (q * 47, 110, 27)]; s.tubo(A, 3.2, 'JANTE', raios=[.8, 1.1, 1.1, 1.1, 1.1, 1, .8, .6, .4], res=10, lados=8); s.caixa((q * 47, -8, 1.8), (3, 196, 1.8), .5, 'ACO')
        for y in (-78, -20, 40, 80): s.tubo([(q * 47, y, 5), (q * 41, y + 3, 18)], 2, 'JANTE', res=1); s.tubo([(q * 47, y - 8, 5), (q * 41, y - 1, 18)], 1.2, 'CROMO', res=1); [s.toro((q * (45.8 - k * 1.1), y + .6 + k * .5, 8 + k * 2.2), 3, .6, 'DET', (0, q * -24, 0), 18, 6) for k in range(4)]
    s.grelha([(-18, 26), (18, 26), (18, 34), (-18, 34)], 'f', 6, lam='CROMO', aro='CROMO', ra=1); s.tubo([(-40, 96, 24), (-22, 112, 23), (22, 112, 23), (40, 96, 24)], 2.6, 'CROMO', res=6); [s.torno([(4, -3), (4.4, 0), (2.6, 5), (0, 8)], 'CROMO', (q * 15, 113, 23.4), (-90, 0, 0), 22) for q in (1, -1)]
    # rena-mascote de capô, com nariz aceso
    H = V((0, 86, 43)); s.M['PELO'] = s.cor('pelo', '9a5a2c', 0, .6); s.tubo([H + V((0, -8, -2)), H + V((0, 0, 8)), H + V((0, 7, 16))], 5.4, 'PELO', raios=[1.4, 1, .9], res=6, lados=9); s.esf(H + V((0, 9, 18)), (6.4, 7.6, 6.2), 'PELO', 22, 12); s.esf(H + V((0, 17, 15.6)), (4.4, 6, 4), 'TORT', 18, 10); s.esf(H + V((0, 22.6, 17.4)), 2.5, 'FAROLIN', 16, 10); s.toro(H + V((0, 2, 9)), 6.4, 1.6, 'DET', (-50, 0, 0)); s.esf(H + V((0, 7.4, 5)), 1.8, 'OURO', 12, 8)
    for q in (1, -1):
        s.esf(H + V((q * 4.4, 13.4, 20)), 1.4, 'PRETO', 12, 8); s.esf(H + V((q * 8.4, 5, 20)), (3.6, 1.2, 1.8), 'PELO', 12, 8, rot=(0, q * -20, 0)); s.tubo([H + V((q * 3, 6, 23)), H + V((q * 9, 2, 31)), H + V((q * 10, -4, 40)), H + V((q * 15, -7, 47))], 1.5, 'OURO', raios=[1.3, 1, .8, .2], res=6); [s.tubo([H + V((q * a, b, z)), H + V((q * a2, b2, z2))], 1, 'OURO', raios=[1.1, .2], res=1) for a, b, z, a2, b2, z2 in ((8.6, 2, 31, 15, 6, 36), (9.8, -3, 38.6, 4, -2, 46), (6, 4, 27.4, 3, 11, 31))]
    # reatores, saco e prendas
    for q in (1, -1): s.torno([(6, -30), (9.4, -26), (10.4, -10), (10, 2), (8.4, 7), (7.6, 6), (7, 0), (0, -2)], 'DET', (q * 23, -100, 52), (90, 0, 0), 34, 30); [s.toro((q * 23, -100 + k, 52), 10.5, 1, 'CORPO', (90, 0, 0), 34, 8) for k in (-2, 5, 12)]; s.torno([(7, 0), (4, 6), (0, 7)], 'NEON', (q * 23, -101, 52), (90, 0, 0), 24); s.torno([(5.4, 5), (6.6, 9), (3.6, 18), (0, 28)], 'NEON', (q * 23, -101, 52), (90, 0, 0), 16)
    s.torno([(0, 0), (16, 1), (19, 9), (17, 22), (9, 31), (6, 34), (9, 40), (5, 39), (0, 37)], 'VERM', (0, -84, 43), (0, 0, 0), 26, 50); s.toro((0, -84, 77), 6.6, 1.4, 'OURO'); g = random.Random(2)
    for x, y, t, a, b in ((-25, -72, 11, 'ALF', 'OURO'), (26, -72, 10, 'AZUL', 'DET'), (0, -102, 9, 'OURO', 'CORPO')): z = 43 + t / 2; s.caixa((x, y, z), (t, t, t), .8, a, rot=(0, 0, x)); [s.caixa((x, y, z), ((t + .5) if k else 2, 2 if k else (t + .5), t + .5), .2, b, rot=(0, 0, x), seg=1) for k in (0, 1)]; [s.toro((x + u * 2.2, y, z + t / 2 + 1.6), 1.9, .6, b, (90, 0, u * 40), 16, 6) for u in (1, -1)]
    LZ = [(x, 27 * 0 + y, z) for x, y, z in ()]
    for q in (1, -1):
        W = [s.proj(y, 41, 'd' if q > 0 else 'e')[0] for y in range(-54, 88, 8)]; W = [p + V((q * .6, 0, (k % 2) * -2.2)) for k, p in enumerate(W) if p is not None]; s.fio(W, .7, 'ALF'); [s.esf(p + V((q * .8, 0, -1)), 1.35, ('FAROLIN', 'NEON', 'LUZ', 'CHAMA2')[k % 4], 10, 6) for k, p in enumerate(W)]
    s.dec(ret(-40, 27, 40, 36, 3), 't', 'PRETOB', off=.3, aro='CROMO'); s.letra('NATAL 25', 't', 0, 31.6, 8, 'DET', off=.7)
    s.parabrisas(19, 54, 14, 52, aro='CROMO', curva=10); s.espelhos(15, 45, m='CROMO'); s.banco('BRANCO', 'CORPO', z=23); s.volante(m='BRANCO', d='OURO', z=46)

@kart('TANQUE', 'blindados rápidos de lagartas', corpo='56703a', det='ffc93c', escuro='2e3e22', jante='5a5f66', neon='7fff5a', metalico=.15)
def k_tanque(s):
    c = s.casco([(-104, 30, 20, 32, 28, 31, 42, 28, 44, 44), (-70, 31, 10, 34, 26, 34, 44, 30, 45, 45), (-20, 31, 9, 34, 24, 34, 41, 30, 41, 41), (20, 31, 9, 34, 24, 34, 38, 30, 39, 39), (66, 30, 10, 33, 23, 32, 32, 28, 33, 33), (104, 24, 14, 27, 19, 26, 23, 22, 24, 24)], r=(1.4, 1, .8, 1.4), arco=(3, 0), ang=16, re=1)
    s.habit(larg=42, rr=5, borda='DET'); s.fundo('CARB', 50)
    ov = oval(-80, 74, 3, 33, 6); lagarta(s, 44, 19, ov)
    for q in (1, -1):
        for y, r, z in ((-84, 12, 18), (79, 11, 23)): s.torno([(r, -7), (r, 7), (r * .8, 8), (r * .74, 5), (r * .3, 5), (r * .3, 9), (0, 9.4)], 'JANTE', (q * 44, y, z), (0, 90 * q, 0), 28); [s.p(cil((q * 51, y + r * .55 * math.cos(k * math.tau / 6), z + r * .55 * math.sin(k * math.tau / 6)), 1.8, 1, rot=(0, 90, 0), v=12), 'FENDA') for k in range(6)]
        for k in range(5): y = -56 + k * 27; s.torno([(10.6, -6), (10.6, 6), (9, 7), (8, 4.6), (3.4, 4.6), (3, 8), (0, 8.4)], 'CORPO', (q * 44, y, 15), (0, 90 * q, 0), 28); s.torno([(10.7, 5.6), (9.4, 7.2)], 'PNEU', (q * 44, y, 15), (0, 90 * q, 0), 28); s.toro((q * 51, y, 15), 6, .6, 'DET', (0, 90, 0), 24, 6); s.tubo([(q * 32, y - 8, 24), (q * 38, y, 15)], 2, 'ACO', res=1)
        # saias blindadas com risca e placas reativas
        s.placa([(-100, 32), (-94, 40), (64, 40), (92, 34), (98, 28), (90, 27), (62, 33), (-92, 33)], 23, 'CORPO', (q * 44, 0, 0), (90, 0, 90), 1.2)
        for k in range(6): s.placa(redondo([(-10, -6.4), (9, -6.4), (11, 6.4), (-8, 6.4)], 1), 2.4, 'CORPO' if k % 3 else 'ESC', (q * 56.4, -70 + k * 23, 33), (90, 0, 90), .8); [s.p(cil((q * 57.6, -77 + k * 23 + u, 37), .8, 1, rot=(0, 90, 0), v=6), 'METAL') for u in (0, 14)]
        s.estrela((q * 58, -1, 33), 5, 'DET', (90, 0, 90), 1); s.letra
        s.farol(q * 27, 100, 27, 4.4, 'LED', 'PRETOB', rot=(-90, 0, 0), fundo=5); s.tubo([(q * 21, 98, 22), (q * 21, 107, 27), (q * 33, 107, 27), (q * 33, 98, 22)], .9, 'PRETO', res=3); s.tubo([(q * 21, 98, 32), (q * 21, 107, 27)], .9, 'PRETO', res=1); s.tubo([(q * 33, 98, 32), (q * 33, 107, 27)], .9, 'PRETO', res=1)
        s.toro((q * 17, 105, 17), 3.4, 1.2, 'DET', (90, 0, 0)); s.farol(q * 24, -106, 34, 3.4, 'FAROLIN', 'PRETOB', rot=(90, 0, 0)); s.saida((q * 14, -110, 34), 5, 'ACO', fogo=True)
        # lança-granadas e bidões
        [s.p(cil((q * (33 + k * 4.4), 32 + k * 1, 47), 2.1, 10, rot=(-50, q * 14, 0), v=16), 'PRETO') for k in range(3)]; s.p(cil((q * 40, -92, 49), 7.4, 26, rot=(90, 0, 0), v=24), 'ESC'); [s.toro((q * 40, -92 + u, 49), 7.6, .8, 'DET', (90, 0, 0)) for u in (-8, 8)]
    # camuflagem em manchas angulosas
    g = random.Random(6)
    for k in range(16):
        d = 'c'; a, b = g.uniform(-26, 26), g.choice([g.uniform(28, 94), g.uniform(-100, -66)]); P = [(a + g.uniform(4, 10) * math.cos(t), b + g.uniform(4, 10) * math.sin(t)) for t in np.linspace(0, math.tau, 8)[:-1]]; s.dec(P, d, ('ESC', 'TORT_ESC', 'PRETO')[k % 3], off=.12 + k * .02)
    # torre baixa na frente com canhão triplo-anel, mira e metralhadora de tomate... (canhão de festa)
    t = s.casco([(26, 17, 40, 20, 43, 18, 51, 14, 52, 52), (40, 21, 38, 25, 43, 22, 52, 16, 54, 54), (58, 18, 35, 22, 41, 19, 49, 13, 51, 51), (72, 10, 34, 13, 39, 11.6, 45, 8, 46, 46)], 'CORPO', (1, .8, .8, 1), (2, 0), re=.8, nv=20, corpo=False, ang=16)
    s.p(cil((0, 78, 42.6), 7, 12, rot=(90, 0, 0), v=20), 'ESC'); s.tubo([(0, 74, 42.6), (0, 128, 45)], 3.8, 'CORPO', res=1, lados=10); s.torno([(5.4, 0), (6, 2), (6, 11), (5.2, 13), (3.4, 13), (3.4, 4), (0, 4)], 'DET', (0, 124, 44.8), (-87.4, 0, 0), 26); [s.toro((0, 90 + k * 8, 43.3 + k * .36), 4.4, 1, 'DET' if k % 2 else 'ESC', (-87, 0, 0)) for k in range(4)]
    s.dec(arc(0, 46, 6, 0, 340, 20), 'c', 'ESC', o=t, off=.4, aro='DET'); s.estrela((0, 46, 54.6), 4.6, 'DET', (0, 0, 0), .8); s.caixa((12, 56, 52), (6, 8, 6), 1, 'ESC'); s.caixa((12, 60.4, 52.4), (4.4, 1, 3.6), .3, 'NEON')
    s.tubo([(-30, -96, 44), (-32, -100, 92), (-34, -106, 116)], .6, 'PRETO'); s.placa([(0, 0), (0, 12), (16, 6)], .8, 'DET', (-33.6, -105, 102), (90, 0, -100), .1)
    s.grelha(ret(-20, 26, 20, 40, 2), 't', 6, lam='ACO', aro='ESC'); s.caixa((0, -86, 48), (40, 26, 7), 1.6, 'ESC'); [s.caixa((0, -96 + k * 4, 52), (34, 2, 1.4), .4, 'ACO', seg=1) for k in range(6)]
    s.banco('BANCO', 'DET'); s.volante(d='DET'); s.gaiola(-60, 42, 26, 19, 'ESC')

@kart('BROCA', 'camiões do Dakar e tuneladoras', corpo='ff7a14', det='ff6fb0', escuro='2a1c18', jante='26282e', neon='ff6fb0', metalico=.2)
def k_broca(s):
    c = s.casco([(-106, 38, 18, 44, 30, 43, 42, 36, 45, 45), (-88, 42, 12, 47, 30, 46, 46, 38, 48, 48), (-56, 40, 11, 44, 28, 43, 43, 38, 45, 45), (-20, 40, 11, 43, 26, 42, 39, 38, 40, 40), (14, 40, 11, 43, 26, 42, 39, 37, 40.5, 41), (50, 38, 12, 42, 27, 40, 42, 33, 44, 45), (80, 30, 14, 35, 28, 32, 41, 25, 43, 44)], r=(2, 2, 1.4, 3), arco=(4, 3), ang=22)
    s.habit(larg=42, borda='DET'); s.fundo('CARB', 66)
    # broca gigante com hélice de pás
    s.torno([(27, -4), (28.6, 0), (28.6, 5), (26, 6), (25, 3), (0, 3)], 'ACO', (0, 80, 28), (-90, 0, 0), 40); [s.p(cil((25.6 * math.cos(k * math.tau / 14), 86.4, 28 + 25.6 * math.sin(k * math.tau / 14)), 1.5, 1.6, rot=(90, 0, 0), v=6), 'CROMO') for k in range(14)]
    s.torno([(23, 0), (21, 8), (14, 24), (6.4, 38), (1.6, 46), (0, 47)], 'CROMO', (0, 85, 28), (-90, 0, 0), 40, 50)
    for f in range(3):
        n = 60; VV = []
        for i in range(n + 1):
            t = i / n; a = f * math.tau / 3 + t * 5.6; r = 23 * (1 - t) ** .95 + .6; y = 86 + 45 * t; k = 5.4 * (1 - t) + .8; ca, sa = math.cos(a), math.sin(a); VV += [(r * .8 * ca, y - 2.2 * (1 - t), 28 + r * .8 * sa), ((r + k) * ca, y + .6, 28 + (r + k) * sa), (r * .8 * ca, y + 3.4 * (1 - t) + .4, 28 + r * .8 * sa)]
        s.malha(VV, [(i * 3 + j, i * 3 + (j + 1) % 3, i * 3 + 3 + (j + 1) % 3, i * 3 + 3 + j) for i in range(n) for j in range(3)], 'DET' if f == 0 else 'ACO', 30)
        [s.p(cil((VV[i * 3 + 1][0], VV[i * 3 + 1][1], VV[i * 3 + 1][2]), 1.5, 3.4, rot=(-70, 0, 0), v=6, r2=.4), 'OURO') for i in range(3, 50, 6)]
    # quatro rodas gigantes de lagarta triangular = tração total
    for (y0, z0, R, W, x) in (RF, RT):
        r = R * 1.02; tri = [(y0 - 24, 4), (y0 + 24, 4), (y0 + 27, 8), (y0 + 25, 13), (y0 + 6, 38), (y0 - 6, 38), (y0 - 25, 13), (y0 - 27, 8)]; lagarta(s, 47.5, 15, tri, 4.6)
        for q in (1, -1):
            s.torno([(9, -5), (9, 5), (7.4, 7.6), (6, 5), (2.4, 5), (2.4, 9), (0, 9.4)], 'DET', (q * 47.5, y0, 28), (0, 90 * q, 0), 26); [s.torno([(6.4, -5), (6.4, 5), (4.6, 7.4), (0, 7.4)], 'CORPO', (q * 47.5, y0 + u, 11.6), (0, 90 * q, 0), 22) for u in (-19, 19)]; [s.torno([(4.8, -5), (4.8, 5), (3, 6.6), (0, 6.6)], 'JANTE', (q * 47.5, y0 + u, 9.8), (0, 90 * q, 0), 20) for u in (-6.4, 6.4)]
            s.placa(redondo([(y0 - 20, 11), (y0 + 20, 11), (y0 + 4, 33), (y0 - 4, 33)], 3), 2, 'ESC', (q * 52.6, 0, 0), (90, 0, 90), .6); s.toro((q * 53.8, y0, 26), 3.4, .7, 'NEON', (0, 90, 0)); s.tubo([(q * 30, y0, 26), (q * 40, y0, 28)], 4, 'ACO', res=1, lados=7)
            for u in (-1, 1): s.tubo([(q * 34, y0 + u * 13, 44), (q * 40, y0 + u * 3, 32)], 2, 'DET', res=1); [s.toro((q * (35 + k), y0 + u * (12 - k * 1.6), 42.6 - k * 2), 2.9, .6, 'CROMO', (50 * u, 0, 0), 16, 6) for k in range(5)]
            s.placa([(y0 - 30, 36), (y0 - 20, 44), (y0 + 20, 44), (y0 + 30, 36), (y0 + 28, 34), (y0 + 18, 41.6), (y0 - 18, 41.6), (y0 - 28, 34)], 18, 'CORPO', (q * 47, 0, 0), (90, 0, 90), .8)
    # riscas de obra, faróis em barra, mangueiras, tanques, motor traseiro
    for d in 'de': [s.dec([(-28 + k * 8, 18), (-24 + k * 8, 18), (-20 + k * 8, 24), (-24 + k * 8, 24)], d, 'PRETO', off=.3) for k in range(7)]; s.junta([(-40, 30), (30, 30)], d, .9, 'DET', off=.2)
    s.lados(lambda q, d: s.letra('TUNEL 1', d, -4, 34, 7, 'BRANCO', off=.6)); s.dec([(-24, 48), (24, 48), (20, 74), (-20, 74)], 'c', 'FENDA', off=.25, aro='DET', r=2); [s.junta([(-20 + k * .4, 51 + k * 4), (20 - k * .4, 51 + k * 4)], 'c', 1, 'CARB', off=.6) for k in range(6)]
    s.tubo([(-24, -58, 42), (-24, -60, 72), (-16, -61, 77), (16, -61, 77), (24, -60, 72), (24, -58, 42)], 2.6, 'DET', res=6, lados=7); s.caixa((0, -57, 82), (44, 7, 8), 2, 'PRETOB'); [s.farol(x, -53, 82, 3.6, 'LED', 'CROMO', rot=(-90, 0, 0), fundo=3) for x in (-16, -5.4, 5.4, 16)]; [s.tubo([(q * 22, -61, 70), (q * 24, -96, 46)], 2, 'DET', res=1) for q in (1, -1)]
    s.v8(-84, 48, .9, False, 'DET'); s.torno([(4.4, 0), (4.4, 1.4), (4, 5), (0, 6)], 'CHAMA', (0, -61, 78.4), (0, 0, 0), 18)
    for q in (1, -1):
        s.tubo([(q * 34, -84, 46), (q * 38, -92, 56), (q * 38, -96, 88)], 3, 'CROMO', res=6, lados=7); s.saida((q * 38, -96.4, 92), 3.8, 'CROMO', rot=(4, 0, 0), fogo=True); [s.tubo([(q * (24 + k * 2), 72, 40), (q * (30 + k * 2), 60, 48 + k), (q * (30 + k), 40, 44)], 1.3, ('PRETO', 'DET', 'PRETO')[k], res=6) for k in range(3)]
        p, n = s.proj(q * 34, 34, 't'); s.farol(p.x, p.y + 1, p.z, 4, 'FAROLIN', 'PRETOB', rot=(90, 0, 0))
        s.farol(q * 34, 78, 38, 4.6, 'LED', 'DET', rot=(-90, 0, -q * 10), fundo=6)
    s.grelha(ret(-22, 22, 22, 38, 2), 't', 6, lam='ACO', aro='DET'); s.tubo([(-34, -110, 16), (34, -110, 16)], 2.6, 'DET', res=1)
    s.parabrisas(18, 46, 12, 58, aro='DET'); s.banco('BANCO', 'DET'); s.volante(d='DET')

@kart('MOTA DE NEVE', 'motas superdesportivas com carenagem de pista', corpo='1262e6', det='ff5a1f', escuro='0a1838', jante='d8dde5', neon='9ff3ff', metalico=.45)
def k_motaneve(s):
    c = s.casco([(-106, 14, 34, 19, 40, 17, 48, 9, 52, 53), (-84, 20, 22, 27, 34, 25, 46, 13, 49, 50), (-52, 27, 14, 34, 28, 32, 42, 26, 43, 43.5), (-16, 29, 13, 36, 26, 34, 40, 27, 41, 41.5), (16, 30, 13, 38, 27, 34, 42, 24, 45, 47), (44, 30, 13, 40, 27, 34, 43, 20, 47, 50), (72, 22, 15, 33, 25, 27, 37, 13, 40, 43), (98, 9, 19, 16, 24, 12, 29, 6, 30, 32)], r=(2, 1.6, 1, 2.4), arco=(6, 0), ang=22, re=1.4)
    s.habit(larg=40, comp=62, y=-28, rr=9, borda='DET'); s.caixa((0, -10, 13), (40, 150, 5), 1.6, 'CARB')
    # carenagem: duplo farol zangado, tomada RAM, gráficos em lâmina
    s.df([(5, 25.5), (14, 28), (26, 34), (22, 36), (10, 32), (5, 29)], 'PRETOB', off=.35, aro='DET', ra=.4); s.df([(7, 27), (13, 29), (22, 33.6), (19, 34.2), (9, 30.4)], 'LED', off=.7); s.df([(6, 25), (14, 27.4), (26.6, 33.4), (26.8, 32.2), (14, 26), (6, 24)], 'NEON', off=.8); s.dec([(-4, 25), (4, 25), (3, 29), (-3, 29)], 'f', 'FENDA', aro='DET', ra=.4)
    s.dl([(74, 20), (40, 17), (0, 30), (-30, 40), (0, 38), (44, 32)], 'DET', off=.2); s.dl([(66, 17), (36, 14.4), (-6, 27), (-40, 38), (-2, 31.6), (40, 18)], 'BRANCO', off=.25); s.lados(lambda q, d: s.letra('46', d, 20, 31, 11, 'BRANCO', off=.7) if False else s.letra('ITM R', d, 26, 34.5, 8, 'BRANCO', off=.6))
    s.dl([(30, 18), (46, 17), (42, 25), (28, 26)], 'FENDA', off=.4, r=1.5, aro='DET'); [s.jl([(31 + k * 3.6, 19), (30 + k * 3.6, 25)], r=.6, m='CARB', off=.6) for k in range(4)]; s.df([(8, 40), (15, 42), (13, 66), (7, 74)], 'ESC', 'c', off=.2); s.df([(9, 46), (13, 47), (11.6, 62), (8.4, 66)], 'FENDA', 'c', off=.4, aro='NEON', ra=.35)
    # esquis com suspensão de duplo triângulo
    for q in (1, -1):
        P = [(-4.6, -38), (4.6, -38), (5.4, 20), (3.6, 36), (0, 42), (-3.6, 36), (-5.4, 20)]; o = s.placa(P, 2.2, 'DET', (0, 0, 0), (0, 0, 0), .7); 
        for v in o.data.vertices: v.co.z += .0085 * max(0, v.co.y - 6) ** 2 + .004 * max(0, -20 - v.co.y) ** 2
        o.location = (q * 44, 60, 3); s.caixa((q * 44, 58, 5.4), (3, 50, 3.6), 1, 'CARB'); s.tubo([(q * 44, 92, 15), (q * 44, 100, 22), (q * 44, 90, 25), (q * 44, 74, 8)], 1.2, 'ACO', res=6)
        s.tubo([(q * 44, 60, 6), (q * 43, 57, 22)], 2.6, 'ACO', res=1, lados=6)
        for z0, z1 in ((14, 11), (28, 20)): s.tubo([(q * 26, 44, z0), (q * 43, 57, z1)], 1.6, 'CROMO', res=1); s.tubo([(q * 24, 70, z0), (q * 43, 57, z1)], 1.6, 'CROMO', res=1)
        a, b = V((q * 28, 56, 38)), V((q * 41, 57, 14)); s.tubo([a, b], 1.8, 'ACO', res=1); [s.toro(a.lerp(b, .12 + k * .1), 3.3, .75, 'DET', (0, q * -28, 0), 18, 6) for k in range(8)]
        # flutuadores laterais traseiros + estribos
        s.casco  # (estribo)
        s.placa(redondo([(-74, 0), (30, 0), (38, 9), (24, 6), (-70, 5)], 1.5), 15, 'CORPO', (q * 42, 0, 9), (90, 0, 90), 1.4); s.fio([(q * 49.7, -74, 10), (q * 49.7, 30, 10), (q * 49.7, 38, 18)], .7, 'NEON'); [s.caixa((q * 42, -60 + k * 8, 14.6), (12, 2.4, 1), .4, 'PRETO', seg=1) for k in range(10)]
        s.saida((q * 11, -110, 43), 3.6, 'COBRE', fogo=True)
    lagarta(s, 14, 27, oval(-92, -10, 2, 24, 5), 5.6); [s.torno([(7, -13), (7, 13), (0, 13)], 'JANTE', (0, y, 13), (0, 90, 0), 22) for y in (-90, -64, -38, -12)]; [s.caixa((q * 29, -52, 13), (2.4, 92, 6), 1, 'DET') for q in (1, -1)]
    s.dec([(-14, 42), (14, 42), (10, 47), (-10, 47)], 't', 'FAROLIN', off=.5, r=1); s.asa(-104, 66, 58, 15, 'CARB', 'DET', 12, (-98, 50), None, 12); s.placa([(-122, 22), (-104, 34), (-100, 30), (-118, 16)], 26, 'PRETO', (0, 0, 0), (90, 0, 90), .8)
    # bolha de mota alta e guiador
    n = 14; VV = []
    for i in range(9):
        t = i / 8
        for k in range(n + 1): u = k / n * 2 - 1; w = 19 * (1 - .45 * t); VV.append((u * w, 40 - 17 * t - 9 * u * u + 0, 47 + 20 * t ** .8 - 4 * u * u))
    o = s.malha(VV, [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(8) for k in range(n)], None, 60, 'bolha', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .7; aplicar(o); s.p(o, 'VIDROC', 60); s.fio(VV[8 * (n + 1):], .7, 'PRETOB'); [s.fio([VV[i * (n + 1) + k] for i in range(9)], .7, 'PRETOB') for k in (0, n)]
    s.tubo([(-16, 0, 46), (-9, 6, 45), (9, 6, 45), (16, 0, 46)], 1.7, 'ACO', res=4); [s.p(cil((q * 18.6, -2, 46.2), 2.2, 8, rot=(0, 90, q * -22), v=14), 'DET') for q in (1, -1)]; s.espelhos(30, 34, alt=16); s.banco('BANCO', 'DET')
    g = random.Random(4); [s.esf((g.uniform(-26, 26), g.uniform(-128, -112), g.uniform(3, 16)), g.uniform(1.4, 4), 'BRANCO', 10, 7) for _ in range(16)]
