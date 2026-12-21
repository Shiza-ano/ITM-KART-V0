"""21/12/2026 — GALACTIC WAR · REENTRADA (A-B) (feedback: "tão genérico que mais vale não existir" -> "tem potencial
enorme, melhora-o"). Corre por cima do JSON (marca 'gw').
· as pedras-ovo (esferas de rocha) passam a rochas facetadas (g_rocha)
· GUERRA NO CÉU: a nave-mãe gigante por cima da partida, esquadrilhas de caças (corpo, asas, motores a brilhar)
  a cruzar a pista lá no alto com rajadas de laser vermelhas e verdes, e explosões laranja
· no chão: destroços de caças despenhados meio enterrados, com fogo e coluna de fumo, e balizas de aterragem a
  piscar dos dois lados da estrada; dois planetas gigantes e uma lua no horizonte
Uso: python3 Ferramentas/remake/reentrada_guerra.py
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rio_brasil import Mapa, rodar, BRILHA, METAL
import numpy as np


def nave(m, x, y, z, yw, cor, esc=1.0):
    e = esc
    m.g('caixa', x, y, z, 1.6 * e, 1.1 * e, 7 * e, 0x5a6470, yw, METAL, 'metal_chao')            # fuselagem
    dx, dz = rodar(0, 3.8 * e, yw); m.g('pir', x + dx, y + 0.05 * e, z + dz, 1.4 * e, 1.0 * e, 1.4 * e, 0x4a525c, yw, METAL)   # bico
    m.g('caixa', x, y + 0.35 * e, z - 0.0, 9 * e, 0.25 * e, 2.6 * e, cor, yw, METAL)               # asas
    for sd in (-1, 1):
        dx, dz = rodar(sd * 4.4 * e, -0.6 * e, yw); m.g('cil', x + dx, y - 0.2 * e, z + dz, 0.6 * e, 2.0 * e, 0.6 * e, 0x2a2e34, yw, METAL)   # canhões nas pontas
        dx, dz = rodar(sd * 0.9 * e, -3.6 * e, yw); m.g('esf', x + dx, y, z + dz, 0.9 * e, 0.9 * e, 0.9 * e, 0x5ad8ff, yw, BRILHA)        # motores
    dx, dz = rodar(0, 1.2 * e, yw); m.g('esf', x + dx, y + 0.6 * e, z + dz, 1.0 * e, 0.6 * e, 1.8 * e, 0x1a2a4a, yw)                  # cockpit


def fazer(nome, seed):
    f = Mapa(nome).f; orig = json.load(open(f)); m = Mapa(nome)
    m.d = orig; m.d['objs'] = [o for o in orig['objs'] if not o.get('gw')]
    oc = [(o['p'][0], o['p'][2], 0.5 * math.hypot(o['s'][0], o['s'][2])) for o in m.d['objs']
          if o['t'].split(':')[0] in ('g_caixa', 'g_cil', 'g_pir', 'g_esf', 'g_rocha', 'g_cone') and o['s'][1] > 1.2 and 0.8 < 0.5 * math.hypot(o['s'][0], o['s'][2]) < 80]
    m.ocup = np.array(oc) if oc else np.zeros((0, 3))
    rng = random.Random(seed); n_r = 0
    for o in m.d['objs']:
        if o['t'] in ('g_esf:rk_rocha', 'g_esf:rocha_vulcanica'):
            o['gw_era'] = o['t']; o['t'] = 'g_rocha:' + o['t'].split(':')[1]; n_r += 1
    N = m.N; P = m.P
    def lado(i, d):
        fr = P[(i + 3) % N] - P[i - 3]; fr[1] = 0; fr /= np.linalg.norm(fr) + 1e-9
        return P[i] + np.array([fr[2], 0, -fr[0]]) * d, math.degrees(math.atan2(fr[0], fr[2]))
    # nave-mãe por cima da partida
    p0, yw0 = lado(40, 160); y0 = P[40][1] + 170
    m.g('caixa', p0[0], y0, p0[2], 120, 26, 420, 0x3a404a, yw0 + 25, METAL, 'metal_chao')
    m.g('caixa', p0[0], y0 + 26, p0[2], 60, 30, 160, 0x4a5260, yw0 + 25, METAL, 'metal_chao')
    for k in range(6):
        dx, dz = rodar(0, -150 + k * 60, yw0 + 25); m.g('caixa', p0[0] + dx, y0 - 3, p0[2] + dz, 128, 3, 8, 0xff5a3a, yw0 + 25, BRILHA)
    for sd in (-1, 1):
        dx, dz = rodar(sd * 40, -200, yw0 + 25); m.g('esf', p0[0] + dx, y0 + 10, p0[2] + dz, 30, 30, 30, 0x5ad8ff, 0, BRILHA)
    # esquadrilhas, lasers e explosões ao longo da descida
    feitos = dict(caças=0, lasers=0, explosoes=0, destrocos=0, balizas=0)
    for i in range(120, N - 60, 150):
        sd = rng.choice((-1, 1)); q, yw = lado(i, sd * rng.uniform(18, 60)); y = P[i][1] + rng.uniform(28, 55)
        cor = rng.choice((0xd23a3a, 0x3a7ad2, 0xe0e0e8))
        voo = yw + rng.uniform(60, 120) * sd
        for k in range(rng.randint(2, 3)):
            dx, dz = rodar(k * 22 - 22, -k * 28, voo); nave(m, q[0] + dx, y + k * 5, q[2] + dz, voo, cor, rng.uniform(2.8, 3.6)); feitos['caças'] += 1
        for k in range(rng.randint(3, 6)):
            dx, dz = rodar(rng.uniform(-30, 30), 50 + k * 30, voo)
            m.g('caixa', q[0] + dx, y + rng.uniform(-3, 6), q[2] + dz, 0.7, 0.7, 22, rng.choice((0xff2a2a, 0x2aff6a)), voo + rng.uniform(-6, 6), BRILHA); feitos['lasers'] += 1
        if rng.random() < 0.6:
            dx, dz = rodar(rng.uniform(-40, 40), rng.uniform(40, 90), voo)
            for k, (r_, c) in enumerate(((9, 0xffd23f), (14, 0xff7a1a), (19, 0x8a2a1a))):
                m.g('esf', q[0] + dx, y - r_ / 2 + 4, q[2] + dz, r_, r_, r_, c, 0, BRILHA if k < 2 else 0)
            feitos['explosoes'] += 1
    for i in range(200, N - 40, 330):   # destroços no chão
        sd = rng.choice((-1, 1)); q, yw = lado(i, sd * (m.W[i] + rng.uniform(14, 30)))
        if not m.livre(q[0], q[2], 8, 1.0): continue
        y = m.chao(q[0], q[2]) - 1.2; a = yw + rng.uniform(20, 160)
        nave(m, q[0], y, q[2], a, 0x6a6a70, 2.2)
        for k in range(3): m.g('esf', q[0] + rng.uniform(-3, 3), y + 1, q[2] + rng.uniform(-3, 3), 3 - k * 0.6, 2.2, 3, (0xff7a1a, 0xffd23f, 0xff4a1a)[k], 0, BRILHA)
        for k in range(6): m.g('esf', q[0] + k * 0.8, y + 4 + k * 4.5, q[2] + k * 0.5, 4 + k * 1.6, 4 + k * 1.2, 4 + k * 1.6, (0x3a3436, 0x4a4446, 0x5a5456)[k % 3])
        m.ocupar(q[0], q[2], 10); feitos['destrocos'] += 1
    for i in range(30, N - 10, 30):   # balizas de aterragem
        for sd in (-1, 1):
            q, yw = lado(i, sd * (m.W[i] + 2.2))
            if m.dist_pista(q[0], q[2])[0] < 1.0: continue
            y = m.chao(q[0], q[2])
            m.g('cil', q[0], y, q[2], 0.3, 1.6, 0.3, 0x2a2e34, 0, METAL)
            m.g('esf', q[0], y + 1.6, q[2], 0.5, 0.5, 0.5, 0xff3a2a if sd < 0 else 0x2aff6a, 0, BRILHA); feitos['balizas'] += 1
    # planetas e lua no horizonte (à frente da descida)
    fim = P[N - 1]; dirf = P[N - 1] - P[0]; dirf[1] = 0; dirf /= np.linalg.norm(dirf)
    for (dist, lat, alt, r_, c) in ((850, -300, 420, 380, 0xff9a5a), (800, 380, 300, 160, 0x7a5aff), (700, 120, 520, 70, 0xe8e0f0)):
        p = P[0] + dirf * dist + np.array([dirf[2], 0, -dirf[0]]) * lat
        m.g('esf', p[0], P[0][1] + alt, p[2], r_, r_, r_, c, 0, BRILHA)
    for n in m.novos: n.pop('br', None); n['gw'] = 1
    m.gravar(); print('  %d rochas facetadas' % n_r, feitos)


if __name__ == '__main__':
    fazer('ITM_Reentrada', 2077)
