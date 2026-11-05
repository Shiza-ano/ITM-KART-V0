# Carros especiais do ITM Kart, montados por cima do chassis do kart clássico (as rodas e a física são as dele).
#   0 = "Furia" (superdesportivo genérico, sem marcas)   1 = "Tacho" (carro-panela com caldo verde)
# Unidades: centímetros no espaço do modelo do kart clássico (x direita, y cima, z frente), como em ITMKarts.AplicarSkin.
# Gera Assets/ITM_Jogo/Scripts/ITMKartsEspeciaisDados.cs e um JSON para a pré-visualização.
import math, json, os, sys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

# ------------------------------------------------------------------ materiais: cor, liso, metal, emissão, intensidade, textura
MATS = {
    'k_pneu': ('#141416', 0.25, 0.0, None, 0, None),
    'f_tinta': ('#ff8a12', 0.86, 0.35, None, 0, None), 'f_preto': ('#15161b', 0.55, 0.2, None, 0, None),
    'f_carbono': ('#22252c', 0.75, 0.4, None, 0, None), 'f_vidro': ('#152033', 0.95, 0.4, None, 0, None),
    'f_interior': ('#1c1c22', 0.25, 0.0, None, 0, None), 'f_banco': ('#2a2d38', 0.35, 0.0, None, 0, None),
    'f_costura': ('#ff9f1c', 0.4, 0.0, None, 0, None), 'f_farol': ('#ffffff', 0.9, 0.0, '#fff6dd', 2.2, None),
    'f_farolin': ('#ff2a2a', 0.9, 0.0, '#ff1a1a', 2.6, None), 'f_cromado': ('#d8dde5', 0.95, 1.0, None, 0, None),
    'f_jante': ('#2b2e36', 0.8, 0.8, None, 0, None), 'f_travao': ('#ffd23f', 0.6, 0.1, None, 0, None),
    'f_coroa': ('#ffffff', 0.6, 0.0, None, 0, 'coroa'), 'f_logo': ('#ffffff', 0.6, 0.0, None, 0, 'logo'),
    'f_risca': ('#12164a', 0.8, 0.3, None, 0, None),
    't_inox': ('#dfe3ea', 0.85, 0.75, None, 0, None), 't_inox_escuro': ('#9aa1ab', 0.8, 0.7, None, 0, None),
    't_baquelite': ('#1b1b1f', 0.55, 0.0, None, 0, None), 't_caldo': ('#5f8a24', 0.75, 0.0, None, 0, None),
    't_couve': ('#2f6b1a', 0.5, 0.0, None, 0, None), 't_chourico': ('#9e2a1f', 0.6, 0.0, None, 0, None),
    't_batata': ('#f2dfae', 0.3, 0.0, None, 0, None), 't_madeira': ('#c58b4d', 0.35, 0.0, None, 0, None),
    't_madeira_escura': ('#8a5a2b', 0.35, 0.0, None, 0, None), 't_vapor': ('#ffffff', 0.2, 0.0, '#ffffff', 0.35, None),
    't_coroa': ('#ffffff', 0.6, 0.0, None, 0, 'coroa'), 't_cromado': ('#d8dde5', 0.95, 1.0, None, 0, None),
    't_azul': ('#2b2f8f', 0.7, 0.2, None, 0, None),
}

class Carro:
    def __init__(s, nome):
        s.nome = nome; s.malhas = {}; s.prims = []; s.g = 0
    def novo_grupo(s):
        s.g += 1; return s.g
    def tri(s, mat, a, b, c, grp=None):
        if grp is None: grp = s.novo_grupo()
        m = s.malhas.setdefault(mat, dict(idx={}, V=[], N=[], T=[]))
        n = cross(sub(b, a), sub(c, a))
        if dot(n, n) < 1e-10: return
        for p in (a, b, c):
            k = (round(p[0], 2), round(p[1], 2), round(p[2], 2), grp)
            i = m['idx'].get(k)
            if i is None:
                i = len(m['V']); m['idx'][k] = i; m['V'].append(p); m['N'].append([0.0, 0.0, 0.0])
            m['N'][i][0] += n[0]; m['N'][i][1] += n[1]; m['N'][i][2] += n[2]
            m['T'].append(i)
    def quad(s, mat, a, b, c, d, fora=None, grp=None):
        # a-b-c-d em volta; 'fora' = direção para onde a face aponta (Unity: cross(b-a,c-a) para fora)
        if grp is None: grp = s.novo_grupo()
        nrm = cross(sub(b, a), sub(c, a))
        if dot(nrm, nrm) < 1e-10: nrm = cross(sub(c, a), sub(d, a))
        if fora is not None and dot(nrm, fora) < 0: a, b, c, d = a, d, c, b
        s.tri(mat, a, b, c, grp); s.tri(mat, a, c, d, grp)
    def lugar(s, dy=0, dz=0, escala=1.0, pose='', absoluto=False):
        # onde se senta o piloto (cm); o C# lê o marcador ITM_Lugar.
        # relativo: (sobe, frente) em relação ao lugar do kart clássico; absoluto (ITM_LugarA): (y do fundo, z do centro) da personagem
        s.prim('Cube', 'k_pneu', (0, dy, dz), (0, 0, 0), (escala, escala, escala), ('ITM_LugarA' if absoluto else 'ITM_Lugar') + ('_' + pose if pose else ''))
    def prim(s, tipo, mat, pos, rot=(0, 0, 0), esc=(1, 1, 1), nome=''):
        s.prims.append(dict(tipo=tipo, mat=mat, pos=list(pos), rot=list(rot), esc=list(esc), nome=nome))
    def normais(s):
        for m in s.malhas.values():
            out = []
            for n in m['N']:
                l = math.sqrt(dot(n, n)) or 1
                out.append((n[0] / l, n[1] / l, n[2] / l))
            m['N'] = out

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def interp(keys, z):
    # keys: lista (z, valores...) ordenada por z decrescente; interpolação suave
    for i in range(len(keys) - 1):
        z0, z1 = keys[i][0], keys[i + 1][0]
        if z0 >= z >= z1:
            t = smooth((z0 - z) / (z0 - z1)) if z0 != z1 else 0
            return [lerp(a, b, t) for a, b in zip(keys[i][1:], keys[i + 1][1:])]
    return list(keys[0][1:] if z > keys[0][0] else keys[-1][1:])

def barra(c, mat, p0, p1, esp, prof=None, nome='Barra', tipo='Cube'):
    # peça (cubo ou cápsula) esticada entre dois pontos; o eixo Y local segue p0->p1
    d = sub(p1, p0); L = math.sqrt(dot(d, d)); d = mul(d, 1 / L)
    a = math.degrees(math.acos(max(-1, min(1, d[1])))); b = math.degrees(math.atan2(d[0], d[2]))
    meio = mul(add(p0, p1), 0.5)
    c.prim(tipo, mat, meio, (a, b, 0), (esp, L if tipo == 'Cube' else L / 2, prof or esp), nome)

def jantes(c, mat_j, mat_c, mat_t):
    # jantes de 5 raios presas às rodas (o C# pendura-as na roda mais próxima para rodarem com ela)
    for zc, r, xc, xo in RODAS:
        yc = r - 0.4
        for s in (1, -1):
            # pneu próprio (o C# esconde as rodas do kart e roda estes): fica sempre certo nas cavas das rodas
            c.prim('Cylinder', 'k_pneu', (s * xc, yc, zc), (0, 0, 90), (r * 2, xo - xc, r * 2), 'Pneu')
            x = s * (xo + 0.4)
            c.prim('Cylinder', mat_j, (x, yc, zc), (0, 0, 90), (r * 1.25, 0.5, r * 1.25), 'Jante')
            c.prim('Cylinder', mat_c, (x + s * 0.6, yc, zc), (0, 0, 90), (r * 0.3, 0.5, r * 0.3), 'JanteCentro')
            for k in range(5):
                ang = math.radians(k * 72 + 18)
                c.prim('Cube', mat_c, (x + s * 0.5, yc + math.cos(ang) * r * 0.36, zc + math.sin(ang) * r * 0.36), (k * 72 + 18, 0, 0), (0.9, r * 0.62, r * 0.16), 'JanteRaio')
            if mat_t:
                c.prim('Cube', mat_t, (x - s * 0.6, yc + r * 0.35, zc - r * 0.25), (35, 0, 0), (1.6, r * 0.5, r * 0.25), 'JanteTravao')

# ================================================================== 0. FÚRIA (superdesportivo)
RODAS = [(58.6, 13.75, 40.4, 51.2), (-68.1, 16.3, 40.35, 54.1)]  # z centro, raio, x centro, x exterior

def furia():
    c = Carro('Furia')
    # secções: z, yb (fundo), wb, yl (saia), wl, ys (linha de cintura), ws, yt (topo lateral), wt, yc (topo ao centro)
    K = [
        (103, 13, 34, 15, 40, 19, 41, 21, 34, 21),
        (99, 9, 46, 13, 51, 22, 52, 25, 42, 26),
        (88, 8, 52, 14, 56, 29, 56, 32, 45, 34),
        (64, 8, 53, 15, 57, 36, 57, 40, 44, 43),
        (40, 8, 53, 16, 57, 41, 57, 45, 43, 47),
        (31, 8, 53, 16, 57, 43, 57, 47, 43, 48),
        (-52, 8, 54, 16, 58, 46, 58, 51, 42, 52),
        (-74, 8, 55, 16, 59.5, 45, 59, 50, 45, 52),
        (-96, 9, 54, 17, 57, 44, 56, 47, 46, 48),
        (-105, 14, 48, 20, 52, 42, 52, 44, 44, 44),
    ]
    COCKPIT = (27, -52)       # abertura do habitáculo (z)
    zs = []
    z = 103.0
    while z > -105: zs.append(z); z -= 2.5
    zs.append(-105)
    def arco(z):
        # fundo sobe nas cavas das rodas (recorte redondo)
        y = None
        for zc, r, xc, xo in RODAS:
            R = r + 4.5
            if abs(z - zc) < R:
                h = r + math.sqrt(R * R - (z - zc) ** 2) - 1.5
                y = h if y is None else max(y, h)
        return y
    def anel(z):
        yb, wb, yl, wl, ys, ws, yt, wt, yc = interp(K, z)
        a = arco(z)
        if a is not None:
            yb = max(yb, a); yl = max(yl, min(a + 3, ys - 4))
        dentro = COCKPIT[1] < z < COCKPIT[0]
        if dentro:
            yc = 30
            wt = 41
        pts = [(0, yb), (wb, yb), (wl, yl), (ws, ys), (wt, yt), (0, yc)]
        return pts, dentro
    # material de cada faixa do anel (0 fundo, 1 saia, 2 lado, 3 ombro, 4 topo)
    def mat_faixa(i, dentro, z):
        if i == 0: return 'f_preto'
        if i == 1: return 'f_preto'
        if i == 4 and dentro: return 'f_interior'
        return 'f_tinta'
    aneis = [anel(z) for z in zs]
    grupos = {}
    for k in range(len(zs) - 1):
        (pa, da), (pb, db) = aneis[k], aneis[k + 1]
        za, zb = zs[k], zs[k + 1]
        dentro = da and db
        for lado in (1, -1):
            for i in range(5):
                a0 = (lado * pa[i][0], pa[i][1], za); a1 = (lado * pa[i + 1][0], pa[i + 1][1], za)
                b0 = (lado * pb[i][0], pb[i][1], zb); b1 = (lado * pb[i + 1][0], pb[i + 1][1], zb)
                ctr = (0, 30, (za + zb) / 2)
                fora = sub(mul(add(a0, a1), 0.5), ctr)
                if i == 4: fora = (lado * 0.2, 1, 0) if not (da or db) else (-lado * 1, 0.6, 0)
                if i == 0: fora = (0, -1, 0)
                gk = (lado, i, da or db)
                if gk not in grupos: grupos[gk] = c.novo_grupo()
                c.quad(mat_faixa(i, da or db, za), a0, a1, b1, b0, fora, grupos[gk])
    # tampas da frente e de trás
    for k, sinal in ((0, 1), (len(zs) - 1, -1)):
        p, _ = aneis[k]; z = zs[k]; gtampa = c.novo_grupo()
        ring = [(x, y) for x, y in p] + [(-x, y) for x, y in reversed(p[1:-1])]
        cx = 0; cy = sum(y for _, y in ring) / len(ring)
        for i in range(len(ring)):
            x0, y0 = ring[i]; x1, y1 = ring[(i + 1) % len(ring)]
            c.tri('f_preto' if sinal < 0 else 'f_tinta', (cx, cy, z), (x0, y0, z), (x1, y1, z)) if False else None
            a, b, d = (cx, cy, z), (x0, y0, z), (x1, y1, z)
            n = cross(sub(b, a), sub(d, a))
            if n[2] * sinal < 0: b, d = d, b
            c.tri('f_tinta' if sinal > 0 else 'f_preto', a, b, d, gtampa)
    # paredes do habitáculo (frente = painel, trás = antepara)
    for zc, sinal in ((COCKPIT[0], -1), (COCKPIT[1], 1)):
        p, _ = anel(zc + sinal * 3)
        yt = p[4][1]; wt = p[4][0]
        a, b, cc, d = (-wt, 30, zc), (wt, 30, zc), (wt, yt, zc), (-wt, yt, zc)
        c.quad('f_interior', a, b, cc, d, (0, 0, sinal))
    # para-brisas (vidro escuro, inclinado) e moldura
    W = [(31, 47.5, 43), (24, 58, 40), (16, 67, 34)]
    for i in range(2):
        (z0, y0, w0), (z1, y1, w1) = W[i], W[i + 1]
        c.quad('f_vidro', (-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1), (0, 0.6, 1))
        c.quad('f_vidro', (-w0, y0, z0 - 0.6), (w0, y0, z0 - 0.6), (w1, y1, z1 - 0.6), (-w1, y1, z1 - 0.6), (0, -0.6, -1))
    c.prim('Capsule', 'f_preto', (0, 67.5, 16), (0, 0, 90), (2.2, 35, 2.2), 'Moldura')
    for s in (1, -1):
        barra(c, 'f_preto', (s * 43.5, 47.5, 31), (s * 34.5, 67.5, 16), 2.2, nome='Pilar')
    # volante, coluna e banco
    c.prim('Cylinder', 'f_carbono', (0, 55, 18), (60, 0, 0), (21, 1.2, 21), 'Volante')
    c.prim('Cylinder', 'f_interior', (0, 55.5, 18.6), (60, 0, 0), (14, 1.4, 14), 'VolanteMiolo')
    c.prim('Cylinder', 'f_costura', (0, 63.6, 13.7), (60, 0, 0), (2.4, 1.3, 1.2), 'VolanteMarca')
    c.prim('Cylinder', 'f_preto', (0, 50, 26), (60, 0, 0), (4, 8, 4), 'Coluna')
    c.prim('Cube', 'f_carbono', (0, 49, 29), (-12, 0, 0), (84, 6, 8), 'Tablier')
    c.prim('Cube', 'f_banco', (0, 52, -46), (-12, 0, 0), (40, 40, 9), 'BancoCostas')
    c.prim('Cube', 'f_costura', (0, 52, -41.2), (-12, 0, 0), (4, 36, 1), 'BancoRisca')
    for s in (1, -1):
        c.prim('Cube', 'f_banco', (s * 20, 46, -42), (-12, s * -18, 0), (8, 28, 12), 'BancoAbas')
    # bossas atrás dos bancos (estilo speedster) com grelhas
    c.prim('Capsule', 'f_tinta', (0, 53, -76), (90, 0, 0), (30, 26, 18), 'Bossa')
    for s in (1, -1):
        for i in range(5):
            c.prim('Cube', 'f_preto', (s * 33, 51.4, -62 - i * 7), (0, 0, s * -4), (16, 1.2, 3.2), 'Grelha')
    # entradas de ar laterais, saias, frente e traseira
    for s in (1, -1):
        c.prim('Cube', 'f_preto', (s * 57.6, 30, -33), (0, s * 6, 0), (3, 13, 24), 'EntradaAr')
        c.prim('Cube', 'f_tinta', (s * 58.5, 38, -33), (0, s * 6, 0), (2, 3, 30), 'EntradaArLabio')
        c.prim('Cube', 'f_preto', (s * 57.5, 13.5, -4), (0, 0, 0), (4, 4, 78), 'Saia')
        # faróis em seta + linha de luz
        c.prim('Cube', 'f_vidro', (s * 39, 29.6, 89), (-20, s * 16, s * 5), (24, 2.6, 10), 'FarolCaixa')
        c.prim('Cube', 'f_farol', (s * 40, 30.6, 89.6), (-20, s * 16, s * 5), (17, 1.4, 7.5), 'Farol')
        barra(c, 'f_farol', (s * 28, 27.6, 94.5), (s * 50, 26.2, 87.5), 1.3, 2, 'LuzDia')
        barra(c, 'f_farol', (s * 44, 27, 91.2), (s * 49, 31.5, 86.5), 1.3, 2, 'LuzDia')
        # entradas da frente
        c.prim('Cube', 'f_preto', (s * 33, 14, 99), (0, s * 12, 0), (24, 8, 6), 'TomadaFrente')
        # retrovisores
        c.prim('Cube', 'f_preto', (s * 52, 50, 24), (0, 0, s * 20), (10, 2, 3), 'EspelhoBraco')
        c.prim('Sphere', 'f_tinta', (s * 59, 53, 24), (0, s * 10, 0), (11, 6, 7), 'Espelho')
        # farolins (risca vermelha) e escapes
        c.prim('Cube', 'f_farolin', (s * 30, 41, -105.3), (0, 0, 0), (34, 2.6, 1.5), 'Farolim')
        c.prim('Cube', 'f_farolin', (s * 50, 39, -101), (0, s * -40, 0), (10, 2.6, 1.5), 'FarolimCanto')
        c.prim('Cylinder', 'f_cromado', (s * 9, 23, -105), (90, 0, 0), (8, 3, 8), 'Escape')
        c.prim('Cylinder', 'f_preto', (s * 9, 23, -107.2), (90, 0, 0), (5.5, 1, 5.5), 'EscapeFuro')
        # aileron: apoios e placas
        c.prim('Cube', 'f_carbono', (s * 26, 59, -97), (-10, 0, 0), (3, 16, 8), 'ApoioAileron')
        c.prim('Cube', 'f_carbono', (s * 53, 67, -98), (0, 0, 0), (2, 12, 22), 'PlacaAileron')
        # risca azul ITM no capô (dupla)
        c.prim('Cube', 'f_risca', (s * 7, 0, 0), (0, 0, 0), (0, 0, 0), '_')
    c.prims = [p for p in c.prims if p['nome'] != '_']
    c.prim('Cube', 'f_preto', (0, 8, 99), (0, 0, 0), (96, 2.5, 12), 'Splitter')
    c.prim('Cube', 'f_preto', (0, 17, 102), (0, 0, 0), (34, 6, 4), 'GrelhaFrente')
    c.prim('Cube', 'f_preto', (0, 26, -105.6), (0, 0, 0), (88, 12, 2), 'GrelhaTras')
    c.prim('Cube', 'f_carbono', (0, 9.5, -99), (-12, 0, 0), (92, 1.5, 14), 'Difusor')
    for i in range(6):
        c.prim('Cube', 'f_carbono', (-35 + i * 14, 12.5, -100), (0, 0, 0), (1.5, 6, 11), 'DifusorAleta')
    c.prim('Cube', 'f_carbono', (0, 69, -99), (-8, 0, 0), (108, 2.5, 20), 'Aileron')
    c.prim('Cube', 'f_tinta', (0, 70.6, -92), (-8, 0, 0), (104, 1, 4), 'AileronBorda')
    # coroa no capô e logotipo ITM nas portas
    c.prim('Quad', 'f_coroa', (0, 44.4, 64), (90 - 12, 0, 0), (34, 34, 1), 'Coroa')
    jantes(c, 'f_jante', 'f_cromado', 'f_travao')
    for s in (1, -1):
        c.prim('Quad', 'f_logo', (s * 58.3, 31, -8), (0, -s * 90, 0), (26, 13, 1), 'Logo')
    return c

# ================================================================== 1. TACHO (panela com caldo verde)
def lathe(c, mat, perfil, cx, cz, kz, seg=40, fora=1):
    # perfil: lista (r, y) de baixo para cima; kz = achatamento em z (oval)
    grp = c.novo_grupo()
    for j in range(len(perfil) - 1):
        (r0, y0), (r1, y1) = perfil[j], perfil[j + 1]
        for i in range(seg):
            t0 = 2 * math.pi * i / seg; t1 = 2 * math.pi * (i + 1) / seg
            P = lambda r, y, t: (cx + r * math.cos(t), y, cz + r * math.sin(t) * kz)
            a, b, cc, d = P(r0, y0, t0), P(r0, y0, t1), P(r1, y1, t1), P(r1, y1, t0)
            tm = (t0 + t1) / 2
            rad = (math.cos(tm), 0, math.sin(tm) * kz)
            # normal do perfil (para fora se fora=1)
            dr, dy = r1 - r0, y1 - y0
            n2 = (dy, -dr)  # perpendicular no plano (r,y) para "fora"
            nrm = (rad[0] * n2[0], n2[1], rad[2] * n2[0])
            c.quad(mat, a, b, cc, d, mul(nrm, fora), grp)

def tacho():
    c = Carro('Tacho')
    CX, CZ, KZ = 0.0, -4.0, 0.92
    R = 50.0
    # parede exterior + boca + parede interior
    lathe(c, 't_inox', [(R - 6, 6), (R - 1, 8.5), (R, 13), (R, 54)], CX, CZ, KZ)
    lathe(c, 't_inox_escuro', [(R, 54), (R + 3.5, 57), (R + 3.5, 60)], CX, CZ, KZ)
    lathe(c, 't_inox', [(R + 3.5, 60), (R - 1.5, 60.5)], CX, CZ, KZ)
    lathe(c, 't_inox_escuro', [(R - 1.5, 60.5), (R - 1.5, 36)], CX, CZ, KZ)
    # fundo exterior (disco)
    seg = 40
    gf, gs = c.novo_grupo(), c.novo_grupo()
    for i in range(seg):
        t0 = 2 * math.pi * i / seg; t1 = 2 * math.pi * (i + 1) / seg
        P = lambda r, t, y: (CX + r * math.cos(t), y, CZ + r * math.sin(t) * KZ)
        c.quad('t_inox_escuro', (CX, 6, CZ), (CX, 6, CZ), P(R - 6, t1, 6), P(R - 6, t0, 6), (0, -1, 0), gf)
        # caldo verde (superfície da sopa)
        c.quad('t_caldo', (CX, 40, CZ), (CX, 40, CZ), P(R - 1.5, t1, 40), P(R - 1.5, t0, 40), (0, 1, 0), gs)
    # couve e rodelas de chouriço a boiar
    import random
    random.seed(4)
    for i in range(26):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(8, R - 8)
        x, z = CX + r * math.cos(a), CZ + r * math.sin(a) * KZ
        if -48 < z < 12 and abs(x) < 24: continue   # onde está o piloto
        if i % 3 == 0:
            c.prim('Cylinder', 't_chourico', (x, 40.6, z), (0, random.uniform(0, 90), 0), (7, 0.8, 7), 'Chourico')
        else:
            c.prim('Sphere', 't_couve', (x, 40.4, z), (0, random.uniform(0, 180), 0), (random.uniform(7, 11), 1.6, random.uniform(3, 5)), 'Couve')
    for i, (x, z) in enumerate(((-28, 26), (30, 24), (-32, -30), (34, -26))):
        c.prim('Sphere', 't_batata', (x, 40.8, z), (0, 0, 0), (5, 2.5, 5), 'Batata')
    lathe(c, 't_inox_escuro', [(R + 0.3, 16), (R + 0.3, 19)], CX, CZ, KZ)
    # pegas laterais (baquelite)
    for s in (1, -1):
        c.prim('Cube', 't_baquelite', (s * 55, 50, CZ), (0, 0, 0), (8, 5, 30), 'PegaBase')
        c.prim('Capsule', 't_baquelite', (s * 62, 50, CZ), (90, 0, 0), (7, 15, 7), 'Pega')
        c.prim('Cube', 't_baquelite', (s * 58.5, 50, CZ + 12), (0, 0, 0), (8, 5, 5), 'PegaLigacaoF')
        c.prim('Cube', 't_baquelite', (s * 58.5, 50, CZ - 12), (0, 0, 0), (8, 5, 5), 'PegaLigacaoT')
        for dz in (-12, 12):
            c.prim('Sphere', 't_cromado', (s * (R + 0.4), 50, CZ + dz * KZ), (0, 0, 0), (2.4, 2.4, 2.4), 'Rebite')
        # coroa ITM de cada lado da panela
        c.prim('Quad', 't_coroa', (s * (R + 0.6), 32, CZ + 8), (0, -s * 90, 0), (24, 24, 1), 'Coroa')
        # colheres de pau a segurar a tampa (aileron)
        c.prim('Cylinder', 't_madeira', (s * 30, 64, -55), (-20, 0, 0), (3, 16, 3), 'ColherCabo')
        c.prim('Sphere', 't_madeira', (s * 30, 49, -50), (-20, 0, 0), (9, 12, 3.5), 'ColherConcha')
    # tampa = aileron
    lathe(c, 't_inox', [(0.01, 79), (16, 78.4), (30, 77), (36, 75.5), (37.5, 74)], 0, -62, 0.62, fora=-1)
    lathe(c, 't_inox_escuro', [(37.5, 74), (36, 73.2), (0.01, 73.2)], 0, -62, 0.62, fora=-1)
    c.prim('Sphere', 't_baquelite', (0, 81, -62), (0, 0, 0), (12, 6, 9), 'TampaPega')
    c.prim('Cylinder', 't_baquelite', (0, 79.5, -62), (0, 0, 0), (5, 1.5, 5), 'TampaPegaBase')
    # rolo da massa como para-choques da frente
    c.prim('Cylinder', 't_madeira', (0, 15, 80), (0, 0, 90), (10, 34, 10), 'Rolo')
    for s in (1, -1):
        c.prim('Cylinder', 't_madeira_escura', (s * 39, 15, 80), (0, 0, 90), (5, 5, 5), 'RoloPega')
        barra(c, 't_baquelite', (s * 20, 12, 36), (s * 24, 15, 78), 3, nome='RoloSuporte')
    # concha (colher grande) espetada como antena com bandeira azul
    c.prim('Cylinder', 't_cromado', (34, 72, -26), (0, 0, -16), (2.2, 22, 2.2), 'ConchaCabo')
    c.prim('Sphere', 't_cromado', (40.5, 49, -26), (0, 0, 0), (12, 7, 12), 'Concha')
    c.prim('Cube', 't_azul', (21, 88, -26), (0, 0, -16), (24, 14, 1), 'Bandeira')
    # vapor a sair da sopa
    for i, (x, y, z, k) in enumerate(((-30, 56, 18, 9), (-36, 66, 22, 7), (-31, 75, 18, 5), (33, 54, 12, 8), (38, 63, 16, 6))):
        c.prim('Sphere', 't_vapor', (x, y, z), (0, 0, 0), (k, k * 0.8, k), 'Vapor')
    # volante
    c.prim('Cylinder', 't_baquelite', (0, 55, 18), (60, 0, 0), (21, 1.2, 21), 'Volante')
    c.prim('Cylinder', 't_inox_escuro', (0, 55.5, 18.6), (60, 0, 0), (12, 1.4, 12), 'VolanteMiolo')
    c.prim('Cylinder', 't_baquelite', (0, 47, 28), (60, 0, 0), (4, 10, 4), 'Coluna')
    jantes(c, 't_inox_escuro', 't_cromado', None)
    return c

# ------------------------------------------------------------------ saída
def fl(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return (s if s not in ('-0', '') else '0')

TIPOS = {'Cube': 0, 'Sphere': 1, 'Cylinder': 2, 'Capsule': 3, 'Quad': 4}
if __name__ == '__main__':
    import carros_novos
    MATS.update(carros_novos.MATS_NOVOS)
    import carros_vida
    import carros_itm
    MATS.update(carros_itm.MATS_ITM)
    import carro_pesadelo
    MATS.update(carro_pesadelo.MATS_PESADELO)
    # ordem = ITMKartsEspeciais.Nomes (9 especiais + PESADELO) e depois os 8 karts ITM (BaseITM)
    carros = [carros_vida.detalhes(c) for c in [furia(), tacho()] + carros_novos.todos()] + [carro_pesadelo.pesadelo()] + carros_itm.todos()
    # lugar do piloto em cada carro: (sobe/desce cm, frente/trás cm, escala, pose)
    LUGARES = {
        'Furia': (-3, -6, 1.0, ''), 'Tacho': (-10, -8, 0.8, ''), 'Foguete': (-2, -4, 1.0, ''),
        'HotDog': (10, 0, 1.0, '')   # v0.7.1: subia pouco e ficava enterrado no pão, 'Fusca': (-3, 0, 0.88, ''), 'Bolha': (0, 0, 0.9, ''),
    }
    # absolutos: v0.7.1 (y, z) = ASSENTO (onde fica o rabo da personagem: altura da almofada e meio do banco), escala.
    # Antes era o fundo da caixa da personagem, e com as canelas para baixo o rabo ficava ~25 cm acima do banco (a voar).
    LUGARES_ABS = {
        'JDM09': (26, -30, 0.88, ''),         # no meio da cabine, debaixo do teto
        'Tanque': (50, -30, 0.78, ''),        # v0.7.1b: mais baixo e mais pequeno: só o tronco sai da torre (topo a 80)
        'Chuveiro': (34, -20, 0.9, 'banheira'),  # o ITMBanheira acerta o resto (deitado / gato nas bordas)
        'Pesadelo': (27, -36, 1.0, ''),
    }
    for c in carros:
        if c.nome in LUGARES_ABS or c.nome.startswith('ITM_'):
            y, z, e, pose = LUGARES_ABS.get(c.nome, (26, -34, 1.0, ''))  # karts ITM: almofada a y 26, banco de z -54 a -18
            c.lugar(y, z, e, pose, absoluto=True)
        else:
            dy, dz, e, pose = LUGARES.get(c.nome, (0, 0, 1.0, ''))
            c.lugar(dy, dz, e, pose)
    js = dict(mats=MATS, carros=[])
    cs = ['// GERADO por Ferramentas/carros_especiais.py - não editar à mão.', 'namespace ITMJogo', '{',
          '    public static class ITMKartsEspeciaisDados', '    {',
          '        // material: cor, liso, metal, emissão, intensidade, textura (Resources/ITM_KartTex ou "logo"), opacidade',
          '        public static readonly string[] Materiais = {']
    for k, v in MATS.items():
        cor, liso, met, em, ei, tex = v[:6]; alfa = v[6] if len(v) > 6 else 1
        cs.append('            "%s", "%s", "%s", "%s", "%s", "%s", "%s", "%s",' % (k, cor, liso, met, em or '', ei, tex or '', alfa))
    cs.append('        };')
    for n, c in enumerate(carros):
        jm = []
        cs.append('        // ---- %s' % c.nome)
        cs.append('        public static readonly string[] Malhas%d = { %s };' % (n, ', '.join('"%s"' % m for m in c.malhas)))
        c.normais()
        for i, (mat, m) in enumerate(c.malhas.items()):
            cs.append('        public static readonly float[] V%d_%d = { %s };' % (n, i, ', '.join(fl(x) + 'f' for v in m['V'] for x in v)))
            cs.append('        public static readonly float[] N%d_%d = { %s };' % (n, i, ', '.join(('%.3f' % x).rstrip('0').rstrip('.').replace('-0', '-0') + 'f' for v in m['N'] for x in v)))
            cs.append('        public static readonly int[] T%d_%d = { %s };' % (n, i, ', '.join(str(x) for x in m['T'])))
            jm.append(dict(mat=mat, v=[round(x, 2) for v in m['V'] for x in v], n=[round(x, 3) for v in m['N'] for x in v], t=m['T']))
        cs.append('        // tipo (0 cubo, 1 esfera, 2 cilindro, 3 cápsula, 4 quad), px, py, pz, rx, ry, rz, sx, sy, sz')
        cs.append('        public static readonly float[] P%d = {' % n)
        for p in c.prims:
            cs.append('            %d, %s,' % (TIPOS[p['tipo']], ', '.join(fl(x) + 'f' for x in p['pos'] + p['rot'] + p['esc'])))
        cs.append('        };')
        cs.append('        public static readonly string[] PM%d = { %s };' % (n, ', '.join('"%s"' % p['mat'] for p in c.prims)))
        cs.append('        public static readonly string[] PN%d = { %s };' % (n, ', '.join('"%s"' % p['nome'] for p in c.prims)))
        js['carros'].append(dict(nome=c.nome, malhas=jm, prims=c.prims))
        print(c.nome, 'malhas', {k: (len(m['V']), len(m['T']) // 3) for k, m in c.malhas.items()}, 'peças', len(c.prims))
    for nome in ('V', 'N', 'T'):
        tipo = 'int' if nome == 'T' else 'float'
        cs.append('        public static %s[] %s(int carro, int i)' % (tipo, nome))
        cs.append('        {')
        cs.append('            switch (carro * 100 + i)')
        cs.append('            {')
        for n, c in enumerate(carros):
            for i in range(len(c.malhas)):
                cs.append('                case %d: return %s%d_%d;' % (n * 100 + i, nome, n, i))
        cs.append('            }')
        cs.append('            return null;')
        cs.append('        }')
    n = len(carros)
    cs.append('        public const int Total = %d;' % n)
    for nome, tipo, pref in (('Malhas', 'string[]', 'Malhas'), ('Pecas', 'float[]', 'P'), ('PecasMat', 'string[]', 'PM'), ('PecasNome', 'string[]', 'PN')):
        cs.append('        static readonly %s[] _%s = { %s };' % (tipo, nome, ', '.join('%s%d' % (pref, i) for i in range(n))))
        cs.append('        public static %s %s(int carro) { return _%s[carro]; }' % (tipo, nome, nome))
    cs += ['    }', '}', '']
    open(os.path.join(RAIZ, 'Assets/ITM_Jogo/Scripts/ITMKartsEspeciaisDados.cs'), 'w').write('\n'.join(cs))
    json.dump(js, open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/prev/carros.json', 'w'))
