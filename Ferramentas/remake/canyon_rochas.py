"""21/12/2026 — CANYON (feedback: "as pedras são ovos deitados e o resto não tem vida"). Corre POR CIMA do JSON (marca 'cr').

· todas as pedras-esfera com textura de rocha (os "ovos") passam a g_rocha: rocha facetada low-poly, 8 feitios
  (ITMDecorGenerico.RochaMalha), algumas de topo plano — e ganham 1–2 pedras pequenas encostadas
· catos saguaro (tronco + 1 a 3 braços com cotovelo) espalhados junto à estrada e no deserto
· carroças cobertas abandonadas (caixa de madeira, lona branca, 4 rodas) e abutres pousados em postes de madeira
Uso: python3 Ferramentas/remake/canyon_rochas.py
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rio_brasil import Mapa, rodar

VERDE = [0x4f7a3a, 0x5a8a40, 0x46703a]


def fazer(nome, n_catos, n_carrocas, n_abutres, seed):
    f = Mapa(nome).f
    orig = json.load(open(f))
    m = Mapa(nome)
    m.d = orig; m.d['objs'] = [o for o in orig['objs'] if not o.get('cr')]
    import numpy as np
    oc = []
    for o in m.d['objs']:   # as peças do canyon_ambiente (marca br) também ocupam espaço
        tt = o['t'].split(':')[0]
        if tt in ('g_caixa', 'g_cil', 'g_pir', 'g_esf', 'g_rocha', 'g_cone', 'carro') and o['s'][1] > 1.2:
            r = 0.5 * math.hypot(o['s'][0], o['s'][2])
            if 0.8 < r < 80: oc.append((o['p'][0], o['p'][2], r))
    m.ocup = np.array(oc) if oc else np.zeros((0, 3))
    rng = random.Random(seed); n_rochas = 0; extra = []
    for o in m.d['objs']:
        if o['t'] == 'g_esf:rocha_vermelha':
            o['t'] = 'g_rocha:rocha_vermelha'; o['cr_era'] = 'g_esf:rocha_vermelha'
        if o['t'] == 'g_rocha:rocha_vermelha':
            n_rochas += 1
            if max(o['s']) > 2.2 and rng.random() < 0.6:
                for k in range(rng.randint(1, 2)):
                    a = rng.uniform(0, 2 * math.pi); r = 0.55 * max(o['s'][0], o['s'][2]); e = max(o['s']) * rng.uniform(0.25, 0.45)
                    x, z = o['p'][0] + math.cos(a) * r, o['p'][2] + math.sin(a) * r
                    if m.dist_pista(x, z)[0] > e + 1.5:
                        extra.append(dict(t='g_rocha:rocha_vermelha', p=[round(x, 3), round(m.chao(x, z) - e * 0.15, 3), round(z, 3)], r=round(rng.uniform(0, 360), 1),
                                          s=[round(e * 1.2, 3), round(e, 3), round(e, 3)], c=o['c'], cr=1))
    t = m.t

    def sitio(r, dmin, dmax):
        for _ in range(300):
            x = t['x0'] + rng.uniform(0.05, 0.95) * t['tam']; z = t['z0'] + rng.uniform(0.05, 0.95) * t['tam']
            dp, i = m.dist_pista(x, z)
            if dmin < dp < dmax and m.livre(x, z, r, 1.0): return x, z, i
        return None
    feitos = dict(catos=0, carrocas=0, abutres=0)
    for _ in range(n_catos):
        s = sitio(1.5, 3.5, 90)
        if not s: continue
        x, z, _ = s; y = m.chao(x, z) - 0.2; h = rng.uniform(3.5, 7.5); d = rng.uniform(0.7, 1.0); c = rng.choice(VERDE)
        m.g('cil', x, y, z, d, h, d, c); m.g('esf', x, y + h - d * 0.45, z, d, d * 0.9, d, c)
        for k in range(rng.randint(1, 3)):
            yw = rng.uniform(0, 360) if k == 0 else (yw + 180 + rng.uniform(-40, 40))
            ya = y + h * rng.uniform(0.35, 0.6); comp = rng.uniform(0.9, 1.4); hb = rng.uniform(1.2, 2.4)
            dx, dz = rodar(0, comp * 0.5, yw); m.g('cilh', x + dx, ya - d * 0.3, z + dz, d * 0.7, d * 0.7, comp, c, yw)
            ex, ez = rodar(0, comp, yw); m.g('cil', x + ex, ya - d * 0.3, z + ez, d * 0.7, hb, d * 0.7, c)
            m.g('esf', x + ex, ya - d * 0.3 + hb - d * 0.3, z + ez, d * 0.7, d * 0.6, d * 0.7, c)
        m.ocupar(x, z, 1.5); feitos['catos'] += 1
    for _ in range(n_carrocas):
        s = sitio(4, 8, 60)
        if not s: continue
        x, z, i = s; y = m.chao(x, z); yw = m.yaw(i) + rng.uniform(-50, 50)
        m.g('caixa', x, y + 0.9, z, 2.2, 1.0, 4.4, 0x7a5a36, yw, 0, 'tabuas')
        m.g('cilh', x, y + 1.5, z, 2.3, 3.2, 4.0, 0xf1ead8, yw)                                   # lona
        for sx in (-1, 1):
            for sz in (-1, 1):
                dx, dz = rodar(sx * 1.2, sz * 1.5, yw)
                m.g('cilh', x + dx, y, z + dz, 1.5, 1.5, 0.14, 0x5a3a22, yw + 90, 0, 'madeira')
        dx, dz = rodar(0, 3.2, yw); m.g('caixa', x + dx, y + 0.5, z + dz, 0.12, 0.12, 2.4, 0x6a4a2a, yw, 0, 'madeira')   # lança
        m.ocupar(x, z, 4); feitos['carrocas'] += 1
    for _ in range(n_abutres):
        s = sitio(1, 5, 50)
        if not s: continue
        x, z, _ = s; y = m.chao(x, z); yw = rng.uniform(0, 360)
        m.g('cil', x, y, z, 0.25, 3.2, 0.25, 0x6a4a2a, 0, 0, 'madeira')
        m.g('esf', x, y + 3.6, z, 0.7, 0.8, 0.9, 0x2a2224, yw)                                    # corpo
        dx, dz = rodar(0, 0.4, yw); m.g('esf', x + dx, y + 4.15, z + dz, 0.32, 0.3, 0.34, 0xc89a8a, yw)   # cabeça careca
        m.g('esf', x, y + 3.95, z, 0.6, 0.18, 0.5, 0xe8e2d8, yw)                                  # colar branco
        for sd in (-1, 1):
            dx, dz = rodar(sd * 0.42, -0.05, yw); m.g('esf', x + dx, y + 3.55, z + dz, 0.22, 0.7, 0.85, 0x1e181a, yw)   # asas fechadas
        feitos['abutres'] += 1
    for n in m.novos: n.pop('br', None); n['cr'] = 1
    m.novos += extra
    m.gravar()
    print('  %d rochas facetadas (+%d pequenas)' % (n_rochas, len(extra)), feitos)


if __name__ == '__main__':
    fazer('ITM_Canyon', 35, 3, 6, 71)
    fazer('ITM_CanyonAB', 60, 5, 10, 72)
