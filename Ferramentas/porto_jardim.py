# PORTO (v0.7): mais detalhe no JARDIM DO MORRO, sem mexer na ponte, no metro nem no traçado.
# O jardim fica no lado este do fim da ponte (lado de Gaia), na encosta entre o cais e o tabuleiro de cima:
# socalcos com muros de granito, relva, palmeiras, canteiros de flores, o lago, bancos e candeeiros, o miradouro
# virado para a Ribeira e o caminho em ziguezague. A oeste da ponte: a estação de cima do TELEFÉRICO de Gaia, o cabo e as
# cabines a descer por cima das caves até ao cais. E a estação de metro "Jardim do Morro" ao lado da linha.
# v0.9o: o MOSTEIRO DA SERRA DO PILAR sobe para o sítio dele (estava cá em baixo, no cais, à cota da água): em cima de um
# socalco de granito com arcos e um bastião redondo, logo a leste do jardim e à direita da partida, com o miradouro. E o
# RELVADO DE CIMA do Jardim do Morro enche o espaço vazio dentro do laço da partida: faixas de bancos de betão, caminho de
# saibro, candeeiros de globo e árvores novas com estacas.
# Uso: python3 Ferramentas/porto_jardim.py   (pode correr-se várias vezes: tira primeiro o que pôs antes)
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from json_mapa import MapaJSON
from mapa_kit import Kit
from mapas_base import BRILHA, COLIDE, METAL
from texturas_arena import placa

placa('placa_jardim_morro', 'JARDIM DO MORRO', 'Vila Nova de Gaia', (36, 84, 63))
placa('placa_metro_jm', 'M  Jardim do Morro', 'Linha Amarela', (255, 198, 0), (20, 20, 22))
placa('placa_serra_pilar', 'SERRA DO PILAR', 'Mosteiro · Património Mundial', (36, 84, 63))
placa('placa_teleferico', 'TELEFÉRICO DE GAIA', 'Cais de Gaia · 6 min', (196, 30, 36))

rng = random.Random(1886)
m = MapaJSON('ITM_Porto')
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz
FLORES = ['e63946', 'ffd23f', 'f4a1c1', 'ffffff', 'a05ad8', 'ff7a1a']

# ------------------------------------------------------------------ socalcos (x 8..62, do cais y~8 até ao tabuleiro y 28)
SOC = [(-74, 8.5), (-79, 13.5), (-84, 18.5), (-89, 23.5)]      # (z da frente do socalco, y do topo)
X0, X1 = 9, 62
for k, (zf, ytop) in enumerate(SOC):
    prof = 5.2
    zc = zf - prof / 2
    for x in range(X0, X1, 6):
        xc = x + 3
        # muro de granito com o topo de relva
        G('caixa', xc, ytop - 6, zc, 6.05, 6, prof, 'b9b2a6', 0, COLIDE, 'granito')
        G('caixa', xc, ytop, zc - 0.2, 6.05, 0.12, prof - 0.4, '4f8f3a')
        if (x // 6 + k) % 3 == 0:                                   # canteiro de flores
            G('caixa', xc, ytop + 0.12, zf - 1.0, 4.4, 0.35, 0.9, '6b4a2b')
            for f in range(5): G('esf', xc - 1.8 + f * 0.9, ytop + 0.4, zf - 1.0, 0.7, 0.5, 0.7, rng.choice(FLORES))
        arv_livre = not K.invade(xc, zc - 1.2, 0, 4, 4, ytop, ytop + 9, teto=40)
        if not arv_livre: pass
        elif (x // 6 + k) % 2 == 1 and ytop < 26:
            m.add('palmeira', (xc + rng.uniform(-1, 1), ytop + 0.1, zc - 1.2), rng.uniform(0, 360), (1.0, rng.uniform(0.9, 1.25), 1.0))
        elif (x // 6 + k) % 4 == 0:
            m.add('arvore', (xc, ytop + 0.1, zc - 1.0), rng.uniform(0, 360), (1, rng.uniform(0.8, 1.0), 1))
    # bancos e candeeiros virados para o rio
    for x in range(X0 + 4, X1, 12):
        if not K.invade(x, zf - 1.8, 180, 2.4, 0.8, ytop, ytop + 1): m.add('banco', (x, ytop + 0.12, zf - 1.8), 180)
        G('cil', x + 3, ytop + 0.12, zf - 0.6, 0.12, 3.6, 0.12, '20242a', flags=METAL)
        G('esf', x + 3, ytop + 3.7, zf - 0.6, 0.45, 0.45, 0.45, 'fff2c8', flags=BRILHA)
# escadas / caminho em ziguezague entre os socalcos
for k in range(len(SOC) - 1):
    zf, ytop = SOC[k]; zf2, ytop2 = SOC[k + 1]
    xs = 14 if k % 2 == 0 else 54
    for d in range(8):
        G('caixa', xs, ytop + d * (ytop2 - ytop) / 8 - 0.3, zf - 5.2 + 0.0 - d * 0.62, 2.6, 0.62, 0.66, 'cfc8bc', 0, COLIDE, 'granito')
# LAGO no 2.º socalco, com repuxo
zf, ytop = SOC[1]
G('cil', 34, ytop + 0.1, zf - 2.6, 9, 0.5, 4, 'b9b2a6', flags=COLIDE)
G('cil', 34, ytop + 0.45, zf - 2.6, 8.2, 0.12, 3.4, '4fa8d8')
G('cil', 34, ytop + 0.5, zf - 2.6, 0.3, 2.2, 0.3, 'bfe8ff')
# MIRADOURO no topo: balaustrada branca e o letreiro do jardim
zf, ytop = SOC[-1]
for x in range(X0, X1, 2):
    G('cil', x, ytop + 0.12, zf - 0.3, 0.18, 1.0, 0.18, 'f2efe6')
G('caixa', (X0 + X1) / 2, ytop + 1.1, zf - 0.3, X1 - X0, 0.14, 0.32, 'f2efe6')
painel('placa_jardim_morro', 36, ytop + 0.1, zf - 4.6, 6, 1.5, 0, 0.08, '24543f', brilha=False)
for x in (20, 30, 42, 52):
    if K.invade(x, zf - 3.4, 0, 4, 4, ytop, ytop + 9, teto=40): continue
    m.add('palmeira', (x, ytop + 0.1, zf - 3.4), rng.uniform(0, 360), (1.1, 1.2, 1.1))

# ------------------------------------------------------------------ TELEFÉRICO (oeste da ponte): estação, cabo e cabines
EST = (-20.0, -100.0)
ye = m.chao(*EST)
G('caixa', EST[0], ye - 1, EST[1], 8, 7, 10, 'e8e2d4', 0, COLIDE)
G('caixa', EST[0], ye + 6, EST[1], 9, 0.5, 11, '24543f')
painel('placa_teleferico', EST[0] + 4.1, ye + 4.4, EST[1], 6, 1.4, 90, 0.08, 'c41e24')
FIM = (-160.0, -52.0)
yf = m.chao(*FIM) + 9
p0 = (EST[0] - 4, ye + 5.5, EST[1] + 4)
p1 = (FIM[0], yf, FIM[1])
L = math.dist((p0[0], p0[2]), (p1[0], p1[2]))
yaw = math.degrees(math.atan2(p1[0] - p0[0], p1[2] - p0[2]))
n = int(L / 12)
for k in range(n + 1):
    t = k / n
    x = p0[0] + (p1[0] - p0[0]) * t; z = p0[2] + (p1[2] - p0[2]) * t
    y = p0[1] + (p1[1] - p0[1]) * t - 3.5 * math.sin(math.pi * t)       # o cabo faz barriga
    G('cilh', x, y, z, 0.08, 0.08, 12.2, '303438', yaw, forcar=True)
    if k % 3 == 1:                                                          # cabine pendurada
        G('cil', x, y - 1.6, z, 0.08, 1.6, 0.08, '303438', forcar=True)
        G('caixa', x, y - 3.8, z, 1.8, 2.2, 2.2, 'c41e24' if k % 2 else 'f2f2f2', yaw, forcar=True)
        G('caixa', x, y - 3.0, z, 1.85, 0.8, 2.25, '2a3a4a', yaw, forcar=True)
    if k % 4 == 0 and 0 < k < n:                                            # postes do cabo
        yc = m.chao(x, z)
        G('caixa', x + 2, yc, z, 0.6, y - yc + 0.6, 0.6, '9aa0a8', 0, METAL)

# ------------------------------------------------------------------ METRO: estação "Jardim do Morro" ao lado da linha
for z in range(-110, -90, 4):
    G('caixa', -16.5, 27.0, z, 3.2, 1.0, 4.05, 'cfc8bc', 0, COLIDE)
    G('caixa', -15.0, 28.0, z, 0.2, 0.02, 4.0, 'ffd23f')
for z in (-108, -100, -92):
    G('cil', -17.8, 28, z, 0.16, 3.4, 0.16, '9aa0a8', flags=METAL)
G('caixa', -16.5, 31.4, -100, 4.2, 0.2, 20, 'e8eef4')
painel('placa_metro_jm', -16.5, 29.6, -110.2, 4, 1.0, 180, 0.06, 'ffc600', brilha=True)

# ------------------------------------------------------------------ v0.9o MOSTEIRO DA SERRA DO PILAR (em cima, no sítio dele)
MX, MZ, MY = 82.0, -73.0, 28.2
for o in m.d['objs']:
    if o['t'] == 'mosteiro': o['p'] = [MX, MY, MZ]; o['r'] = 0.0
# o socalco: um bloco de granito do cais (y 2,5) até à cota da estrada, encostado à encosta (x 64..108, z -88..-62)
TX0, TX1, TZ0, TZ1 = 64.0, 108.0, -88.0, -62.0
G('caixa', (TX0 + TX1) / 2, 2.5, (TZ0 + TZ1) / 2, TX1 - TX0, MY - 2.5, TZ1 - TZ0, 'a69d8f', 0, COLIDE, 'granito')
# duas filas de arcos na frente (virada para o rio) e na ponta oeste
for fila, (ya, ha) in enumerate(((7.0, 6.0), (16.5, 5.0))):
    x = TX0 + 4.0
    while x < TX1 - 3:
        G('caixa', x, ya, TZ1 + 0.06, 2.8, ha, 0.12, '2e2b28', forcar=True)
        G('cilh', x, ya + ha - 1.4, TZ1 + 0.06, 2.8, 2.8, 0.12, '2e2b28', forcar=True)
        x += 5.0 if fila == 0 else 4.0
for z in (-84.0, -78.0, -72.0, -66.0):
    G('caixa', TX0 - 0.06, 9.0, z, 0.12, 5.0, 2.6, '2e2b28', forcar=True)
    G('cilh', TX0 - 0.06, 12.6, z, 2.6, 2.6, 0.12, '2e2b28', 90, forcar=True)
# bastião redondo na esquina do rio (como o da fotografia) e a cornija por cima do muro
G('cil', TX1 - 1.0, 2.5, TZ1 + 1.0, 10.0, MY - 2.5 + 1.2, 10.0, 'a69d8f', flags=COLIDE)
G('caixa', (TX0 + TX1) / 2, MY - 0.4, TZ1 + 0.25, TX1 - TX0 + 0.6, 0.5, 0.6, 'c9c1b3', forcar=True)
# miradouro: balaustrada branca à beira do muro, bancos e candeeiros virados para a Ribeira
for x in range(int(TX0) + 1, int(TX1) - 3):
    G('cil', x, MY, TZ1 - 0.5, 0.2, 1.0, 0.2, 'f2efe6')
G('caixa', (TX0 + TX1 - 4) / 2, MY + 1.0, TZ1 - 0.5, TX1 - TX0 - 4, 0.14, 0.34, 'f2efe6')
for x in (70.0, 96.0):
    m.add('banco', (x, MY, TZ1 - 2.4), 0)
    G('cil', x + 2.4, MY, TZ1 - 1.6, 0.14, 3.8, 0.14, '20242a', flags=METAL)
    G('esf', x + 2.4, MY + 3.9, TZ1 - 1.6, 0.5, 0.5, 0.5, 'fff2c8', flags=BRILHA)
painel('placa_serra_pilar', 70.0, MY, -89.4, 6, 1.5, 180, 0.08, '24543f', brilha=False)

# ------------------------------------------------------------------ v0.9o RELVADO DE CIMA DO JARDIM DO MORRO (dentro do laço)
P = m.pista
def livre(x, z, folga):
    d, k = P.arvore.query([x, z])
    return d > P.W[k] + folga
def plano(x, z, r):
    hs = [m.chao(x + a, z + b) for a in (-r, r) for b in (-r, r)]
    return max(hs) - min(hs) < 0.35, min(hs)
relva = set()
for gx in range(16, 98, 4):
    for gz in range(-156, -109, 4):
        x, z = gx + 2.0, gz + 2.0
        ok, y0 = plano(x, z, 2.0)
        if not ok or not livre(x, z, 5.0): continue
        relva.add((gx, gz))
        G('caixa', x, y0 + 0.02, z, 4.05, 0.1, 4.05, '5fa23f')
def em_relva(x, z):
    return (int((x - 16) // 4) * 4 + 16, int((z + 156) // 4) * 4 - 156) in relva
# caminho de saibro em S (entra junto à partida e sai junto à curva de baixo)
pts = [(18.0, -114.0), (42.0, -118.0), (52.0, -134.0), (70.0, -146.0), (92.0, -128.0)]
def bez(t):
    n = len(pts) - 1; x = z = 0.0
    for i, (px, pz) in enumerate(pts):
        c = math.comb(n, i) * t ** i * (1 - t) ** (n - i); x += c * px; z += c * pz
    return x, z
cam = [bez(k / 60) for k in range(61)]
for k in range(60):
    (x0, z0), (x1, z1) = cam[k], cam[k + 1]
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    if not em_relva(xc, zc): continue
    yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))
    G('caixa', xc, m.chao(xc, zc) + 0.05, zc, 3.2, 0.1, math.hypot(x1 - x0, z1 - z0) + 0.3, 'd9c9a3', yaw)
def perto_caminho(x, z, r):
    return min(math.hypot(x - a, z - b) for a, b in cam) < r
# candeeiros de globo branco e bancos ao longo do caminho
for k in range(4, 60, 9):
    x, z = cam[k]; (xa, za) = cam[k + 1]
    yaw = math.degrees(math.atan2(xa - x, za - z))
    lx, lz = x + math.cos(math.radians(yaw)) * 2.6, z - math.sin(math.radians(yaw)) * 2.6
    if not em_relva(lx, lz): continue
    y = m.chao(lx, lz) + 0.12
    G('cil', lx, y, lz, 0.18, 4.2, 0.18, 'f2efe6')
    G('esf', lx, y + 4.2, lz, 0.75, 0.75, 0.75, 'fffbe8', flags=BRILHA)
    bx, bz = x - math.cos(math.radians(yaw)) * 2.6, z + math.sin(math.radians(yaw)) * 2.6
    if em_relva(bx, bz) and not K.invade(bx, bz, yaw, 2.4, 0.8, y, y + 1): m.add('banco', (bx, m.chao(bx, bz) + 0.12, bz), yaw - 90)
# faixas de bancos de betão em socalco (as "bancadas" do relvado): retas diagonais, paralelas, de 14 a 22 m
FY = 74.0                                                   # rumo das faixas (quase este-oeste, a subir um pouco)
ux, uz = math.sin(math.radians(FY)), math.cos(math.radians(FY))
for f in range(7):
    cx, cz = 36.0 + f * 1.2, -121.0 - f * 4.6
    L = 22.0 - abs(f - 3) * 2.0
    amostra = [(cx + ux * L * t, cz + uz * L * t) for t in (-0.5, -0.25, 0, 0.25, 0.5)]
    if not all(em_relva(x, z) and not perto_caminho(x, z, 2.6) for x, z in amostra):
        L *= 0.6; amostra = [(cx + ux * L * t, cz + uz * L * t) for t in (-0.5, 0, 0.5)]
        if not all(em_relva(x, z) and not perto_caminho(x, z, 2.6) for x, z in amostra): continue
    G('caixa', cx, min(m.chao(x, z) for x, z in amostra) + 0.1, cz, 0.8, 0.5, L, 'dcd8cf', FY, COLIDE)
# árvores novas (com estacas) espalhadas pelo relvado
for _ in range(60):
    if sum(1 for o in m.d['objs'] if o.get('v07') and o['t'] == 'arvore' and o['s'][0] < 0.8) >= 16: break
    x, z = rng.uniform(18, 96), rng.uniform(-154, -112)
    if not em_relva(x, z) or perto_caminho(x, z, 3.5) or not livre(x, z, 7.0): continue
    y = m.chao(x, z) + 0.12
    if K.invade(x, z, 0, 3, 3, y, y + 6, teto=40): continue
    m.add('arvore', (x, y, z), rng.uniform(0, 360), (0.62, rng.uniform(0.55, 0.75), 0.62))
    for s_ in (-1, 1): G('cil', x + s_ * 0.55, y, z, 0.09, 2.0, 0.09, 'c9a46a')

m.gravar()
print('peças que tocavam na pista (não postas):', len(K.tirados))
