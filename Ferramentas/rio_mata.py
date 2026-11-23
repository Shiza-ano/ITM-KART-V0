# V2 RIO A-B: a parte da descida pela vegetação (amostras ~780-1420) parecia os Açores (pinheiros redondos e "chupa-chupas"
# verdes em pasto). Agora é RIO A SÉRIO:
#   · MATA ATLÂNTICA: bananeiras, IPÊS amarelos e roxos em flor (com o chão coberto de flores caídas), figueiras gigantes
#     com raízes aéreas, palmeiras-imperiais, embaúbas prateadas e bromélias vermelhas na berma;
#   · FAVELAS nas encostas (casinhas coloridas empilhadas pelo morro, com caixas de água azuis e lajes);
#   · PÃO DE AÇÚCAR + MORRO DA URCA no mar com o BONDINHO (cabo e 2 cabines), e os DOIS IRMÃOS ao longe;
#   · ARCOS DA LAPA (aqueduto branco de 2 andares) e um MIRANTE com guarda-corpo e bandeira do Brasil.
# Corre POR CIMA do JSON. Marca o que põe com mt=1 e guarda as árvores que tirou em "mt_tirados" (voltam ao correr outra vez).
# Uso: python3 Ferramentas/rio_mata.py
import json, math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rio_brasil import Mapa, rodar, bandeira_brasil, COLIDE, BRILHA, METAL

INI, FIM = 780, 1420
IPE_A, IPE_R = 0xffcf1f, 0xc04fd0


def preparar():
    m = Mapa('ITM_RioAB')
    orig = json.load(open(m.f))
    tirados = orig.get('mt_tirados', [])
    m.d = orig
    m.d['objs'] = [o for o in orig['objs'] if not o.get('mt')] + tirados   # repõe o que tinha tirado antes
    m.d['mt_tirados'] = []
    return m


def na_zona(m, x, z, dmax=110):
    d, i = m.arv.query([x, z])
    return INI <= i <= FIM and d < dmax, i, d


def g(m, *a, **k):
    m.g(*a, **k); m.novos[-1].pop('br', None); m.novos[-1]['mt'] = 1


# ------------------------------------------------------------------ espécies
def bananeira(m, x, z, rng):
    y = m.chao(x, z); h = rng.uniform(3.2, 4.4)
    g(m, 'cil', x, y - 0.2, z, 0.42, h, 0.42, 0x6f8a3a, 0)
    for k in range(5):
        yw = k * 72 + rng.uniform(-15, 15); dx, dz = rodar(0, 1.5, yw)
        g(m, 'pir', x + dx, y + h - 0.3, z + dz, 0.9, 0.5, 3.2, 0x3fa83a if k % 2 else 0x2f8a2f, yw)
    g(m, 'esf', x, y + h - 1.2, z + 0.5, 0.5, 0.8, 0.5, 0x7a2a3a, 0)            # cacho/flor roxa


def ipe(m, x, z, rng, cor):
    y = m.chao(x, z); h = rng.uniform(4.5, 6.5); e = rng.uniform(0.9, 1.3)
    g(m, 'cil', x, y - 0.2, z, 0.5 * e, h, 0.5 * e, 0x4a3426, 0)
    for k in range(3):
        a = k * 2.09 + rng.uniform(0, 0.5); r = 1.6 * e
        g(m, 'esf', x + math.cos(a) * r, y + h + rng.uniform(-0.4, 0.6), z + math.sin(a) * r, 3.0 * e, 2.0 * e, 3.0 * e, cor, 0)
    g(m, 'esf', x, y + h + 1.2, z, 3.6 * e, 2.4 * e, 3.6 * e, cor, 0)
    g(m, 'cilh', x, y + 0.03, z, 7 * e, 0.04, 7 * e, cor, 0)                   # flores caídas no chão


def figueira(m, x, z, rng):
    y = m.chao(x, z); e = rng.uniform(1.1, 1.6)
    g(m, 'cil', x, y - 0.2, z, 1.4 * e, 5 * e, 1.4 * e, 0x5a4a3a, 0)
    for k in range(6):
        a = k * 1.05; r = 2.6 * e
        g(m, 'cil', x + math.cos(a) * r, y - 0.2, z + math.sin(a) * r, 0.18, 4.2 * e, 0.18, 0x6a5848, 0)   # raízes aéreas
    for (dx, dz, s, c) in ((0, 0, 9, 0x1f5a24), (3, 1, 6, 0x2a6a2a), (-3, -1, 6.5, 0x18481e), (0.5, -3, 5.5, 0x2f7a2a)):
        g(m, 'esf', x + dx * e, y + 5.6 * e + rng.uniform(-0.3, 0.5), z + dz * e, s * e, s * 0.55 * e, s * e, c, 0)


def embauba(m, x, z, rng):
    y = m.chao(x, z); h = rng.uniform(6, 8)
    g(m, 'cil', x, y - 0.2, z, 0.3, h, 0.3, 0xd8d4c8, 0)
    for k in range(5):
        yw = k * 72 + rng.uniform(-10, 10); dx, dz = rodar(0, 1.2, yw)
        g(m, 'cilh', x + dx, y + h - 0.2 - (k % 2) * 0.4, z + dz, 2.2, 0.1, 2.2, 0xb8c8b8, 0)   # folhas prateadas


def imperial(m, x, z, rng):
    y = m.chao(x, z)
    m.novos.append(dict(t='palmeira', p=[round(x, 2), round(y, 2), round(z, 2)], r=round(rng.uniform(0, 360), 1), s=[1.1, rng.uniform(1.4, 1.8), 1.1], c=0, mt=1))


def bromelias(m, x, z, rng):
    y = m.chao(x, z)
    for k in range(1):
        dx, dz = rng.uniform(-1, 1), rng.uniform(-1, 1)
        for j in range(3):
            yw = j * 120 + k * 20
            g(m, 'pir', x + dx, y, z + dz, 0.25, 0.9, 0.25, 0x3a8a3a, yw)
        g(m, 'cone', x + dx, y + 0.3, z + dz, 0.22, 0.7, 0.22, 0xe8203a, 0, BRILHA)


ESPECIES = [(bananeira, 0.24), (ipe, 0.22), (figueira, 0.14), (embauba, 0.12), (imperial, 0.16), (bromelias, 0.12)]


def plantar(m, x, z, rng):
    r = rng.random(); acc = 0
    for f, p in ESPECIES:
        acc += p
        if r <= acc:
            if f is ipe: f(m, x, z, rng, IPE_A if rng.random() < 0.6 else IPE_R)
            else: f(m, x, z, rng)
            return


# ------------------------------------------------------------------ favela na encosta
CORES_CASA = [0xf2a65a, 0xe85d75, 0x4fb0c6, 0xf6d55c, 0x8cc63f, 0xf4f1de, 0xc27c4e, 0x6c8ebf, 0xe07a5f, 0xf2cc8f]


def favela(m, cx, cz, rng, n=26, raio=26):
    feitas = 0
    for _ in range(n * 3):
        if feitas >= n: break
        a = rng.uniform(0, 6.283); r = raio * math.sqrt(rng.random())
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r
        dp, _ = m.dist_pista(x, z)
        if dp < 22: continue
        y = m.chao(x, z); w, d = rng.uniform(3.5, 5.5), rng.uniform(3.5, 5.5); andares = rng.choice((1, 2, 2, 3))
        yw = rng.uniform(0, 90)
        for k in range(andares):
            g(m, 'caixa', x, y - 1.0 + k * 2.8, z, w, 3.8 if k == 0 else 2.8, d, rng.choice(CORES_CASA), yw, COLIDE if k == 0 and dp < 30 else 0)
        top = y - 1.0 + andares * 2.8 + (1.0 if andares == 1 else 0)
        if rng.random() < 0.55: g(m, 'cil', x + w * 0.2, top, z, 1.0, 1.0, 1.0, 0x2f6fd0, 0)       # caixa de água azul
        if rng.random() < 0.3: g(m, 'caixa', x, top, z, w, 0.3, d, 0x9a9a9a, yw)                   # laje
        feitas += 1
    return feitas


# ------------------------------------------------------------------ marcos
def morro(m, x, z, base, alt, cor_topo=0x2f6a2a, rng=None):
    y = min(0.0, m.chao(x, z))
    g(m, 'esf:granito', x, y - alt * 0.15, z, base, alt * 1.3, base * 0.85, 0x8a8278, 0)
    g(m, 'esf', x + base * 0.12, y + alt * 0.05, z, base * 1.06, alt * 0.45, base * 0.9, cor_topo, 0)   # mata na base
    g(m, 'esf', x - base * 0.05, y + alt * 0.88, z + base * 0.04, base * 0.42, alt * 0.12, base * 0.38, cor_topo, 0)   # tufo no topo
    return (x, y + alt * 1.0, z)


def bondinho(m, a, b):
    n = 40
    for k in range(n + 1):
        t = k / n; x = a[0] + (b[0] - a[0]) * t; z = a[2] + (b[2] - a[2]) * t
        y = a[1] + (b[1] - a[1]) * t - math.sin(t * math.pi) * 8
        g(m, 'caixa', x, y, z, 0.25, 0.25, 0.25, 0x222222, 0)
        if k in (13, 29):
            g(m, 'caixa', x, y - 3.2, z, 3.2, 2.6, 2.2, 0xc8102e if k == 13 else 0xffdf00, 0, BRILHA)
            g(m, 'caixa', x, y - 1.5, z, 0.2, 1.4, 0.2, 0x444444, 0)


def arcos_lapa(m, i, sd, rng):
    f = m.frente(i); yw = math.degrees(math.atan2(f[0], f[1]))
    x0, z0 = m.lado(i, sd * (m.W[i] + 28))
    y0 = m.chao(x0, z0)
    for k in range(-7, 8):
        dx, dz = rodar(0, k * 6.0, yw); x, z = x0 + dx, z0 + dz; y = m.chao(x, z)
        g(m, 'caixa', x, min(y, y0) - 2, z, 1.6, (y0 - min(y, y0)) + 13.5, 1.8, 0xf4f1e8, yw)   # pilar (2 andares)
    for (h, alt) in ((5.8, 1.2), (12.4, 1.4)):
        g(m, 'caixa', x0, y0 + h, z0, 1.9, alt, 15 * 6.0, 0xf4f1e8, yw)                       # tabuleiros
    for k in range(-7, 7):
        dx, dz = rodar(0, k * 6.0 + 3.0, yw)
        g(m, 'esf', x0 + dx, y0 + 5.0, z0 + dz, 1.85, 1.6, 4.4, 0xf4f1e8, yw)                 # ombros dos arcos
    m.ocupar(x0, z0, 46)


def mirante(m, i, sd):
    f = m.frente(i); dr = np.array([f[1], -f[0]]) * sd
    yw = math.degrees(math.atan2(-dr[0], -dr[1]))
    x, z = m.lado(i, sd * (m.W[i] + 8.5)); y = m.chao(x, z)
    g(m, 'caixa', x, y - 0.6, z, 9, 0.8, 6, 0xd8d0c0, yw, COLIDE)
    for k in range(-4, 5):
        dx, dz = rodar(k * 1.1, 2.8, yw); g(m, 'cil', x + dx, y, z + dz, 0.12, 1.1, 0.12, 0x2a2a2a, 0, METAL)
    dx, dz = rodar(0, 2.8, yw); g(m, 'caixa', x + dx, y + 1.1, z + dz, 9.6, 0.12, 0.12, 0x2a2a2a, yw, METAL)
    for sx in (-3.6, 3.6):
        dx, dz = rodar(sx, -1.5, yw); g(m, 'caixa', x + dx, y, z + dz, 1.8, 0.45, 0.6, 0x8a5a34, yw)   # bancos
    bandeira_brasil(m, x, y, z, yw, 1.3)
    for o in m.novos[-6:]: o.pop('br', None); o['mt'] = 1
    m.ocupar(x, z, 6)


# ------------------------------------------------------------------ principal
def principal():
    rng = random.Random(2026)
    m = preparar()
    # 1) tirar a vegetação "açoriana" da zona: árvores redondas e os chupa-chupas (tronco castanho + bola verde)
    verdes = {0x2a6a2a, 0x18481e, 0x1f5a24}
    fica, slots = [], []
    for o in m.d['objs']:
        tt = o['t'].split(':')[0]; x, z = o['p'][0], o['p'][2]
        dentro, i, dd = na_zona(m, x, z)
        tirar = dentro and (tt == 'arvore' or (tt == 'g_esf' and (o.get('c', 0) & 0xffffff) in verdes) or (tt == 'g_cil' and (o.get('c', 0) & 0xffffff) == 0x5a3a24))
        if tirar:
            m.d['mt_tirados'].append(o)
            if tt in ('arvore', 'g_cil'): slots.append((x, z))
        else: fica.append(o)
    m.d['objs'] = fica
    print('tirados:', len(m.d['mt_tirados']), 'lugares para árvores:', len(slots))
    # 2) mata atlântica nos mesmos sítios (mais umas extra nos vazios e bromélias junto à berma)
    for (x, z) in slots: plantar(m, x, z, rng)
    extra = 0
    for _ in range(2500):
        if extra >= 170: break
        i = rng.randint(INI, FIM); sd = rng.choice((-1, 1)); lat = sd * (m.W[i] + rng.uniform(7, 75))
        x, z = m.lado(i, lat)
        if m.chao(x, z) < 2 or not m.livre(x, z, 2.5, 2.0): continue
        plantar(m, x, z, rng); m.ocupar(x, z, 2.5); extra += 1
    for i in range(INI, FIM, 14):
        for sd in (-1, 1):
            if rng.random() < 0.35:
                x, z = m.lado(i, sd * (m.W[i] + rng.uniform(2.6, 4.5)))
                if m.livre(x, z, 1.0, 0.5): bromelias(m, x, z, rng)
    print('mata atlântica: %d árvores nos lugares antigos + %d novas' % (len(slots), extra))
    # 3) favelas nas encostas (longe da estrada, nos sítios mais altos de cada lado)
    nf = 0
    for i in range(INI + 40, FIM - 40, 120):
        for sd in (-1, 1):
            x, z = m.lado(i, sd * (m.W[i] + rng.uniform(55, 90)))
            if m.chao(x, z) > m.P[i, 1] + 6: nf += favela(m, x, z, rng)
    print('favelas: %d casas' % nf)
    # 4) marcos: Pão de Açúcar + Urca com bondinho no mar (perto do fim), Dois Irmãos, Arcos da Lapa e mirante
    pao = morro(m, 1712, 1160, 46, 92); urca = morro(m, 1606, 1206, 40, 48)
    bondinho(m, urca, pao); bondinho(m, (1520, 18, 1250), urca)
    for (x, z) in ((330, 1380), (395, 1350)): morro(m, x, z, 38, 70 + (x - 330) * 0.3)
    arcos_lapa(m, 960, -1, rng)
    mirante(m, 1180, 1); mirante(m, 1330, -1)
    m.gravar()


if __name__ == '__main__':
    principal()
