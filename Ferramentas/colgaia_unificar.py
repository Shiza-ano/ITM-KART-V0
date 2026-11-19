# v0.9u COLÉGIO DE GAIA COMO UM SÓ COMPLEXO (como o verdadeiro, na Quinta de Trancoso): os setores deixam de ser
# prédios soltos no relvado e passam a estar ligados por alas, passadiços e alpendres —
#   Setor D (bloco principal) -> ligação ao REFEITÓRIO -> ALA POENTE -> passadiço por cima da descida -> ALA NORTE
#   -> SETOR A (galeria) -> torre do elevador; e a nascente SETOR B com a TORRE (5 salas a sul do Setor C) -> alpendre
#   coberto até à CAPELA; a poente o INTERNATO ligado ao Setor D por um passadiço por cima da entrada.
# O campo sintético e o pavilhão continuam à parte. Também: muro e gradeamento à volta do campus, parque de
# estacionamento com autocarros do colégio, prédios de Mafamude à volta (em vez de relvado vazio) e mais árvores.
# Corre por cima do JSON (marca cg=1; pode correr-se outra vez). Uso: python3 Ferramentas/colgaia_unificar.py
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas', 'ITM_Colgaia.json')
BRILHA, COLIDE, METAL = 1 << 24, 1 << 25, 1 << 26
MENTA, BRANCO, GRANITO, TELHA, VERDE = 0xa8c4b4, 0xf2f2ec, 0xb7b2a8, 0xb5482e, 0x24543f
rng = random.Random(1933)

d = json.load(open(F))
d['objs'] = [o for o in d['objs'] if not o.get('cg')]
# o prédio solto no meio do relvado (antiga torre/internato a 60 m de tudo) sai: passa a estar ligado ao Setor D
d['objs'] = [o for o in d['objs'] if not (o['t'] == 'predio' and o['p'][0] == -150.0 and o['p'][2] == -42.0)]
A = np.array(d['amostras'], float).reshape(-1, 4); P = A[:, :3]; W = A[:, 3]; N = len(A)
Fw = np.roll(P, -2, 0) - np.roll(P, 2, 0); Fw[:, 1] = 0; Fw /= np.linalg.norm(Fw, axis=1)[:, None]
Dw = np.stack([Fw[:, 2], np.zeros(N), -Fw[:, 0]], 1)
arv = cKDTree(P[:, [0, 2]])
novos = []; tirados = []


def invade(x, z, yaw, sx, sz, y0, y1, folga=0.9, teto=4.5):
    r = math.radians(yaw); ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
    nu = max(1, min(60, math.ceil(sx / 2))); nv = max(1, min(60, math.ceil(sz / 2)))
    for i in arv.query_ball_point([x, z], math.hypot(sx, sz) * 0.5 + float(W.max()) + 2):
        if y1 < P[i, 1] - 0.25 or y0 > P[i, 1] + teto: continue
        for a in range(nu + 1):
            for b in range(nv + 1):
                qx = x + ex[0] * ((a / nu - 0.5) * sx) + ez[0] * ((b / nv - 0.5) * sz)
                qz = z + ex[1] * ((a / nu - 0.5) * sx) + ez[1] * ((b / nv - 0.5) * sz)
                dx, dz = qx - P[i, 0], qz - P[i, 2]
                if abs(dx * Fw[i, 0] + dz * Fw[i, 2]) < 1.6 and abs(dx * Dw[i, 0] + dz * Dw[i, 2]) < W[i] + folga: return True
    return False


def G(forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None, forcar=False):
    if not forcar and invade(x, z, r, sx, sz, min(y, y + sy), max(y, y + sy)):
        tirados.append((forma, round(x), round(z))); return False
    novos.append(dict(t='g_' + forma + (':' + tex if tex else ''), p=[round(x, 3), round(y, 3), round(z, 3)], r=round(r, 2),
                      s=[round(sx, 3), round(sy, 3), round(sz, 3)], c=cor | flags, cg=1))
    return True


def add(t, p, r, s, c=0):
    novos.append(dict(t=t, p=[round(v, 3) for v in p], r=round(r, 2), s=[round(v, 3) for v in s], c=c, cg=1))


def painel(tex, x, y, z, larg, alt, yaw, cor=0x24543f, brilha=False):
    novos.append(dict(t='painel:' + tex, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(yaw, 2), s=[larg, alt, 0.08], c=cor | (BRILHA if brilha else 0), cg=1))


def bloco(x0, z0, x1, z1, h, y=0.0, cor=MENTA, telhado=True, faixas=True, pisos=None, base=True):
    """ala da escola: paredes verde-menta com a textura das janelas, faixas brancas nas lajes, base de granito,
    cornija branca e telhado de telha (duas águas, ao comprido)"""
    xm, zm, sx, sz = (x0 + x1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(z1 - z0)
    if not G('caixa', xm, y, zm, sx, h, sz, cor, 0, COLIDE, 'fachada_escola'): return False
    n = pisos or max(1, int(round(h / 3.75)))
    if faixas:
        for k in range(1, n + 1):
            G('caixa', xm, y + k * h / n - 0.35, zm, sx + 0.3, 0.35 if k < n else 0.7, sz + 0.3, BRANCO, forcar=True)
    if base and y == 0: G('caixa', xm, 0, zm, sx + 0.4, 1.0, sz + 0.4, GRANITO, 0, 0, 'granito', forcar=True)
    if telhado: G('pir', xm, y + h + 0.6, zm, sx + 1.2, min(4.2, 0.25 * min(sx, sz) + 1.5), sz + 1.2, TELHA, forcar=True)
    return True


def passadico(x0, z0, x1, z1, y, larg=4.0):
    """passadiço coberto (ponte entre alas) com janelas em banda; sobe até não tocar na pista"""
    L = math.hypot(x1 - x0, z1 - z0); yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    yy = y
    while invade(xm, zm, yaw, larg, L, yy, yy + 3.4) and yy < y + 8: yy += 0.5
    G('caixa', xm, yy, zm, larg, 0.5, L, BRANCO, yaw, COLIDE, forcar=True)
    G('caixa', xm, yy + 0.5, zm, larg, 2.6, L, MENTA, yaw, COLIDE, 'fachada_escola', forcar=True)
    G('caixa', xm, yy + 3.1, zm, larg + 0.4, 0.4, L + 0.2, BRANCO, yaw, forcar=True)
    for s in (-1, 1):   # janelas em banda (os dois lados)
        ox, oz = math.cos(math.radians(yaw)) * s * (larg / 2 + 0.04), -math.sin(math.radians(yaw)) * s * (larg / 2 + 0.04)
        G('caixa', xm + ox, yy + 1.2, zm + oz, 0.08, 1.3, L - 1.0, 0x34424a, yaw, forcar=True)
    return yy


# ------------------------------------------------------------------ as alas que ligam tudo
# 1. Setor D -> refeitório (2 pisos, junto à ala norte do bloco principal)
bloco(-68, -42.5, -32, -37.8, 7.5, telhado=False)
G('caixa', -50, 7.5, -40.1, 36.4, 0.6, 5.2, BRANCO, forcar=True)
# 2. ALA POENTE: do refeitório para norte (3 pisos), com a placa do Setor A virada para o recreio
bloco(-68, -16.5, -46, 5.5, 11.25)
painel('placa_setor_a', -45.85, 8.4, -5.5, 6, 1.5, 90)
# 3. ALA NORTE: liga o Setor A ao Pavilhão A (2,5 pisos), por cima de um alpendre
bloco(-71.5, 25.5, -38.5, 38.5, 9.4)
painel('placa_setor_norte', -55, 6.6, 25.35, 6, 1.5, 180)
# 4. passadiço por cima da descida (ala poente -> ala norte)
ypas = passadico(-62, 5.5, -62, 25.5, 7.6)
print('  passadiço da descida a %.1f m' % ypas)
# 5. torre do elevador no topo nascente do Setor A (inaugurado em 2017 com a capela)
bloco(28, 36.4, 38, 44, 13.5, telhado=False)
G('caixa', 33, 13.5, 40.2, 10.6, 0.6, 8.2, BRANCO, forcar=True)
G('caixa', 33, 2.0, 44.06, 2.6, 10.5, 0.1, 0x8fc7e0, 0, METAL, forcar=True)        # caixa de vidro do elevador
# 6. SETOR B a nascente do Setor C (3 pisos) e a TORRE (6 pisos) — "5 salas da Torre a sul do Setor C"
bloco(34.2, -98, 62, -81.5, 11.25)
bloco(48, -98, 62, -86, 22.5, telhado=True)
painel('placa_setor_sul', 55, 19.2, -98.15, 6, 1.5, 180)
for k in range(2, 6):     # janelas largas da torre (virada para a rua)
    G('caixa', 55, k * 3.75 + 0.8, -98.12, 10, 1.6, 0.1, 0x34424a, forcar=True)
# 7. ALPENDRE coberto do Setor B até à capela (colunas brancas e laje verde)
for z in np.arange(-80.5, -62, 3.4):
    for x in (57.2, 63.8): G('cil', x, 0, z, 0.45, 3.3, 0.45, BRANCO, 0, COLIDE)
G('caixa', 60.5, 3.3, -71.5, 8.0, 0.35, 19.5, VERDE)
G('caixa', 60.5, 0.02, -71.5, 6.6, 0.04, 19.5, GRANITO, 0, 0, 'granito')
# 7b. CLAUSTRO: alpendres cobertos à volta do recreio (do bloco principal até ao Setor A e à ala poente)
def alpendre(x0, z0, x1, z1, larg=4.2, h=3.3):
    L = math.hypot(x1 - x0, z1 - z0); yaw = math.degrees(math.atan2(x1 - x0, z1 - z0)); n = max(2, int(L / 3.6))
    ex, ez = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))
    for k in range(n + 1):
        t = k / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        for sd in (-1, 1): G('cil', x + ex * sd * larg / 2, 0, z + ez * sd * larg / 2, 0.42, h, 0.42, BRANCO, 0, COLIDE)
    G('caixa', (x0 + x1) / 2, h, (z0 + z1) / 2, larg + 0.8, 0.35, L + 0.4, VERDE, yaw)
    G('caixa', (x0 + x1) / 2, 0.02, (z0 + z1) / 2, larg, 0.04, L, GRANITO, yaw, 0, 'granito')
alpendre(-22, -40.5, -22, 9.5)
alpendre(-44, -14, -24, -14)
alpendre(-20, 9.5, 34, 9.5, 3.6)
def no_alpendre(o):
    x, z = o['p'][0], o['p'][2]
    return (abs(x + 22) < 3.5 and -42 < z < 11) or (abs(z + 14) < 3.5 and -45 < x < -23) or (abs(z - 9.5) < 3.5 and -21 < x < 35)
d['objs'] = [o for o in d['objs'] if not (o['t'] in ('arvore', 'banco', 'cesto') and no_alpendre(o))]

# 8. INTERNATO (1969) junto à entrada, ligado ao Setor D por um passadiço por cima da estrada do portão
bloco(-131, -92, -105, -56, 11.25)
painel('placa_internato', -104.85, 8.6, -74, 6, 1.5, 90)
ypas2 = passadico(-105, -71, -76, -71, 7.6, 4.4)
print('  passadiço da entrada a %.1f m' % ypas2)

# ------------------------------------------------------------------ à volta do campus
# muro de granito (poente, norte e nascente) com gradeamento verde por cima
def muro(x0, z0, x1, z1):
    L = math.hypot(x1 - x0, z1 - z0); yaw = math.degrees(math.atan2(x1 - x0, z1 - z0)); n = max(1, int(L / 8))
    for k in range(n):
        t = (k + 0.5) / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        if G('caixa', x, 0, z, 0.7, 1.4, L / n + 0.05, GRANITO, yaw, COLIDE, 'granito'):
            G('caixa', x, 1.4, z, 0.12, 1.2, L / n + 0.05, VERDE, yaw, METAL, forcar=True)
muro(-198, -100, -198, 168); muro(-198, 168, 210, 168); muro(210, 168, 210, -100)
# parque de estacionamento a poente (com 2 autocarros brancos do colégio)
G('caixa', -150, 0.02, -15, 50, 0.05, 56, 0x55585e, 0, 0, None)
for k in range(9):
    G('caixa', -170 + k * 5, 0.08, -32, 0.15, 0.02, 4.8, 0xf2f2f2)
    G('caixa', -170 + k * 5, 0.08, 2, 0.15, 0.02, 4.8, 0xf2f2f2)
    if rng.random() < 0.7 and k < 8: add('carro', (-167.5 + k * 5, 0.05, -32), 0, (1, 1, 1), rng.randrange(6))
    if rng.random() < 0.6 and k < 8: add('carro', (-167.5 + k * 5, 0.05, 2), 180, (1, 1, 1), rng.randrange(6))
for k, z in enumerate((-15.5, -9.0)):     # autocarros
    x = -150
    G('caixa', x, 0.55, z, 11.5, 2.6, 2.5, 0xf4f4f2, 90, COLIDE)
    G('caixa', x, 3.15, z, 11.3, 0.25, 2.4, 0xdadada, 90)
    G('caixa', x, 1.75, z, 11.0, 0.95, 2.56, 0x2a3440, 90)                        # janelas
    G('caixa', x, 1.0, z, 11.52, 0.35, 2.54, 0x24543f, 90)                        # faixa verde do colégio
    for dx in (-3.6, 3.6):
        G('cilh', x + dx, 0, z, 2.62, 1.1, 1.1, 0x1a1a1a, 90)
# prédios de Mafamude à volta do campus (fora do muro): filas de casas e prédios de 4 a 8 pisos
def fila(x0, z0, x1, z1, yaw, fundo=12):
    L = math.hypot(x1 - x0, z1 - z0); t = 0.0
    while t < L - 6:
        larg = rng.uniform(8, 14); alt = rng.choice([10, 13, 13, 16, 20, 24]); u = (t + larg / 2) / L
        x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u
        if not invade(x, z, yaw, larg, fundo, 0, alt): add('casa_porto', (x, 0, z), yaw, (larg - 0.4, alt, fundo), rng.randrange(8))
        t += larg
fila(-212, -96, -212, 176, 90); fila(-206, 182, 220, 182, 180); fila(224, 176, 224, -96, 270)
# árvores no relvado que ficou entre o complexo e o muro
nar = 0
for _ in range(900):
    if nar >= 70: break
    x, z = rng.uniform(-190, 200), rng.uniform(-90, 160)
    if invade(x, z, 0, 6, 6, 0, 9, 3.0): continue
    if any(math.hypot(o['p'][0] - x, o['p'][2] - z) < 0.5 * math.hypot(o['s'][0], o['s'][2]) + 4 for o in d['objs'] + novos
           if o['t'].split(':')[0] in ('predio', 'pavilhao', 'g_caixa', 'casa_porto', 'campo', 'piscina') and o['s'][1] > 1.5): continue
    add('arvore', (x, 0, z), rng.uniform(0, 360), (1, rng.uniform(0.9, 1.4), 1)); nar += 1

d['objs'] += novos
json.dump(d, open(F, 'w'), ensure_ascii=False)
print('ITM_Colgaia: +%d peças (%d não postas por tocarem na pista: %s)' % (len(novos), len(tirados), tirados[:8]))
