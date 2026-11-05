# PORTO (v0.7): mais detalhe no JARDIM DO MORRO, sem mexer na ponte, no metro nem no traçado.
# O jardim fica no lado este do fim da ponte (lado de Gaia), na encosta entre o cais e o tabuleiro de cima:
# socalcos com muros de granito, relva, palmeiras, canteiros de flores, o lago, bancos e candeeiros, o miradouro
# virado para a Ribeira e o caminho em ziguezague. A oeste da ponte: a estação de cima do TELEFÉRICO de Gaia, o cabo e as
# cabines a descer por cima das caves até ao cais. E a estação de metro "Jardim do Morro" ao lado da linha.
# Uso: python3 Ferramentas/porto_jardim.py   (pode correr-se várias vezes: tira primeiro o que pôs antes)
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from json_mapa import MapaJSON
from mapa_kit import Kit
from mapas_base import BRILHA, COLIDE, METAL
from texturas_arena import placa

placa('placa_jardim_morro', 'JARDIM DO MORRO', 'Vila Nova de Gaia', (36, 84, 63))
placa('placa_metro_jm', 'M  Jardim do Morro', 'Linha Amarela', (255, 198, 0), (20, 20, 22))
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

m.gravar()
print('peças que tocavam na pista (não postas):', len(K.tirados))
