"""21/12/2026 — ESPECTRO e ESPECTRO A-B com ar de SUPERVILÃO (o Augusto: "gosto do Espectro a observar, mas quero o máximo
de coisas para deixar esse ar de vilão — é o melhor mapa"). Corre por cima do JSON (marca 'ev2').
· o ESPECTRO GIGANTE no céu (espectro_gigante: cabeça que segue a câmara, olhos magenta a brilhar)
· a CIDADELA: torre negra de 140 m com agulhas, anéis de runas e o OLHO roxo no topo, muralhas e portão
· o EXÉRCITO: soldados Team Espectro (3 m, capuz, olhos e lança) em formação de 3 filas dos dois lados da pista
· o TRONO gigante, PORTAIS (anéis a brilhar), RAIOS roxos parados no ar e ILHAS de rocha a flutuar
Uso: python3 Ferramentas/remake/espectro_vilao.py
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rio_brasil import Mapa, rodar, BRILHA, METAL
import numpy as np
ROXO, MAGENTA, NEGRO, MANTO = 0xb04aff, 0xff2aff, 0x0c0814, 0x2a1048


def soldado(m, x, y, z, yw, e=1.0):
    m.g('cil', x, y, z, 0.9 * e, 2.2 * e, 0.7 * e, MANTO, yw)
    m.g('cone', x, y + 2.0 * e, z, 0.95 * e, 1.2 * e, 0.95 * e, MANTO, yw)
    dx, dz = rodar(0, 0.32 * e, yw)
    for s in (-1, 1):
        ox, oz = rodar(s * 0.15 * e, 0.36 * e, yw)
        m.g('esf', x + ox, y + 2.25 * e, z + oz, 0.14 * e, 0.07 * e, 0.07 * e, MAGENTA, yw, BRILHA)
    lx, lz = rodar(0.6 * e, 0.1, yw)
    m.g('cil', x + lx, y, z + lz, 0.08 * e, 3.6 * e, 0.08 * e, 0x2a2a30, 0, METAL)
    m.g('cone', x + lx, y + 3.6 * e, z + lz, 0.22 * e, 0.6 * e, 0.22 * e, ROXO, 0, BRILHA)


def torre(m, x, y, z):
    m.g('caixa', x, y, z, 60, 10, 60, NEGRO, 0, METAL)                                   # base / muralha
    for k in range(8):   # agulhas à volta
        a = k * math.pi / 4; px, pz = x + math.cos(a) * 26, z + math.sin(a) * 26
        m.g('caixa', px, y + 10, pz, 6, 40 + (k % 3) * 12, 6, NEGRO, math.degrees(a), METAL)
        m.g('pir', px, y + 50 + (k % 3) * 12, pz, 6, 16, 6, NEGRO, math.degrees(a), METAL)
    for k, (w, h) in enumerate(((30, 45), (22, 40), (14, 35))):
        yy = y + 10 + sum(hh for _, hh in ((30, 45), (22, 40), (14, 35))[:k])
        m.g('caixa', x, yy, z, w, h, w, NEGRO, 45 * k, METAL)
        m.g('caixa', x, yy + h - 1.5, z, w + 1.2, 1.2, w + 1.2, ROXO, 45 * k, BRILHA)      # anel de runas
    m.g('pir', x, y + 130, z, 14, 26, 14, NEGRO, 0, METAL)
    m.g('esf', x, y + 112, z, 16, 16, 16, MAGENTA, 0, BRILHA)                              # o OLHO
    m.g('esf', x, y + 112, z, 6, 18, 6, 0x0a0010, 0)                                       # pupila em fenda


def trono(m, x, y, z, yw):
    m.g('caixa', x, y, z, 14, 6, 10, NEGRO, yw, METAL)
    bx, bz = rodar(0, -4.5, yw); m.g('caixa', x + bx, y + 6, z + bz, 14, 22, 2, NEGRO, yw, METAL)
    for s in (-1, 1):
        ax, az = rodar(s * 6.5, 0, yw); m.g('caixa', x + ax, y + 6, z + az, 1.5, 4, 10, NEGRO, yw, METAL)
        px, pz = rodar(s * 6.5, -4.5, yw); m.g('cone', x + px, y + 28, z + pz, 2.5, 8, 2.5, ROXO, yw, BRILHA)
    cx, cz = rodar(0, -3.4, yw); m.g('esf', x + cx, y + 20, z + cz, 4, 4, 1, MAGENTA, yw, BRILHA)


def portal(m, x, y, z, yw, r=7):
    for k in range(20):
        a = k * 2 * math.pi / 20; dx, dz = rodar(math.cos(a) * r, 0, yw)
        m.g('esf', x + dx, y + r + math.sin(a) * r, z + dz, 1.4, 1.4, 1.4, ROXO, 0, BRILHA)
    m.g('cilh', x, y + r, z, r * 1.8, r * 1.8, 0.2, 0x3a0a5a, yw + 90, BRILHA)


def raio(m, x, y, z, alt, rng):
    px, pz, py = x, z, y + alt
    for k in range(7):
        nx, nz, ny = px + rng.uniform(-6, 6), pz + rng.uniform(-6, 6), py - alt / 7
        mx, mz = (px + nx) / 2, (pz + nz) / 2; d = math.hypot(nx - px, nz - pz)
        m.g('caixa', mx, ny, mz, 0.6, alt / 7 + 1, 0.6, 0xe8b0ff, 0, BRILHA); px, pz, py = nx, nz, ny


def fazer(nome, seed, n_exercito_cada, escala_ceu):
    f = Mapa(nome).f; orig = json.load(open(f)); m = Mapa(nome)
    m.d = orig; m.d['objs'] = [o for o in orig['objs'] if not o.get('ev2')]
    oc = [(o['p'][0], o['p'][2], 0.5 * math.hypot(o['s'][0], o['s'][2])) for o in m.d['objs']
          if o['t'].split(':')[0] in ('g_caixa', 'g_cil', 'g_esf', 'g_pir', 'g_cone') and o['s'][1] > 1.2 and 0.8 < 0.5 * math.hypot(o['s'][0], o['s'][2]) < 60]
    m.ocup = np.array(oc) if oc else np.zeros((0, 3))
    rng = random.Random(seed); N, P = m.N, m.P; feitos = dict(soldados=0, portais=0, raios=0, ilhas=0)
    lo, hi = P[:, [0, 2]].min(0), P[:, [0, 2]].max(0); cen = (lo + hi) / 2; tam = float(max(hi - lo))
    def lado(i, d):
        fr = P[(i + 2) % N] - P[i - 2]; fr = fr.copy(); fr[1] = 0; fr /= np.linalg.norm(fr) + 1e-9
        return P[i] + np.array([fr[2], 0, -fr[0]]) * d, math.degrees(math.atan2(fr[0], fr[2]))
    ymed = float(np.median(P[:, 1]))
    # Espectro gigante: do lado oposto à partida, a olhar para o centro
    d0 = cen - P[0][[0, 2]]; d0 /= np.linalg.norm(d0) + 1e-9
    gx, gz = cen + d0 * (tam * 0.55 + 120)
    yw = math.degrees(math.atan2(cen[0] - gx, cen[1] - gz))
    m.novos.append(dict(t='espectro_gigante', p=[round(float(gx), 2), round(ymed + 20, 2), round(float(gz), 2)], r=round(yw, 1), s=[1, round(260 * escala_ceu, 1), 1], c=0, br=1))
    # cidadela: ao lado, longe da pista
    a = math.atan2(d0[1], d0[0]) + 1.2; tx, tz = cen + np.array([math.cos(a), math.sin(a)]) * (tam * 0.5 + 90)
    torre(m, float(tx), float(m.chao(tx, tz)) - 2, float(tz))
    # trono perto da meta (ou da linha de partida/chegada nas 3 voltas)
    q, yw = lado(N - 25 if nome.endswith('AB') else 8, 32); trono(m, q[0], m.chao(q[0], q[2]), q[2], yw + 90)
    # exército em formação ao longo da pista
    for sd in (-1, 1):
        cnt = 0
        for i in range(30, N - 30, max(3, N // 60)):
            if cnt >= n_exercito_cada: break
            base, yw = lado(i, sd * (m.W[i] + 9))
            if not m.livre(base[0], base[2], 3, 0.5): continue
            olhar = yw + (90 if sd < 0 else -90)
            for fila in range(3):
                for k in (-1, 0, 1):
                    q, _ = lado(i, sd * (m.W[i] + 9 + fila * 3)); ox, oz = rodar(k * 2.6, 0, yw)
                    x, z = q[0] + ox, q[2] + oz
                    if m.dist_pista(x, z)[0] < 5: continue
                    soldado(m, x, m.chao(x, z), z, olhar, 1.4); feitos['soldados'] += 1
            m.ocupar(base[0], base[2], 6); cnt += 1
    # portais, raios e ilhas a flutuar
    for i in range(60, N - 40, max(40, N // 7)):
        q, yw = lado(i, rng.choice((-1, 1)) * (m.W[i] + 26))
        if m.livre(q[0], q[2], 8, 0.5): portal(m, q[0], m.chao(q[0], q[2]), q[2], yw); feitos['portais'] += 1
    for k in range(10):
        x, z = cen + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * (tam * 0.6 + 60)
        if m.dist_pista(x, z)[0] < 30: continue
        raio(m, x, m.chao(x, z), z, 90, rng); feitos['raios'] += 1
    for k in range(14):
        x, z = cen + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * (tam * 0.55 + 40)
        if m.dist_pista(x, z)[0] < 25: continue
        y = m.chao(x, z) + rng.uniform(35, 80); r = rng.uniform(8, 18)
        m.g('cone', x, y, z, r * 2, -r * 1.6, r * 2, 0x3a2a40, 0, 0, 'rocha_vulcanica')
        m.g('caixa', x, y, z, r * 1.7, 0.6, r * 1.7, 0x1a0a28, rng.uniform(0, 90))
        m.g('cone', x, y + 0.6, z, 2.5, 9, 2.5, ROXO, 0, BRILHA); feitos['ilhas'] += 1
    for n in m.novos: n.pop('br', None); n['ev2'] = 1
    m.gravar(); print(' ', feitos)


if __name__ == '__main__':
    fazer('ITM_Espectro', 666, 10, 1.0)
    fazer('ITM_EspectroAB', 667, 22, 1.4)
