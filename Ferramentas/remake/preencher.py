"""REMAKE (18/12/2026) — PREENCHER: nenhum canto vazio em nenhum mapa.

Corre POR CIMA dos JSON (depois de mapas_remodel.py / mapas_novos_remake.py). Divide a zona à volta da estrada em
quadrados de 12 m e, onde não houver nada, põe um conjunto de peças do tema do mapa (bermas, quarteirões, árvores,
rochas, adereços com referências reais). As peças ficam marcadas com "rkp" e são tiradas antes de voltar a pôr, por isso
pode-se correr as vezes que for preciso:  python3 Ferramentas/remake/preencher.py [ITM_Mapa ...]

Anéis à volta da estrada:  berma (até 16 m da borda) · perto (16–60 m) · longe (60–150 m; nos A-B até 45 m, por causa
das paredes do desfiladeiro, que tapam o resto).
"""
import json, math, os, random, sys, zlib
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(__file__))
from kit_remake import Cena, PASTA, BRILHA, COLIDE, METAL, RODA_Y, predio, arvore, pinheiro, bandeirolas, cabo, hexi

TUNEL, INTERIOR, INTERIOR2 = 16, 64, 128


class Pre(Cena):
    def __init__(s, nome, seed=5):
        super().__init__(nome, seed)
        todos = json.load(open(s.caminho))['objs']
        s.d['objs'] = [o for o in todos if not o.get('rkp')]
        s.flags = s.d.get('flags') or [0] * s.N
        s.mar = [o for o in s.d['objs'] if o['t'] in ('mar', 'mar_verde')]
        pts, raios = [], []
        for o in s.d['objs']:
            if o['t'] in ('moeda', 'caixa', 'g_luz', 'mar', 'mar_verde'): continue
            sc = o.get('s') or [1, 1, 1]
            r = max(1.2, 0.5 * max(abs(sc[0]), abs(sc[2]) if len(sc) > 2 else 1)) if o['t'].startswith('g_') else 3.0
            pts.append((o['p'][0], o['p'][2])); raios.append(min(r, 40))
        s.obj_arv = cKDTree(np.array(pts)) if pts else None
        s.obj_r = np.array(raios)
        s.n_novas = 0

    def add(s, t, p, r=0.0, sz=(1, 1, 1), c=0):
        s.d['objs'].append(dict(t=t, p=[round(float(v), 3) for v in p], r=round(float(r), 2), s=[round(float(v), 3) for v in sz], c=int(c), rkp=1))
        s.n_novas += 1

    def tem_algo(s, x, z, raio):
        if s.obj_arv is None: return False
        for k in s.obj_arv.query_ball_point([x, z], raio + 40):
            q = s.obj_arv.data[k]
            if (q[0] - x) ** 2 + (q[1] - z) ** 2 < (raio + s.obj_r[k]) ** 2: return True
        return False

    def na_agua(s, x, z):
        for o in s.mar:
            sx, sz = o['s'][0], o['s'][2]; a = math.radians(-o.get('r', 0))
            dx, dz = x - o['p'][0], z - o['p'][2]
            lx, lz = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
            if abs(lx) < sx / 2 + 3 and abs(lz) < sz / 2 + 3: return True
        return False

    def inclinacao(s, x, z):
        h = [s.chao(x + dx, z + dz) for dx, dz in ((4, 0), (-4, 0), (0, 4), (0, -4))]
        return max(abs(h[0] - h[1]), abs(h[2] - h[3])) / 8.0

    def gravar_pre(s):
        json.dump(s.d, open(s.caminho, 'w'), ensure_ascii=False)
        print(s.nome, '·', s.n_novas, 'peças de preenchimento ·', len(s.d['objs']), 'no total')


# ============================================================== peças comuns
def caixa(c, x, y, z, sx, sy, sz, cor, yaw=0, f=0, tex=None): c.g('caixa', x, y, z, sx, sy, sz, cor, yaw, f, tex)
def rot(dx, dz, yaw):
    a = math.radians(yaw); return dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)
def em(x, z, yaw, dx, dz):
    rx, rz = rot(dx, dz, yaw); return x + rx, z + rz

def banco(c, x, z, y, yaw, cor='7a5230'):
    for k in (-1, 1): caixa(c, *em(x, z, yaw, k * 0.8, 0)[:1], y, em(x, z, yaw, k * 0.8, 0)[1], 0.12, 0.45, 0.5, '2b2b2b', yaw)
    caixa(c, x, y + 0.45, z, 1.9, 0.08, 0.55, cor, yaw)
    bx, bz = em(x, z, yaw, 0, -0.25); caixa(c, bx, y + 0.5, bz, 1.9, 0.45, 0.08, cor, yaw)

def arbusto(c, x, z, y, k=1.0, cor='3f7f2e'):
    c.g('esf', x, y - 0.2, z, 1.8 * k, 1.3 * k, 1.8 * k, cor)
    c.g('esf', x + 0.6 * k, y - 0.1, z + 0.3 * k, 1.2 * k, 1.0 * k, 1.2 * k, cor)

def rocha(c, x, z, y, k=1.0, cor='7d7770', tex='rk_rocha'):
    c.g('esf', x, y - 0.6 * k, z, 3.2 * k, 2.2 * k, 2.6 * k, cor, c.rng.uniform(0, 360), 0, tex)
    c.g('esf', x + 1.3 * k, y - 0.4 * k, z + 0.6 * k, 1.8 * k, 1.4 * k, 1.6 * k, cor, c.rng.uniform(0, 360), 0, tex)

def poste(c, x, z, y, yaw, cor_luz='fff1c4', alt=6.5):
    c.g('cil', x, y, z, 0.18, alt, 0.18, '3a3d42', 0, METAL)
    lx, lz = em(x, z, yaw, 0, 0.9)
    caixa(c, lx, y + alt - 0.1, lz, 0.3, 0.12, 1.8, '3a3d42', yaw, METAL)
    lx, lz = em(x, z, yaw, 0, 1.6)
    caixa(c, lx, y + alt - 0.3, lz, 0.4, 0.15, 0.6, cor_luz, yaw, BRILHA)

def caixote_lixo(c, x, z, y, cor='2f6b3a'): c.g('cil', x, y, z, 0.7, 1.1, 0.7, cor); c.g('cil', x, y + 1.1, z, 0.75, 0.08, 0.75, '222222')

def vedacao(c, x, z, y, yaw, comp=10, cor='5a5f66', alt=1.2):
    n = int(comp / 2.5)
    for k in range(n + 1):
        px, pz = em(x, z, yaw, (k - n / 2) * 2.5, 0); c.g('cil', px, y, pz, 0.1, alt, 0.1, cor, 0, METAL)
    caixa(c, x, y + alt - 0.15, z, comp, 0.08, 0.08, cor, yaw, METAL); caixa(c, x, y + alt * 0.45, z, comp, 0.06, 0.06, cor, yaw, METAL)

def placa(c, x, z, y, yaw, cor='1f5fb4', tex=None):
    c.g('cil', x, y, z, 0.1, 2.6, 0.1, '9aa0a6', 0, METAL); caixa(c, x, y + 2.1, z, 1.4, 0.9, 0.06, cor, yaw, 0, tex)

def carro(c, x, z, y, yaw): c.add('carro', (x, y, z), yaw, (1, 1, 1), c.rng.randrange(0, 8))

def casa(c, x, z, y, yaw, larg, alt, fundo, cor, telhado=True, janela='ffe9a8', porta='5a3a22', varandas=False, brilho=False):
    predio(c, x, z, y, larg, alt, fundo, cor, yaw, janela=janela, brilho=brilho, telhado='pir' if telhado else None, varandas=varandas)
    px, pz = em(x, z, yaw, 0, fundo / 2 + 0.05); caixa(c, px, y, pz, 1.1, 2.2, 0.12, porta, yaw)

def arvore_morta(c, x, z, y, k=1.0, cor='4a3a2c'):
    c.g('cil', x, y, z, 0.5 * k, 5 * k, 0.5 * k, cor)
    for j in range(4):
        a = c.rng.uniform(0, 360); bx, bz = em(x, z, a, 0, 1.0 * k)
        caixa(c, bx, y + (2.5 + j * 0.7) * k, bz, 0.18 * k, 0.18 * k, 2.2 * k, cor, a)

def cacto(c, x, z, y, k=1.0):
    v = '3e7d3a'; c.g('cil', x, y, z, 0.6 * k, 4.2 * k, 0.6 * k, v)
    for s in (-1, 1):
        ax, az = em(x, z, 0, s * 0.8 * k, 0); caixa(c, ax, y + (1.6 + (s + 1) * 0.4) * k, az, 1.0 * k, 0.4 * k, 0.4 * k, v)
        bx, bz = em(x, z, 0, s * 1.2 * k, 0); c.g('cil', bx, y + (1.6 + (s + 1) * 0.4) * k, bz, 0.4 * k, 1.6 * k, 0.4 * k, v)

def cristal(c, x, z, y, k=1.0, cor='9b5cff'):
    for j in range(3):
        a = c.rng.uniform(0, 360); px, pz = em(x, z, a, 0, 0.8 * k * j)
        c.g('pir', px, y - 0.2, pz, 1.0 * k, (3.5 - j) * k * c.rng.uniform(0.8, 1.4), 1.0 * k, cor, a, BRILHA)

def lapide(c, x, z, y, yaw):
    caixa(c, x, y, z, 0.9, 1.2, 0.22, '6d6a70', yaw, 0, 'granito'); c.g('cilh', x, y + 1.0, z, 0.9, 0.4, 0.22, '6d6a70', yaw)

def lanterna_verm(c, x, z, y): c.g('esf', x, y, z, 0.7, 0.9, 0.7, 'e8262c', 0, BRILHA); c.g('cil', x, y + 0.85, z, 0.3, 0.1, 0.3, '1a1a1a')

def contentor(c, x, z, y, yaw, cor):
    caixa(c, x, y, z, 6.1, 2.6, 2.45, cor, yaw, METAL)
    for k in range(-5, 6, 2):
        px, pz = em(x, z, yaw, k * 0.55, 1.24); caixa(c, px, y + 0.1, pz, 0.08, 2.4, 0.04, '222222', yaw)

def tenda_mercado(c, x, z, y, yaw, cor):
    for dx in (-1.3, 1.3):
        for dz in (-1, 1):
            px, pz = em(x, z, yaw, dx, dz); c.g('cil', px, y, pz, 0.08, 2.3, 0.08, 'cccccc', 0, METAL)
    c.g('pir', x, y + 2.3, z, 3.2, 0.9, 2.6, cor, yaw)
    caixa(c, x, y, z, 2.6, 0.9, 1.6, 'c9a26b', yaw)
    for k in range(5):
        px, pz = em(x, z, yaw, -1 + k * 0.5, 0); caixa(c, px, y + 0.9, pz, 0.4, 0.3, 1.3, c.rng.choice(('e63946', 'ffd23f', '2f6bea', '3bb84a', 'ff8a1f', 'ff6bf2')), yaw)

def pagode(c, x, z, y, yaw, k=1.0):
    alt = y
    for j in range(4):
        L = (7 - j * 1.4) * k
        caixa(c, x, alt, z, L * 0.7, 2.6 * k, L * 0.7, 'a8271e', yaw)
        c.g('pir', x, alt + 2.6 * k, z, L * 1.15, 1.2 * k, L * 1.15, 'd6a93a', yaw)
        alt += 3.8 * k
    c.g('cil', x, alt, z, 0.2, 3 * k, 0.2, 'd6a93a', 0, METAL)

def poste_japones(c, x, z, y, yaw):
    c.g('cil', x, y, z, 0.32, 9, 0.32, '8a8378'); caixa(c, x, y + 8.2, z, 2.0, 0.15, 0.15, '6b6258', yaw)
    c.g('cil', *em(x, z, yaw, 0.6, 0)[:1], y + 7.3, em(x, z, yaw, 0.6, 0)[1], 0.5, 0.9, 0.5, '9aa0a6', 0, METAL)

def maquina_venda(c, x, z, y, yaw, cor='e8262c'):
    caixa(c, x, y, z, 1.0, 1.9, 0.8, cor, yaw)
    fx, fz = em(x, z, yaw, 0, 0.41); caixa(c, fx, y + 0.9, fz, 0.8, 0.8, 0.02, 'e6f6ff', yaw, BRILHA)

def letreiro(c, x, z, y, yaw, cor): caixa(c, x, y, z, 0.25, 3.5, 1.0, cor, yaw + 90, BRILHA)

def bandeiras_oracao(c, x, z, y, yaw):
    a = em(x, z, yaw, -6, 0); b = em(x, z, yaw, 6, 0)
    for p in (a, b): c.g('cil', p[0], y, p[1], 0.12, 4.5, 0.12, '6b4a2b')
    bandeirolas(c, a, b, y + 4.3, ('2f6bea', 'ffffff', 'e63946', '3bb84a', 'ffd23f'), 12)

def tumulo_dino(c, x, z, y, yaw):
    for j in range(6):
        px, pz = em(x, z, yaw, (j - 2.5) * 1.1, 0); c.g('cilh', px, y + 0.6 + 0.4 * math.sin(j), pz, 0.25, 1.8 - abs(j - 2.5) * 0.2, 0.25, 'ece3c8', yaw + 90)
    c.g('esf', *em(x, z, yaw, 3.8, 0)[:1], y, em(x, z, yaw, 3.8, 0)[1], 1.6, 1.1, 1.2, 'ece3c8', yaw)

def poca_lava(c, x, z, y, k=1.0):
    c.g('cil', x, y - 0.3, z, 5 * k, 0.4, 4 * k, 'ff5a12', c.rng.uniform(0, 360), BRILHA, 'lava')
    rocha(c, x + 2.5 * k, z + 1.5 * k, y, 0.7 * k, '2a2523', 'rocha_vulcanica')

def tanque(c, x, z, y, k=1.0, cor='c9ced3'):
    c.g('cil', x, y, z, 6 * k, 7 * k, 6 * k, cor, 0, METAL); c.g('cil', x, y + 7 * k, z, 6.2 * k, 0.4, 6.2 * k, '6b7077', 0, METAL)
    caixa(c, x + 3 * k, y, z, 0.3, 7.5 * k, 0.6, 'ffd21f', 0, METAL)

def tubos(c, x, z, y, yaw, comp=14):
    for j in range(3):
        px, pz = em(x, z, yaw, 0, j * 1.1); c.g('cilh', px, y + 0.8 + j * 0.2, pz, 0.6, 0.6, comp, ('b0b5bb', 'c0392b', 'e6b422')[j], yaw, METAL)
    for k in (-1, 1):
        px, pz = em(x, z, yaw, k * comp * 0.35, 1.1); caixa(c, px, y, pz, 0.3, 1.2, 3.4, '4a4f55', yaw, METAL)

def palmeira(c, x, z, y, r): c.add('palmeira', (x, y, z), r.uniform(0, 360), (1, r.uniform(0.9, 1.4), 1))


# ============================================================== temas (berma, perto, longe)
CORES_PT = ('f2e6c8', 'd9a26b', 'e8c3a0', 'f4f0e6', 'c9d6df', 'e0b9a4', '9fb7c8', 'e7d7a1')
CORES_RIO = ('ff8fab', 'ffd166', '06d6a0', '118ab2', 'f78c6b', 'c77dff', 'f4f1de', '8ecae6')
CORES_SP = ('8d99ae', 'adb5bd', '6c757d', 'ced4da', 'b08968', '7f8c8d', 'd6ccc2')
CORES_MC = ('f6d7b0', 'f2b5a0', 'fbe7c6', 'f5cac3', 'e9d8a6', 'fff1e6')
CORES_NEON = ('ff2bd6', '00e5ff', 'b14bff', 'ffe600', '2bff88')

def predio_longe(c, x, z, y, larg, alt, fundo, cor, yaw, janela='ffe9a8', brilho=False):
    c.g('caixa', x, y - 4, z, larg, alt + 4, fundo, cor, yaw, COLIDE)
    f = BRILHA if brilho else 0
    for lado in (-1, 1):   # faixas de janelas nas quatro fachadas (2 em cada)
        for k in (-1, 1):
            px, pz = em(x, z, yaw, k * larg * 0.22, lado * (fundo / 2 + 0.05)); c.g('caixa', px, y + 2, pz, larg * 0.26, alt - 4, 0.1, janela, yaw, f)
            px, pz = em(x, z, yaw, lado * (larg / 2 + 0.05), k * fundo * 0.22); c.g('caixa', px, y + 2, pz, 0.1, alt - 4, fundo * 0.26, janela, yaw, f)
    c.g('caixa', x, y + alt, z, larg * 0.5, 2.5, fundo * 0.5, '9aa0a6', yaw)

ROCHA_TEMA = {'canyon': ('b0603a', 'rocha_vermelha'), 'vulcao': ('2a2523', 'rocha_vulcanica'), 'espaco': ('5a4f6e', 'rk_rocha'), 'neve': ('9aa3ad', 'rk_rocha'),
              'himalaia': ('8a8f96', 'rk_rocha'), 'acores': ('3a3a3a', 'rocha_vulcanica'), 'gotico': ('3b3742', 'pedra_castelo'), 'templo': ('d9d4c8', 'granito')}

def tema_de(nome):
    T = {
        'ITM_Porto': 'pt', 'ITM_PortoAB': 'pt', 'ITM_Colgaia': 'pt', 'ITM_FugaAulas': 'pt', 'ITM_CavesGaia': 'pt', 'ITM_Ponte25': 'lisboa',
        'ITM_NeoPorto': 'neo', 'ITM_Favela': 'rio', 'ITM_RioAB': 'rio', 'ITM_Paulista': 'sp', 'ITM_Minhocao': 'sp', 'ITM_Hospital': 'sp',
        'ITM_BolsaCripto': 'cripto', 'ITM_25Marco': 'marco', 'ITM_Liberdade': 'liberdade', 'ITM_ClubeLiteratura': 'japao',
        'ITM_Monaco': 'monaco', 'ITM_MonacoAB': 'monaco', 'ITM_Canyon': 'canyon', 'ITM_CanyonAB': 'canyon', 'ITM_Natal': 'neve',
        'ITM_Evereste': 'himalaia', 'ITM_TemploAura': 'templo', 'ITM_Galactico': 'espaco', 'ITM_Reentrada': 'espaco',
        'ITM_Batalha': 'vulcao', 'ITM_RioLava': 'vulcao', 'ITM_Mecha': 'industria', 'ITM_Autodestruicao': 'industria',
        'ITM_Espectro': 'gotico', 'ITM_EspectroAB': 'gotico', 'ITM_Arena': 'arena', 'ITM_Descida': 'acores', 'ITM_Pizzaria': None,
    }
    return T.get(nome)

def berma(c, tema, x, z, y, yaw, r):
    """peças pequenas junto à estrada (yaw = virado para a estrada)"""
    q = r.random()
    if tema in ('pt', 'lisboa', 'sp', 'hosp', 'cripto', 'marco', 'liberdade', 'japao', 'monaco', 'neo', 'arena'):
        if q < 0.22: poste(c, x, z, y, yaw, '9ff0ff' if tema == 'neo' else 'fff1c4')
        elif q < 0.38: banco(c, x, z, y, yaw); arbusto(c, *em(x, z, yaw, 3, -1), y, 0.7)
        elif q < 0.52: carro(c, x, z, y, yaw + 90)
        elif q < 0.62: caixote_lixo(c, x, z, y, r.choice(('2f6b3a', 'e6b422', '2a5ea8')))
        elif q < 0.72: placa(c, x, z, y, yaw, r.choice(('1f5fb4', 'c0392b', '2e8b57')))
        elif q < 0.86 and tema not in ('neo',):
            if tema == 'monaco': c.add('palmeira', (x, y, z), r.uniform(0, 360), (1, r.uniform(0.9, 1.3), 1))
            elif tema == 'liberdade': c.g('cil', x, y, z, 0.15, 4.5, 0.15, 'a8271e'); lanterna_verm(c, x, z, y + 3.4)
            elif tema == 'japao': maquina_venda(c, x, z, y, yaw, r.choice(('e8262c', '2a8cff', 'ffffff')))
            else: arvore(c, x, z, y, r.uniform(0.55, 0.8), r.choice(('3f7f2e', '4e8f3a', '5c9a3f')))
        else:
            if tema == 'neo': letreiro(c, x, z, y + 1, yaw, r.choice(CORES_NEON))
            elif tema == 'marco': tenda_mercado(c, x, z, y, yaw, r.choice(('e63946', 'ffd23f', '2f6bea', '3bb84a')))
            else: vedacao(c, x, z, y, yaw + 90, 8)
    elif tema == 'rio':
        if q < 0.35: c.add('palmeira', (x, y, z), r.uniform(0, 360), (1, r.uniform(0.9, 1.4), 1))
        elif q < 0.55: arbusto(c, x, z, y, 0.9, '2d8a3e')
        elif q < 0.7: carro(c, x, z, y, yaw + 90)
        elif q < 0.85: caixa(c, x, y, z, 1.6, 2.4, 1.6, r.choice(CORES_RIO), yaw)   # quiosque / banca
        else: poste(c, x, z, y, yaw)
    elif tema == 'canyon':
        if q < 0.35: cacto(c, x, z, y, r.uniform(0.6, 1.1))
        elif q < 0.6: rocha(c, x, z, y, r.uniform(0.4, 0.8), 'b0603a', 'rocha_vermelha')
        elif q < 0.75: vedacao(c, x, z, y, yaw + 90, 8, '6b4a2b', 1.1)
        elif q < 0.88: c.g('cil', x, y, z, 1.0, 1.4, 1.0, '7a4a22', 0, 0, 'madeira')   # barril
        else: arvore_morta(c, x, z, y, 0.6)
    elif tema in ('neve', 'himalaia'):
        if q < 0.45: pinheiro(c, x, z, y, r.uniform(0.45, 0.8), True)
        elif q < 0.65: rocha(c, x, z, y, r.uniform(0.4, 0.8), '9aa3ad')
        elif q < 0.8: c.g('esf', x, y - 0.3, z, 2.4, 1.0, 2.0, 'f4f8fc')   # monte de neve
        elif q < 0.9 and tema == 'himalaia': bandeiras_oracao(c, x, z, y, yaw + 90)
        else: placa(c, x, z, y, yaw, 'ffd23f')
    elif tema == 'templo':
        if q < 0.4: lanterna_verm(c, x, z, y + 1.4); c.g('cil', x, y, z, 0.25, 1.4, 0.25, '8a8378')
        elif q < 0.7: arvore(c, x, z, y, r.uniform(0.5, 0.8), 'ffb7d5', '5a3a2a')   # cerejeira
        else: c.g('esf', x, y - 1, z, 4, 2, 4, 'f4f4ff')   # nuvem
    elif tema == 'espaco':
        if q < 0.4: cristal(c, x, z, y, r.uniform(0.5, 0.9), r.choice(('9b5cff', '00e5ff', 'ff4fd8')))
        elif q < 0.7: rocha(c, x, z, y, r.uniform(0.4, 0.8), '5a4f6e')
        else: c.g('cil', x, y, z, 0.2, 4, 0.2, '9aa0a6', 0, METAL); c.g('esf', x, y + 4, z, 0.6, 0.6, 0.6, 'ff2a2a', 0, BRILHA)
    elif tema == 'vulcao':
        if q < 0.35: rocha(c, x, z, y, r.uniform(0.4, 0.9), '2a2523', 'rocha_vulcanica')
        elif q < 0.55: arvore_morta(c, x, z, y, r.uniform(0.5, 0.8), '2b211b')
        elif q < 0.75: c.g('esf', x, y - 0.4, z, 2.6, 1.6, 2.6, '4f7d2a')   # feto gigante
        else: poca_lava(c, x, z, y, 0.4)
    elif tema == 'industria':
        if q < 0.3: caixa(c, x, y, z, 1.2, 1.2, 1.2, 'a0773e', yaw, 0, 'madeira')
        elif q < 0.55: c.g('cil', x, y, z, 0.9, 1.3, 0.9, r.choice(('c0392b', '2a5ea8', 'e6b422')), 0, METAL)
        elif q < 0.75: poste(c, x, z, y, yaw, 'ff9a3a')
        else: vedacao(c, x, z, y, yaw + 90, 8, 'e6b422')
    elif tema == 'gotico':
        if q < 0.4: lapide(c, x, z, y, yaw)
        elif q < 0.65: arvore_morta(c, x, z, y, r.uniform(0.5, 0.8), '1e1a22')
        elif q < 0.85: cristal(c, x, z, y, 0.5, '8a2be2')
        else: c.g('cil', x, y, z, 0.25, 2.2, 0.25, '2b2830'); c.g('esf', x, y + 2.2, z, 0.5, 0.5, 0.5, '7a3cff', 0, BRILHA)
    elif tema == 'acores':
        if q < 0.4: arbusto(c, x, z, y, r.uniform(0.8, 1.2), r.choice(('4a6fd6', '7b8ff2', 'a28ff0', '5aa0e8')))   # hortênsias
        elif q < 0.65: pinheiro(c, x, z, y, r.uniform(0.6, 1.0), False, '1f4a2a')   # criptoméria
        elif q < 0.8: caixa(c, x, y, z, 3.0, 1.0, 0.7, '3a3a3a', yaw, 0, 'rocha_vulcanica')   # muro de pedra negra
        else: rocha(c, x, z, y, 0.5, '3a3a3a', 'rocha_vulcanica')

def perto(c, tema, x, z, y, yaw, r):
    """quarteirões e grupos médios"""
    q = r.random()
    if tema in ('pt', 'lisboa'):
        if q < 0.6:
            for k in range(r.randint(2, 4)):
                px, pz = em(x, z, yaw, (k - 1.5) * 7.2, 0)
                casa(c, px, pz, c.chao(px, pz), yaw, 7, r.uniform(7, 14), 9, r.choice(CORES_PT), True, varandas=r.random() < 0.5)
        elif q < 0.85: [arvore(c, *em(x, z, yaw, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(0.7, 1.1)) for _ in range(3)]
        else:
            if tema == 'lisboa': [pinheiro(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(0.8, 1.2), False, '3d6b35') for _ in range(2)]
            else: c.g('caixa', x, y, z, 10, 0.3, 8, '8a8d91', yaw, 0, 'rk_calcada'); banco(c, x, z, y + 0.3, yaw); arvore(c, x + 3, z + 2, y + 0.3, 0.8)
    elif tema == 'rio':
        for k in range(r.randint(3, 6)):
            px, pz = em(x, z, yaw, r.uniform(-5, 5), r.uniform(-5, 5)); py = c.chao(px, pz)
            andares = r.randint(1, 3); cor = r.choice(CORES_RIO)
            caixa(c, px, py - 2, pz, r.uniform(4, 6), andares * 3 + 2, r.uniform(4, 6), cor, yaw + r.uniform(-8, 8), 0, r.choice(('favela_casa0', 'favela_casa1', 'favela_casa2', 'favela_casa3', 'tijolo')))
            c.g('cil', px + 1, py + andares * 3, pz + 1, 1.2, 1.2, 1.2, '2a6fd6')   # caixa de água azul
    elif tema in ('sp', 'cripto', 'hosp'):
        alt = r.uniform(18, 45) if tema != 'cripto' else r.uniform(30, 70)
        cor = r.choice(CORES_SP) if tema != 'cripto' else r.choice(('5b7c99', '7aa5c4', '3d5a73', '9db4c0'))
        (predio_longe if alt > 24 else predio)(c, x, z, y, r.uniform(10, 14), alt, r.uniform(10, 14), cor, yaw, janela='dff3ff' if tema == 'cripto' else 'ffe9a8', brilho=tema == 'cripto')
        if r.random() < 0.5: c.g('cil', x, y + alt, z, 0.15, 6, 0.15, 'c0c0c0', 0, METAL); c.g('esf', x, y + alt + 6, z, 0.4, 0.4, 0.4, 'ff2020', 0, BRILHA)   # antena (as da Paulista)
    elif tema == 'neo':
        alt = r.uniform(25, 60); predio_longe(c, x, z, y, 12, alt, 12, r.choice(('1b1d2a', '22203a', '161a26')), yaw, janela=r.choice(CORES_NEON), brilho=True)
        for k in range(2): letreiro(c, *em(x, z, yaw, 6.3, r.uniform(-4, 4)), y + r.uniform(6, alt - 4), yaw, r.choice(CORES_NEON))
    elif tema == 'marco':
        predio_longe(c, x, z, y, 12, r.uniform(10, 20), 10, r.choice(CORES_SP + ('d4a373', 'e9c46a')), yaw, janela='ffe9a8')
        for k in range(1 if r.random() < 0.6 else 2):
            px, pz = em(x, z, yaw, (k - 0.5) * 3.6, 7.5); tenda_mercado(c, px, pz, c.chao(px, pz), yaw, r.choice(('e63946', 'ffd23f', '2f6bea', '3bb84a', 'ff8a1f')))
    elif tema == 'liberdade':
        predio_longe(c, x, z, y, 11, r.uniform(9, 22), 10, r.choice(('c9b79c', 'b5a48a', 'e0d3bd', '8d99ae')), yaw)
        letreiro(c, *em(x, z, yaw, 5.8, 0), y + 4, yaw, r.choice(('e8262c', 'ffd23f', 'ffffff')))
        px, pz = em(x, z, yaw, 0, 7); poste_japones(c, px, pz, c.chao(px, pz), yaw)
    elif tema == 'japao':
        if q < 0.55:
            casa(c, x, z, y, yaw, 8, r.uniform(5, 7), 8, r.choice(('f4efe4', 'e8dcc8', 'd8d2c4')), True, janela='fff3c8')
        elif q < 0.85: [arvore(c, *em(x, z, yaw, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(0.6, 0.9), 'ffb7d5', '5a3a2a') for _ in range(2)]
        else: poste_japones(c, x, z, y, yaw); maquina_venda(c, x + 2, z, y, yaw)
    elif tema == 'monaco':
        if q < 0.6: predio(c, x, z, y, 11, r.uniform(10, 24), 11, r.choice(CORES_MC), yaw, janela='fff6e0', telhado='c96a4a', varandas=True)
        else: [palmeira(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r) for _ in range(3)]
    elif tema == 'canyon':
        if q < 0.5: rocha(c, x, z, y, r.uniform(1.2, 2.4), 'b0603a', 'rocha_vermelha')
        elif q < 0.8: [cacto(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(0.8, 1.4)) for _ in range(3)]
        else: caixa(c, x, y, z, 7, 4, 6, 'a0773e', yaw, 0, 'tabuas'); c.g('pir', x, y + 4, z, 7.5, 2, 6.5, '6b4a2b', yaw)   # barracão
    elif tema in ('neve', 'himalaia'):
        [pinheiro(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(0.8, 1.4), True) for _ in range(r.randint(2, 4))]
        if tema == 'himalaia' and q < 0.25: caixa(c, x, y, z, 3, 2, 3, 'e8a33a', yaw); c.g('pir', x, y + 2, z, 3.4, 1.4, 3.4, 'e8a33a', yaw)   # tenda de expedição
    elif tema == 'templo':
        if q < 0.3: pagode(c, x, z, y, yaw, r.uniform(0.6, 0.9))
        else: c.g('esf', x, y - 3, z, r.uniform(8, 14), r.uniform(3, 5), r.uniform(8, 14), 'f6f4ff')   # mar de nuvens
    elif tema == 'espaco':
        if q < 0.4: c.g('esf', x, y - 3, z, 12, 8, 12, 'b8c4d8', 0, METAL)   # cúpula
        else: [cristal(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(1, 2), r.choice(('9b5cff', '00e5ff', 'ff4fd8'))) for _ in range(2)]
    elif tema == 'vulcao':
        if q < 0.4: rocha(c, x, z, y, r.uniform(1.2, 2.4), '2a2523', 'rocha_vulcanica')
        elif q < 0.7: poca_lava(c, x, z, y, r.uniform(0.8, 1.4))
        else: tumulo_dino(c, x, z, y, yaw)
    elif tema == 'industria':
        if q < 0.4: [contentor(c, *em(x, z, yaw, 0, (k % 2) * 2.6), y + (k // 2) * 2.6, yaw, r.choice(('c0392b', '2a5ea8', '2e8b57', 'e6b422'))) for k in range(r.randint(1, 4))]
        elif q < 0.7: tanque(c, x, z, y, r.uniform(0.7, 1.1))
        else: tubos(c, x, z, y, yaw)
    elif tema == 'gotico':
        if q < 0.5: [lapide(c, *em(x, z, yaw, (k % 3 - 1) * 2.2, (k // 3) * 2.4), y, yaw) for k in range(6)]
        else: caixa(c, x, y, z, 2, r.uniform(6, 12), 2, '3b3742', yaw, 0, 'pedra_castelo')   # pilar em ruínas
    elif tema == 'arena':
        carro(c, x, z, y, yaw); carro(c, *em(x, z, yaw, 3, 0), y, yaw)
        arvore(c, *em(x, z, yaw, -4, 3), y, 0.8)
    elif tema == 'acores':
        if q < 0.5: [pinheiro(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, r.uniform(1.0, 1.5), False, '1f4a2a') for _ in range(3)]
        elif q < 0.75: [arbusto(c, *em(x, z, 0, r.uniform(-5, 5), r.uniform(-5, 5)), y, 1.2, r.choice(('4a6fd6', '7b8ff2', 'a28ff0'))) for _ in range(4)]
        else: casa(c, x, z, y, yaw, 7, 5, 8, 'f4f4f0', True, porta='2f4a6b')   # casa açoriana caiada

def longe(c, tema, x, z, y, yaw, r):
    """silhueta ao fundo: maior e mais simples"""
    if tema in ('pt', 'lisboa', 'japao', 'acores'):
        if r.random() < 0.5: casa(c, x, z, y, yaw, 9, r.uniform(8, 16), 10, r.choice(CORES_PT), True)
        else: arvore(c, x, z, y, r.uniform(1.0, 1.5))
    elif tema == 'rio': perto(c, tema, x, z, y, yaw, r)
    elif tema in ('sp', 'cripto', 'hosp', 'neo', 'marco', 'liberdade'):
        alt = r.uniform(30, 80); cor = r.choice(CORES_SP) if tema != 'neo' else r.choice(('1b1d2a', '22203a'))
        predio_longe(c, x, z, y, 14, alt, 14, cor, yaw, janela=r.choice(CORES_NEON) if tema == 'neo' else 'd9e6f0', brilho=tema in ('neo', 'cripto'))
    elif tema == 'monaco': predio_longe(c, x, z, y, 13, r.uniform(16, 36), 13, r.choice(CORES_MC), yaw, janela='fff6e0')
    elif tema == 'canyon': rocha(c, x, z, y, r.uniform(2.5, 4.5), 'b0603a', 'rocha_vermelha')
    elif tema in ('neve', 'himalaia'): pinheiro(c, x, z, y, r.uniform(1.3, 2.0), True)
    elif tema == 'templo': c.g('esf', x, y - 4, z, r.uniform(14, 24), r.uniform(4, 7), r.uniform(14, 24), 'f6f4ff')
    elif tema == 'espaco': cristal(c, x, z, y, r.uniform(2, 3.5), r.choice(('9b5cff', '00e5ff', 'ff4fd8')))
    elif tema == 'vulcao': rocha(c, x, z, y, r.uniform(2.5, 4.5), '2a2523', 'rocha_vulcanica')
    elif tema == 'industria': tanque(c, x, z, y, r.uniform(1.2, 1.8))
    elif tema == 'gotico': caixa(c, x, y, z, 3, r.uniform(10, 20), 3, '2b2830', yaw, 0, 'pedra_castelo'); c.g('pir', x, y + 20, z, 3.4, 5, 3.4, '1e1a22', yaw)
    elif tema == 'arena': arvore(c, x, z, y, r.uniform(1.0, 1.4))


def preencher(nome):
    tema = tema_de(nome)
    if not tema: print(nome, '· sem preenchimento (interior)'); return
    c = Pre(nome, seed=zlib.crc32(nome.encode()) % 1000)
    r = random.Random(zlib.crc32(nome.encode()))
    ab = c.fim > 0
    n = c.fim if ab else c.N
    P, W = c.P[:n], c.W[:n]
    lim = c.limites(15)
    anel_max = 45 if ab else 150
    passo = 12.0
    xs = np.arange(P[:, 0].min() - anel_max, P[:, 0].max() + anel_max, passo)
    zs = np.arange(P[:, 2].min() - anel_max, P[:, 2].max() + anel_max, passo)
    arv = cKDTree(P[:, [0, 2]])
    feitos = {'berma': 0, 'perto': 0, 'longe': 0}
    for x in xs:
        for z in zs:
            x0, z0 = x + r.uniform(-3, 3), z + r.uniform(-3, 3)
            d, i = arv.query([x0, z0]); borda = d - W[i]
            if borda < 4 or borda > anel_max: continue
            if not (lim[0] < x0 < lim[2] and lim[1] < z0 < lim[3]): continue
            fl = c.flags[i] if i < len(c.flags) else 0
            if fl & (TUNEL | INTERIOR | INTERIOR2): continue
            # nenhuma outra parte da estrada (laços, oitos, ida e volta dos A-B) pode estar perto
            if any(abs(k - i) > 30 and abs(k - i) < n - 30 for k in arv.query_ball_point([x0, z0], W.max() + 8)): continue
            anel = 'berma' if borda < 16 else ('perto' if borda < 60 else 'longe')
            if anel == 'longe' and r.random() < 0.45: continue   # ao fundo chega metade (é só silhueta)
            raio = {'berma': 2.5, 'perto': 6.5, 'longe': 8.0}[anel]
            if c.tem_algo(x0, z0, raio) or c.na_agua(x0, z0): continue
            natureza = tema in ('neve', 'himalaia', 'canyon', 'vulcao', 'espaco', 'acores', 'templo', 'gotico')
            inc = c.inclinacao(x0, z0)
            if natureza and 1.4 < inc < 3.5 and anel != 'longe':   # paredes do desfiladeiro: saliências de rocha
                yy = c.chao(x0, z0); cor, tx = ROCHA_TEMA.get(tema, ('7d7770', 'rk_rocha'))
                rocha(c, x0, z0, yy, r.uniform(0.8, 1.6), cor, tx)
                if r.random() < 0.4 and tema in ('neve', 'himalaia', 'acores'): pinheiro(c, x0 + 2, z0 + 1, c.chao(x0 + 2, z0 + 1), r.uniform(0.5, 0.8), tema != 'acores')
                if r.random() < 0.3 and tema == 'canyon': cacto(c, x0 + 1.5, z0, c.chao(x0 + 1.5, z0), 0.6)
                c.ocupar(x0, z0, 4); feitos[anel] += 1; continue
            if inc > (1.4 if natureza else (0.35 if anel == 'berma' else 0.5)): continue
            if natureza and inc > 0.5 and anel != 'berma': anel = 'berma'   # encostas: só peças pequenas (rochas, árvores)
            y = c.chao(x0, z0) if c.H is not None else float(P[i, 1])
            if c.H is None and abs(y - P[i, 1]) > 3: continue
            yaw = float(c.yaw[i]) + (90 if np.dot(np.array([x0, z0]) - P[i, [0, 2]], c.D[i, [0, 2]]) > 0 else -90)
            {'berma': berma, 'perto': perto, 'longe': longe}[anel](c, tema, x0, z0, y, yaw, r)
            c.ocupar(x0, z0, raio)
            # o próprio quadrado passa a estar ocupado
            extra_pts = np.vstack([c.obj_arv.data, [[x0, z0]]]) if c.obj_arv is not None else np.array([[x0, z0]])
            c.obj_r = np.append(c.obj_r, raio); c.obj_arv = cKDTree(extra_pts)
            feitos[anel] += 1
    c.gravar_pre()
    print('   ', tema, feitos)


if __name__ == '__main__':
    nomes = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(PASTA) if f.startswith('ITM_') and f.endswith('.json'))
    for nm in nomes: preencher(nm)
