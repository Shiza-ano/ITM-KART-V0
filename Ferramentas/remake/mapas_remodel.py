# REMAKE: remodelação dos 18 mapas que já existem (por cima do JSON — o traçado e o terreno ficam).
#  · texturas novas (Poly Haven) no terreno e na estrada, céu HDRI nos mapas de dia
#  · monumentos e detalhe com referências reais (Ponte Luiz I, Clérigos, Pão de Açúcar, Cristo, Palácio do Mónaco...)
# Correr: python3 Ferramentas/remake/mapas_remodel.py [nome...]   (pode correr-se várias vezes: tira o que pôs antes)
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_remake import (Cena, BRILHA, COLIDE, METAL, RODA_Y, RODA_Z, predio, arvore, pinheiro, luzinhas, bandeirolas, cabo,
                        sitio, centro, borda)

TONS_PORTO = ['d9a441', '3b6fb6', 'e5c7a8', 'c9553c', 'f2e1b0', '6a9a5a', 'e8b4b8', 'f4f0e6']


# ------------------------------------------------------------------ peças grandes reutilizáveis
def ponte_ferro(c, x, z, yaw, vao, alt, larg=8.0, y0=0.0, cor='3a3f46'):
    """ponte de arco em ferro de dois tabuleiros (como a Ponte Luiz I): arco parabólico, tabuleiro em cima e em baixo"""
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def P(t, lat, y):  # t ao longo do vão (-0.5..0.5), lat de lado
        return x + sn * t * vao + cs * lat, y, z + cs * t * vao - sn * lat
    n = 34
    for lat in (-larg * 0.35, larg * 0.35):
        for k in range(n):
            t0 = -0.5 + k / n; t1 = t0 + 1 / n; tm = (t0 + t1) / 2
            y = y0 + alt * (1 - (2 * tm) ** 2)
            px, py, pz = P(tm, lat, y)
            c.g('caixa', px, py - 1.0, pz, 1.4, 2.4, vao / n * 1.08, cor, yaw)
            if k % 2 == 0:   # treliça vertical até ao tabuleiro de cima
                h = y0 + alt + 2 - y
                if h > 1: c.g('caixa', px, py + 1.2, pz, 0.5, h - 1.2, 0.5, cor, yaw)
    for ydeck, frac in ((y0 + alt + 2.0, 1.0), (y0 + alt * 0.18, 0.9)):
        px, py, pz = P(0, 0, ydeck)
        c.g('caixa', px, py, pz, larg, 1.0, vao * frac + 10, cor, yaw)
        for lat in (-larg / 2, larg / 2):   # guardas
            qx, qy, qz = P(0, lat, ydeck + 1.0)
            c.g('caixa', qx, qy, qz, 0.25, 1.0, vao * frac + 10, '5a6068', yaw)
    for t in (-0.5, 0.5):   # pilares de granito nas margens
        px, py, pz = P(t, 0, y0 - 6)
        c.g('caixa', px, py, pz, larg + 3, alt + 10, 8, 'b8b2a6', yaw, COLIDE, 'granito')


def torre_clerigos(c, x, z, y, k=1.0):
    """Torre dos Clérigos (barroca, granito): base quadrada, andares que estreitam, cúpula e cruz"""
    pedra = 'd8d0c0'
    c.g('caixa', x, y - 2, z, 12 * k, 22 * k, 12 * k, pedra, 0, COLIDE, 'granito')
    c.g('caixa', x, y + 20 * k, z, 10 * k, 14 * k, 10 * k, pedra, 0, 0, 'granito')
    c.g('caixa', x, y + 34 * k, z, 8 * k, 10 * k, 8 * k, pedra)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # sinos (aberturas escuras) e relógio
        c.g('caixa', x + dx * 4.05 * k, y + 37 * k, z + dz * 4.05 * k, 3.2 * k if dz else 0.2, 4.5 * k, 3.2 * k if dx else 0.2, '2a2420')
        c.g('cil', x + dx * 5.05 * k, y + 26 * k, z + dz * 5.05 * k, 3 * k if dz else 0.2, 3 * k, 3 * k if dx else 0.2, 'f4ecd0')
    c.g('esf', x, y + 43 * k, z, 7 * k, 6 * k, 7 * k, pedra)
    c.g('cil', x, y + 48 * k, z, 1.2 * k, 3 * k, 1.2 * k, pedra)
    c.g('caixa', x, y + 51 * k, z, 0.4 * k, 3 * k, 0.4 * k, '8a7a5a'); c.g('caixa', x, y + 52.2 * k, z, 1.8 * k, 0.4 * k, 0.4 * k, '8a7a5a')


def se_catedral(c, x, z, y, yaw=0.0, k=1.0):
    """Sé do Porto: igreja-fortaleza com duas torres quadradas com ameias e rosácea"""
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    c.g('caixa', x, y - 2, z, 22 * k, 18 * k, 34 * k, 'cfc6b4', yaw, COLIDE, 'granito')
    for lat in (-1, 1):
        tx, tz = x + cs * lat * 9 * k + sn * 15 * k, z - sn * lat * 9 * k + cs * 15 * k
        c.g('caixa', tx, y - 2, tz, 8 * k, 30 * k, 8 * k, 'd4ccba', yaw, COLIDE, 'granito')
        for a in range(4):
            c.g('caixa', tx + (a - 1.5) * 1.8 * k * cs, y + 28 * k, tz - (a - 1.5) * 1.8 * k * sn, 1.0 * k, 1.6 * k, 8 * k, 'd4ccba', yaw)
    c.g('cil', x + sn * 17.2 * k, y + 14 * k, z + cs * 17.2 * k, 5 * k, 5 * k, 0.3, '3a4a7a', yaw)


def rabelo(c, x, z, y, yaw, k=1.0):
    """barco rabelo do Douro com pipas de vinho do Porto e vela quadrada"""
    c.g('caixa', x, y - 0.6, z, 4 * k, 1.6 * k, 14 * k, '6b3e20', yaw)
    c.g('pir', x + math.sin(math.radians(yaw)) * 7.5 * k, y - 0.6, z + math.cos(math.radians(yaw)) * 7.5 * k, 3 * k, 1.8 * k, 3 * k, '6b3e20', yaw)
    for j in range(5):
        dz = (j - 2) * 2.0 * k
        c.g('cilh', x + math.sin(math.radians(yaw)) * dz, y + 1.0, z + math.cos(math.radians(yaw)) * dz, 1.4 * k, 1.4 * k, 2.2 * k, '8a5a2a', yaw + 90)
    c.g('cil', x, y + 1, z, 0.3, 9 * k, 0.3, '4a2a14')
    c.g('caixa', x, y + 4.5 * k, z, 6 * k, 5 * k, 0.12, 'f4ecd8', yaw + 90)


def bancada(c, x, z, y, yaw, comp, filas=8, cores=('e63946', 'f4f4f4', '2f6bea', 'ffd23f', '1a1a1a', '3bb84a'), cobertura='c8ccd4'):
    """bancada com público (filas em escada, pontos de cor = pessoas) e cobertura"""
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for f in range(filas):
        dx, dz = cs * f * 1.4, -sn * f * 1.4
        c.g('caixa', x + dx, y, z + dz, 1.4, 0.8 + f * 0.9, comp, '9aa0aa', yaw, COLIDE if f == filas - 1 else 0)
        for p in range(int(comp / 1.3)):
            if c.rng.random() < 0.82:
                t = -comp / 2 + 0.65 + p * 1.3
                c.g('caixa', x + dx + sn * t, y + 0.8 + f * 0.9, z + dz + cs * t, 0.7, 0.9, 0.6, c.rng.choice(cores), yaw)
    if cobertura:
        c.g('caixa', x + cs * filas * 0.9, y + filas * 0.9 + 5, z - sn * filas * 0.9, filas * 1.4 + 3, 0.5, comp + 2, cobertura, yaw)
        for t in (-comp / 2, 0, comp / 2):
            c.g('cil', x + cs * (filas * 1.4 + 0.5) + sn * t, y, z - sn * (filas * 1.4 + 0.5) + cs * t, 0.5, filas * 0.9 + 5.2, 0.5, '7a808a')


def torre_luz(c, x, z, y, alt=34, cor_luz='fff6d8'):
    c.g('cil', x, y, z, 1.2, alt, 1.2, '9aa0aa')
    c.g('caixa', x, y + alt, z, 7, 4, 1.2, '3a3f46')
    for j in range(3):
        for i in range(4):
            c.g('caixa', x - 2.4 + i * 1.6, y + alt + 0.6 + j * 1.2, z + 0.65, 1.2, 0.9, 0.1, cor_luz, 0, BRILHA)
    c.luz(x, y + alt, z, 60, 1.4, cor_luz)


def moinho(c, x, z, y, yaw, k=1.0, cor='f4f0e6'):
    """moinho de vento (Açores / faroeste): torre e pás a rodar"""
    c.g('cil', x, y, z, 5 * k, 12 * k, 5 * k, cor, 0, COLIDE)
    c.g('cone', x, y + 12 * k, z, 6 * k, 4 * k, 6 * k, 'a8402a')
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for a in range(4):
        c.g('caixa', x + sn * 3 * k, y + 11 * k, z + cs * 3 * k, 1.2 * k, 9 * k, 0.2, 'e8e0d0', yaw + 90, RODA_Z)


def palmeiras(c, n, area, k=(0.9, 1.4), perto=None):
    c.espalhar(n, 3, area, lambda x, z, y: c.add('palmeira', (x, y, z), c.rng.uniform(0, 360), (1, c.rng.uniform(*k), 1)), folga=2, perto=perto)


# ================================================================== mapas de 3 voltas
def porto():
    c = Cena('ITM_Porto', 11)
    # o Douro corre ao longo de x (z = -40..40): a Ponte Luiz I ao lado da ponte da pista
    zs = np.where(np.abs(c.P[:, 2]) < 6)[0]
    xc = float(np.median(c.P[zs, 0])) if len(zs) else 0.0
    xb = xc + 95 if xc + 95 < 260 else xc - 95
    ponte_ferro(c, xb, 0.0, 0, 92, 26, larg=9, y0=0.0)
    for k in range(6):   # rabelos ancorados
        x = xc + c.rng.choice((-1, 1)) * c.rng.uniform(30, 200)
        if abs(x - xb) > 20: rabelo(c, x, c.rng.uniform(-28, 28), 0.0, c.rng.choice((0, 180)) + c.rng.uniform(-8, 8))
    # casario da Ribeira (casas estreitas e altas, de cores) nas duas margens do rio
    for lado in (-1, 1):
        for k in range(60):
            x = c.rng.uniform(-250, 250); z = lado * c.rng.uniform(48, 120)
            larg, alt = c.rng.uniform(5, 7.5), c.rng.uniform(9, 17)
            if c.livre(x, z, larg * 0.7, 3):
                c.ocupar(x, z, larg * 0.7)
                predio(c, x, z, c.chao(x, z), larg, alt, 8, c.rng.choice(TONS_PORTO), 90 if lado > 0 else -90, 'f6e6c0', telhado='pir',
                       tex='azulejo' if c.rng.random() < 0.25 else None, varandas=True)
    q = sitio(c, *borda(c, 120, 0.7), 8)
    if q: torre_clerigos(c, q[0], q[1], q[2], 1.0)
    q = sitio(c, *borda(c, 60, 0.75), 22)
    if q: se_catedral(c, q[0], q[1], q[2], 180, 1.0)
    q = sitio(c, *borda(c, -90, 0.7), 18)   # Mosteiro da Serra do Pilar (cúpula redonda) na outra margem
    if q:
        c.g('cil', q[0], q[2] - 2, q[1], 24, 14, 24, 'd8d0c0', 0, COLIDE, 'granito'); c.g('esf', q[0], q[2] + 10, q[1], 18, 12, 18, 'c8c0b0')
    for k in range(8):   # bandeirolas de São João por cima da estrada
        i = int(c.N * (0.08 + k * 0.11))
        a = c.lado(i, -c.W[i] - 2); b = c.lado(i, c.W[i] + 2)
        bandeirolas(c, (a[0], a[2]), (b[0], b[2]), c.P[i, 1] + 6.5)
    c.gravar(camadas=['relva', 'rk_terra', 'rk_calcada', 'rk_areia'], estrada='rk_estrada_calcada', ceuHdri='kloofendal')


def favela():
    c = Cena('ITM_Favela', 12)
    # Pão de Açúcar e Morro da Urca no mar (z = -260) com o bondinho
    xp, zp = 140.0, -300.0
    c.g('esf', xp, -20, zp, 70, 150, 64, '6f6a5e'); c.g('esf', xp - 4, 60, zp + 4, 44, 50, 40, '4f7a3a')
    c.g('esf', xp - 110, -10, zp + 20, 80, 70, 70, '6a6658'); c.g('esf', xp - 110, 34, zp + 20, 60, 30, 54, '4f7a3a')
    cabo(c, (xp - 110, 62, zp + 20), (xp, 118, zp), '202020', 0.25)
    c.g('caixa', xp - 55, 86, zp + 10, 3.2, 2.8, 4.2, 'e8e8e8'); c.g('caixa', xp - 55, 87.2, zp + 10.1, 3.3, 0.6, 4.3, 'e63946')
    # Cristo Redentor no Corcovado (lá ao fundo, a norte)
    cx, cz = -60.0, 330.0
    c.g('esf', cx, -30, cz, 160, 190, 130, '5f6a4a'); c.g('caixa', cx, 150, cz, 8, 8, 8, 'd8d2c4')
    c.g('caixa', cx, 158, cz, 6, 26, 5, 'ece8de'); c.g('caixa', cx, 178, cz, 28, 3.2, 3.4, 'ece8de'); c.g('esf', cx, 184, cz, 4, 4.4, 4, 'ece8de')
    c.luz(cx, 170, cz + 20, 90, 1.2, 'fff4d8')
    # calçadão: quiosques, guarda-sóis, redes de vólei e postos de salva-vidas na areia
    def quiosque(x, z, y):
        c.g('caixa', x, y, z, 4, 3, 4, '2f8a4a'); c.g('pir', x, y + 3, z, 5.4, 1.8, 5.4, 'f4f4f4')
        c.g('caixa', x, y + 1.6, z + 2.05, 3.2, 0.8, 0.1, 'ffd23f', 0, BRILHA)
    def guarda_sol(x, z, y):
        c.g('cil', x, y, z, 0.12, 2.4, 0.12, 'e8e8e8'); c.g('cone', x, y + 2.2, z, 3.4, 0.9, 3.4, c.rng.choice(['e63946', 'ffd23f', '2f6bea', 'ff7ab8', '3bb84a']))
    praia = (-200, -250, 160, -150)
    c.espalhar(10, 4, praia, quiosque, folga=3)
    c.espalhar(80, 2, praia, guarda_sol, folga=1)
    for k in range(3):
        q = sitio(c, -120 + k * 90, -200, 6)
        if q:
            for dx in (-4.5, 4.5): c.g('cil', q[0] + dx, q[2], q[1], 0.15, 2.5, 0.15, 'f4f4f4')
            c.g('caixa', q[0], q[2] + 1.6, q[1], 9, 0.9, 0.05, 'f4f4f4')
    for k in range(4):   # postos de salva-vidas (o famoso Posto 6)
        q = sitio(c, -170 + k * 100, -235, 4)
        if q:
            for dx in (-1.2, 1.2): c.g('cil', q[0] + dx, q[2], q[1], 0.25, 4, 0.25, 'f4f4f4')
            c.g('caixa', q[0], q[2] + 4, q[1], 3.6, 3, 3.6, 'e63946'); c.g('caixa', q[0], q[2] + 7, q[1], 4, 0.4, 4, 'f4f4f4')
    palmeiras(c, 60, praia)
    c.gravar(camadas=['relva', 'rk_terra', 'calcada_ondas', 'rk_areia'], estrada='rk_estrada_asfalto', ceuHdri='kloofendal')


def colgaia():
    c = Cena('ITM_Colgaia', 13)
    area = c.limites(40)
    def autocarro(x, z, y):
        yaw = c.rng.choice((0, 90, 180, 270))
        c.g('caixa', x, y + 0.6, z, 2.6, 3.0, 11, 'ffc61a', yaw, COLIDE); c.g('caixa', x, y + 2.2, z, 2.65, 1.0, 9.8, '2a3a4a', yaw)
        for t in (-3.6, 3.6):
            c.g('cilh', x + math.sin(math.radians(yaw)) * t, y + 0.5, z + math.cos(math.radians(yaw)) * t, 1.1, 1.1, 2.8, '202020', yaw + 90)
    c.espalhar(3, 8, area, autocarro, folga=4)
    def campo_basquete(x, z, y):
        c.g('caixa', x, y + 0.02, z, 15, 0.06, 28, 'c8553a'); c.g('caixa', x, y + 0.04, z, 14, 0.06, 0.15, 'f4f4f4')
        for s in (-1, 1):
            c.g('cil', x, y, z + s * 13, 0.2, 3.6, 0.2, '3a3f46'); c.g('caixa', x, y + 3.6, z + s * 12.7, 1.8, 1.1, 0.1, 'f4f4f4')
            c.g('cil', x, y + 3.2, z + s * 12.2, 0.5, 0.06, 0.5, 'ff6a1a')
    c.espalhar(1, 16, area, campo_basquete, folga=4)
    def mesa(x, z, y):
        c.g('caixa', x, y + 0.75, z, 1.8, 0.1, 0.9, '8a5a32'); c.g('caixa', x, y + 0.42, z + 0.75, 1.8, 0.08, 0.35, '8a5a32'); c.g('caixa', x, y + 0.42, z - 0.75, 1.8, 0.08, 0.35, '8a5a32')
        for dx in (-0.7, 0.7): c.g('caixa', x + dx, y, z, 0.12, 0.75, 0.12, '5a3a22')
    c.espalhar(14, 2, area, mesa, folga=2)
    def bicicletas(x, z, y):
        for k in range(6):
            c.g('cilh', x + k * 0.8, y + 0.45, z, 0.9, 0.9, 0.06, c.rng.choice(['e63946', '2f6bea', '1a1a1a', '3bb84a']), 90)
        c.g('caixa', x + 2, y + 0.4, z, 5.6, 0.08, 0.3, '9aa0aa')
    c.espalhar(4, 4, area, bicicletas, folga=2)
    q = sitio(c, *centro(c), 6)
    if q:   # mastros com as bandeiras de Portugal, da UE e do colégio
        for k, (a, b) in enumerate((('006600', 'ff0000'), ('003399', '003399'), ('1f3a8a', 'ffd23f'))):
            x = q[0] + (k - 1) * 3
            c.g('cil', x, q[2], q[1], 0.15, 10, 0.15, 'e8e8e8')
            c.g('caixa', x + 0.9, q[2] + 8.6, q[1], 1.8, 1.2, 0.05, a); c.g('caixa', x + 1.4, q[2] + 8.6, q[1] + 0.01, 0.9, 1.2, 0.05, b)
    c.espalhar(40, 3, area, lambda x, z, y: arvore(c, x, z, y, c.rng.uniform(0.8, 1.2)), folga=2)
    c.gravar(camadas=['relva', 'rk_asfalto', 'rk_calcada', 'rk_betao'], estrada='rk_estrada_asfalto', ceuHdri='kloofendal')


def monaco():
    c = Cena('ITM_Monaco', 14)
    # Le Rocher com o Palácio do Príncipe (fachada ocre, ameias, torre do relógio) por cima do mar
    x, z = -150.0, -200.0
    c.g('esf', x, -30, z, 120, 70, 90, '9a8a70')
    c.g('caixa', x, 26, z, 70, 14, 30, 'e8c898', 0, 0, 'fachada')
    for k in range(18): c.g('caixa', x - 34 + k * 4, 40, z + 15, 2, 2, 1, 'e8c898')
    c.g('caixa', x + 30, 26, z, 8, 26, 8, 'e8c898'); c.g('pir', x + 30, 52, z, 9, 6, 9, 'b5482e')
    c.g('caixa', x, 28, z + 15.2, 6, 4, 0.2, 'c8102e')
    # bancadas do Grande Prémio na reta da meta
    for f in (0.02, 0.5):
        i = int(c.N * f); lat = c.W[i] + 9
        for l in (-1, 1):
            q = c.lado(i, l * lat)
            if c.livre(q[0], q[2], 12, 1): c.ocupar(q[0], q[2], 12); bancada(c, q[0], q[2], c.chao(q[0], q[2]), c.yaw[i] + (90 if l > 0 else -90) - 90, 30, 7)
    # iates no porto Hércules (espelho de água em (18, -90))
    for k in range(10):
        px, pz = 18 + c.rng.uniform(-38, 38), -90 + c.rng.uniform(-14, 14); L = c.rng.uniform(10, 22)
        c.g('caixa', px, -0.6, pz, L * 0.3, 2.2, L, 'f8f8f8', 90); c.g('caixa', px, 1.6, pz, L * 0.22, 1.6, L * 0.45, '1a2a44', 90)
    # Hotel Fairmont (curva do gancho): prédio largo e branco com varandas
    q = sitio(c, *borda(c, 40, 0.6), 26)
    if q: predio(c, q[0], q[1], q[2], 50, 24, 22, 'f4efe4', 30, 'cfe8ff', varandas=True)
    palmeiras(c, 50, c.limites(40), perto=30)
    c.gravar(camadas=['relva', 'rk_calcada', 'rk_betao', 'rk_areia'], estrada='rk_estrada_asfalto', ceuHdri='kloofendal')


def canyon():
    c = Cena('ITM_Canyon', 15)
    area = c.limites(40)
    def deposito(x, z, y):   # depósito de água do comboio
        for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)): c.g('caixa', x + dx, y, z + dz, 0.4, 8, 0.4, '6b4a2a')
        c.g('cil', x, y + 8, z, 6, 5, 6, '8a5a32'); c.g('cone', x, y + 13, z, 7, 2.4, 7, '5a3a22')
    c.espalhar(3, 5, area, deposito, folga=3)
    c.espalhar(4, 4, area, lambda x, z, y: moinho(c, x, z, y, c.rng.uniform(0, 360), 0.8, 'b89a6a'), folga=3)
    def saloon(x, z, y):
        yaw = c.rng.uniform(0, 360)
        c.g('caixa', x, y - 1, z, 14, 8, 10, 'a8703a', yaw, COLIDE, 'madeira'); c.g('caixa', x, y + 7, z, 14, 3.5, 0.4, 'c8884a', yaw)
        c.g('caixa', x, y + 3, z, 14, 0.3, 13, '6b4a2a', yaw)
    c.espalhar(3, 9, area, saloon, folga=4)
    def carroca(x, z, y):
        yaw = c.rng.uniform(0, 360)
        c.g('caixa', x, y + 1, z, 2.4, 1, 5, '8a5a32', yaw); c.g('cilh', x, y + 2, z, 2.6, 3, 4.6, 'f0e8d8', yaw)
        for t in (-1.8, 1.8): c.g('cilh', x + math.sin(math.radians(yaw)) * t, y + 0.8, z + math.cos(math.radians(yaw)) * t, 1.6, 1.6, 2.8, '5a3a22', yaw + 90)
    c.espalhar(6, 4, area, carroca, folga=3)
    c.espalhar(10, 2, area, lambda x, z, y: c.g('esf', x, y, z, 1.2, 0.8, 1.6, 'f0e8d8'), folga=1)   # caveiras de vaca
    c.gravar(camadas=['areia_deserto', 'rk_terra', 'rk_rocha', 'pedra_areia'], estrada='rk_estrada_terra', ceuHdri='kloofendal')


def arena():
    c = Cena('ITM_Arena', 16)
    # o estádio já está construído à volta da pista (bancadas, cobertura, luzes): aqui só mudam as texturas
    c.gravar(camadas=['relva', 'rk_betao', 'rk_calcada', 'rk_betao'], estrada='rk_estrada_asfalto', ceuHdri='kloofendal')


def natal():
    c = Cena('ITM_Natal', 17)
    # aurora boreal: fitas verdes e roxas muito altas, a ondular
    cx, cz = centro(c)
    for f in range(3):
        for k in range(60):
            t = k / 59.0
            x = cx - 300 + 600 * t; z = cz + 260 + f * 40 + math.sin(t * 9 + f) * 30
            c.g('caixa', x, 120 + f * 12 + math.sin(t * 5) * 8, z, 11, 26 - f * 6, 0.5, ('4affb0', '7a5cff', '3ad8ff')[f], math.sin(t * 9 + f) * 25, BRILHA)
    # linha do Círculo Polar Ártico e o correio do Pai Natal
    i = int(c.N * 0.4)
    a, b = c.lado(i, -c.W[i] - 1), c.lado(i, c.W[i] + 1)
    for p in (a, b):
        c.g('cil', p[0], c.chao(p[0], p[2]), p[2], 0.4, 6, 0.4, 'f4f4f4'); c.g('caixa', p[0], c.chao(p[0], p[2]) + 5.2, p[2], 4, 1.2, 0.15, '1f5fae', c.yaw[i])
    q = sitio(c, cx, cz, 10)
    if q:
        c.g('caixa', q[0], q[2] - 2, q[1], 16, 9, 11, '8a4a2a', 0, COLIDE, 'madeira'); c.g('pir', q[0], q[2] + 7, q[1], 18, 6, 13, 'f4f8fc')
        c.g('caixa', q[0], q[2] + 3, q[1] + 5.7, 8, 1.4, 0.15, 'e63946', 0, BRILHA)
    def rena(x, z, y):
        yaw = c.rng.uniform(0, 360)
        c.g('caixa', x, y + 1.0, z, 0.9, 1.0, 2.2, '8a5a32', yaw); c.g('caixa', x, y + 1.9, z + 0.9, 0.6, 0.8, 0.6, '8a5a32', yaw)
        for dx in (-0.3, 0.3): c.g('cone', x + dx, y + 2.4, z + 0.9, 0.15, 0.9, 0.15, 'e8d8b8')
        c.g('esf', x, y + 1.9, z + 1.3, 0.25, 0.25, 0.25, 'e63946', 0, BRILHA)
    c.espalhar(16, 2, c.limites(40), rena, folga=2)
    def iglu(x, z, y):
        c.g('esf', x, y - 2, z, 8, 7, 8, 'eaf2ff'); c.g('cilh', x, y, z + 3.6, 2.4, 2.4, 2.4, 'eaf2ff')
    c.espalhar(6, 5, c.limites(40), iglu, folga=3)
    c.gravar(camadas=['neve', 'gelo', 'neve', 'rk_terra'], estrada='rk_estrada_asfalto')


def galactico():
    c = Cena('ITM_Galactico', 18)
    cx, cz = centro(c)
    for k, (ang, raio, cor, anel) in enumerate(((30, 90, 'c8783a', 'e8c89a'), (150, 50, '3a7ad8', None), (260, 140, '8a4ac8', 'c8a8ff'))):
        x, z = cx + math.cos(math.radians(ang)) * 700, cz + math.sin(math.radians(ang)) * 700
        c.g('esf', x, 120 + k * 60, z, raio, raio, raio, cor)
        if anel: c.g('cil', x, 120 + k * 60 + raio * 0.45, z, raio * 1.9, 0.6, raio * 1.9, anel, 20)
    # estação espacial em anel (a rodar)
    for k in range(24):
        a = k * 15
        c.g('caixa', cx + math.cos(math.radians(a)) * 60, 90, cz + math.sin(math.radians(a)) * 60, 16, 5, 6, 'c8ccd4', -a, RODA_Y)
    c.g('cil', cx, 80, cz, 10, 22, 10, 'a8b0bc')
    def satelite(x, z, y):
        c.g('caixa', x, y + 18, z, 3, 3, 3, 'd8d8d8')
        for s in (-1, 1): c.g('caixa', x + s * 5, y + 19, z, 6, 0.2, 2.4, '2a4aa8', 0, METAL)
    c.espalhar(8, 6, c.limites(30), satelite, folga=3)
    c.gravar()


def batalha():
    c = Cena('ITM_Batalha', 19)
    area = c.limites(40)
    q = sitio(c, *borda(c, 200, 0.8), 40)
    if q:   # vulcão a deitar lava
        c.g('cone', q[0], q[2] - 4, q[1], 110, 70, 110, '3a2a28'); c.g('cil', q[0], q[2] + 64, q[1], 22, 2, 22, 'ff5a14', 0, BRILHA)
        for k in range(6):
            a = k * 60
            c.g('caixa', q[0] + math.cos(math.radians(a)) * 30, q[2] + 30, q[1] + math.sin(math.radians(a)) * 30, 3, 40, 2, 'ff7a1a', -a, BRILHA)
        c.luz(q[0], q[2] + 70, q[1], 120, 2.0, 'ff6a20')
    def esqueleto(x, z, y):   # esqueleto de dinossauro no chão
        yaw = c.rng.uniform(0, 360)
        for k in range(10):
            t = k - 5
            c.g('caixa', x + math.sin(math.radians(yaw)) * t * 1.6, y + 0.3, z + math.cos(math.radians(yaw)) * t * 1.6, 3.2 - abs(t) * 0.3, 0.3, 0.35, 'f0e8d8', yaw)
        c.g('esf', x + math.sin(math.radians(yaw)) * 9, y + 0.6, z + math.cos(math.radians(yaw)) * 9, 2.2, 1.6, 3, 'f0e8d8', yaw)
    c.espalhar(5, 9, area, esqueleto, folga=3)
    def tenda(x, z, y, cor):
        c.g('pir', x, y, z, 7, 4.5, 7, cor); c.g('cil', x, y, z, 0.15, 8, 0.15, '4a3a2a'); c.g('caixa', x + 0.9, y + 7, z, 1.8, 1.1, 0.05, cor)
    c.espalhar(8, 5, area, lambda x, z, y: tenda(x, z, y, '2f6bea'), folga=3)
    c.espalhar(8, 5, area, lambda x, z, y: tenda(x, z, y, 'd8321a'), folga=3)
    def sacos(x, z, y):
        yaw = c.rng.uniform(0, 360)
        for k in range(5): c.g('esf', x + math.sin(math.radians(yaw)) * (k - 2) * 1.1, y, z + math.cos(math.radians(yaw)) * (k - 2) * 1.1, 1.2, 0.7, 0.8, 'b8a478', yaw)
    c.espalhar(14, 3, area, sacos, folga=2)
    c.gravar(camadas=['relva_escura', 'rk_terra', 'rocha_vulcanica', 'lama'], estrada='rk_estrada_fissurado')


def mecha():
    c = Cena('ITM_Mecha', 20)
    q = sitio(c, *borda(c, 90, 0.7), 16)
    if q:   # mecha gigante de guarda à base
        x, z, y = q
        for s in (-1, 1):
            c.g('caixa', x + s * 4, y, z, 4, 16, 5, '5a6478', 0, COLIDE); c.g('caixa', x + s * 4, y, z + 1, 5, 3, 7, '3a4458')
            c.g('caixa', x + s * 12, y + 22, z, 4, 14, 4, '5a6478'); c.g('esf', x + s * 12, y + 21, z, 5, 5, 5, 'ffc61a')
        c.g('caixa', x, y + 16, z, 18, 16, 10, '6a7488'); c.g('caixa', x, y + 22, z + 5.1, 6, 3, 0.2, '2fe0ff', 0, BRILHA)
        c.g('caixa', x, y + 32, z, 8, 6, 7, '5a6478'); c.g('caixa', x, y + 34, z + 3.6, 6, 1.2, 0.2, 'ff3a3a', 0, BRILHA)
    def radar(x, z, y):
        c.g('cil', x, y, z, 1.4, 10, 1.4, '9aa0aa'); c.g('cil', x, y + 10, z, 9, 0.8, 9, 'd8dde6', 15, RODA_Y)
    c.espalhar(4, 6, c.limites(40), radar, folga=3)
    def heliporto(x, z, y):
        c.g('cil', x, y, z, 16, 0.3, 16, '3a3f46'); c.g('caixa', x, y + 0.3, z, 1.2, 0.05, 7, 'f4f4f4'); c.g('caixa', x, y + 0.3, z, 5, 0.05, 1.2, 'f4f4f4')
        for k in range(8):
            a = k * 45; c.g('esf', x + math.cos(math.radians(a)) * 7.6, y + 0.3, z + math.sin(math.radians(a)) * 7.6, 0.4, 0.3, 0.4, 'ffd23f', 0, BRILHA)
    c.espalhar(3, 9, c.limites(40), heliporto, folga=3)
    c.gravar(estrada='rk_estrada_betao')


def pizzaria():
    c = Cena('ITM_Pizzaria', 21)
    area = c.limites(20)
    def baloes(x, z, y):
        for k in range(5):
            dx, dz = c.rng.uniform(-1, 1), c.rng.uniform(-1, 1)
            c.g('esf', x + dx, y + 4 + k * 0.3, z + dz, 1.1, 1.3, 1.1, c.rng.choice(['e63946', 'ffd23f', '2f6bea', 'ff7ab8', '3bb84a']))
            c.g('caixa', x + dx * 0.5, y, z + dz * 0.5, 0.03, 4, 0.03, 'f4f4f4')
    c.espalhar(18, 2, area, baloes, folga=1)
    def maquina(x, z, y):
        yaw = c.rng.choice((0, 90, 180, 270))
        c.g('caixa', x, y, z, 1.4, 2.4, 1.2, c.rng.choice(['2a1a4a', '1a3a5a', '4a1a2a']), yaw, COLIDE)
        c.g('caixa', x + math.sin(math.radians(yaw)) * 0.61, y + 1.5, z + math.cos(math.radians(yaw)) * 0.61, 1.0, 0.8, 0.05, c.rng.choice(['3affb0', 'ff3ad8', '3ab8ff']), yaw, BRILHA)
    c.espalhar(16, 1.5, area, maquina, folga=1)
    def caixas_pizza(x, z, y):
        for k in range(c.rng.randint(3, 8)): c.g('caixa', x, y + k * 0.3, z, 1.6, 0.28, 1.6, 'e8d8b8', c.rng.uniform(-8, 8))
    c.espalhar(14, 1.5, area, caixas_pizza, folga=1)
    c.gravar()


def espectro():
    c = Cena('ITM_Espectro', 22)
    area = c.limites(40)
    def torre_gotica(x, z, y):
        h = c.rng.uniform(28, 50)
        c.g('cil', x, y - 2, z, 8, h, 8, '2a2430', 0, COLIDE, 'pedra_castelo'); c.g('cone', x, y + h - 2, z, 10, 14, 10, '1a1420')
        for k in range(3): c.g('caixa', x, y + 8 + k * 9, z + 4.05, 1.4, 3, 0.2, 'b04bff', 0, BRILHA)
    c.espalhar(10, 6, area, torre_gotica, folga=4)
    def cristal(x, z, y):
        for k in range(4):
            c.g('cone', x + c.rng.uniform(-2, 2), y - 1, z + c.rng.uniform(-2, 2), 2.4, c.rng.uniform(5, 12), 2.4, c.rng.choice(['b04bff', 'ff3ad8', '6a3aff']), c.rng.uniform(0, 90), BRILHA)
    c.espalhar(30, 3, area, cristal, folga=2)
    def pedra_flutuante(x, z, y):
        h = c.rng.uniform(14, 30)
        c.g('esf', x, y + h, z, 6, 4, 6, '3a3040', 0, RODA_Y); c.g('cone', x, y + h - 3.2, z, 5, -5, 5, '3a3040', 0, RODA_Y)
        c.g('caixa', x, y + h + 1.2, z, 2.4, 0.2, 2.4, 'c77dff', 45, BRILHA | RODA_Y)
    c.espalhar(14, 4, area, pedra_flutuante, folga=2)
    c.gravar(camadas=['rocha_vulcanica', 'rk_terra', 'rk_betao', 'lama'], estrada='rk_estrada_fissurado')


# ================================================================== mapas A-B (só texturas e alguns marcos ao longo da descida)
def ab_generico(nome, seed, camadas=None, estrada='rk_estrada_asfalto', hdri=None, extra_fn=None):
    c = Cena(nome, seed)
    if extra_fn: extra_fn(c)
    kw = dict(estrada=estrada)
    if camadas: kw['camadas'] = camadas
    if hdri: kw['ceuHdri'] = hdri
    c.gravar(**kw)


def portoab_extra(c):
    i = int(c.fim * 0.9)
    q = c.lado(i, c.W[i] + 70)
    ponte_ferro(c, q[0], q[2], c.yaw[i] + 90, 90, 28, 9, y0=c.P[i, 1] - 10)
    def azulejos(x, z, y, i_, l):
        c.g('caixa:azulejo', x, y - 0.5, z, 0.4, 3.2, 9, 'ffffff', c.yaw[i_])
    c.ao_longo(60, 3.0, azulejos, desde=0.1, ate=0.8)


def descida_extra(c):
    def hortensias(x, z, y, i_, l):
        for k in range(4):
            c.g('esf', x + c.rng.uniform(-1, 1), y, z + c.rng.uniform(-1, 1), 1.6, 1.3, 1.6, c.rng.choice(['5a7af0', '8a6ae8', '6aa0ff', 'c890e8']))
    c.ao_longo(9, 1.5, hortensias, desde=0.02, ate=0.95)
    def vaca(x, z, y):
        yaw = c.rng.uniform(0, 360)
        c.g('caixa', x, y + 0.8, z, 1.1, 1.0, 2.2, 'f4f4f4', yaw); c.g('caixa', x, y + 1.1, z + 0.4, 0.6, 0.5, 0.7, '1a1a1a', yaw)
        c.g('caixa', x + math.sin(math.radians(yaw)) * 1.3, y + 1.5, z + math.cos(math.radians(yaw)) * 1.3, 0.6, 0.6, 0.7, 'f4f4f4', yaw)
        for dx in (-0.35, 0.35):
            for dz in (-0.8, 0.8): c.g('caixa', x + dx, y, z + dz, 0.2, 0.8, 0.2, 'f4f4f4', yaw)
    c.espalhar(40, 2.5, c.limites(60), vaca, folga=2, perto=60)
    c.espalhar(5, 6, c.limites(60), lambda x, z, y: moinho(c, x, z, y, c.rng.uniform(0, 360)), folga=3, perto=80)


def canyonab_extra(c):
    c.espalhar(6, 4, c.limites(60), lambda x, z, y: moinho(c, x, z, y, c.rng.uniform(0, 360), 0.8, 'b89a6a'), folga=3, perto=70)


def monacoab_extra(c):
    i = int(c.fim * 0.96)
    for l in (-1, 1):
        q = c.lado(i, l * (c.W[i] + 9))
        if c.livre(q[0], q[2], 12, 1): bancada(c, q[0], q[2], c.chao(q[0], q[2]), c.yaw[i] + (90 if l > 0 else -90) - 90, 30, 6)


def rioab_extra(c):
    s0 = c.P[0]
    c.g('esf', s0[0] - 40, s0[1] - 60, s0[2] - 60, 90, 70, 80, '5f6a4a')
    c.g('caixa', s0[0] - 40, s0[1] + 8, s0[2] - 60, 6, 6, 6, 'd8d2c4'); c.g('caixa', s0[0] - 40, s0[1] + 14, s0[2] - 60, 5, 22, 4, 'ece8de')
    c.g('caixa', s0[0] - 40, s0[1] + 31, s0[2] - 60, 24, 3, 3, 'ece8de'); c.luz(s0[0] - 40, s0[1] + 30, s0[2] - 45, 80, 1.6, 'fff4d8')


MAPAS = dict(porto=porto, favela=favela, colgaia=colgaia, monaco=monaco, canyon=canyon, arena=arena, natal=natal, galactico=galactico,
             batalha=batalha, mecha=mecha, pizzaria=pizzaria, espectro=espectro,
             portoab=lambda: ab_generico('ITM_PortoAB', 31, ['relva', 'rk_calcada', 'granito', 'rk_areia'], 'rk_estrada_calcada', None, portoab_extra),
             rioab=lambda: ab_generico('ITM_RioAB', 32, ['relva', 'rk_terra', 'calcada_ondas', 'rk_areia'], 'rk_estrada_asfalto', None, rioab_extra),
             descida=lambda: ab_generico('ITM_Descida', 33, ['relva', 'rk_terra', 'granito', 'rk_areia'], 'rk_estrada_asfalto', None, descida_extra),
             canyonab=lambda: ab_generico('ITM_CanyonAB', 34, ['areia_deserto', 'rk_terra', 'rk_rocha', 'pedra_areia'], 'rk_estrada_terra', 'kloofendal', canyonab_extra),
             monacoab=lambda: ab_generico('ITM_MonacoAB', 35, ['relva', 'rk_calcada', 'pedra_areia', 'rk_areia'], 'rk_estrada_asfalto', None, monacoab_extra),
             espectroab=lambda: ab_generico('ITM_EspectroAB', 36, None, 'rk_estrada_fissurado'))

if __name__ == '__main__':
    for n in (sys.argv[1:] or list(MAPAS)): MAPAS[n]()
