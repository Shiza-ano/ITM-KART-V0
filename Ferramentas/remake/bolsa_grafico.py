"""21/12/2026 — BOLSA CRIPTO: ideia nova "DENTRO DO GRÁFICO" (o Augusto ainda vai decidir se o mapa fica).
A pista passa a correr DENTRO de um gráfico de cotações gigante (marca 'bc', corre por cima do JSON):
· velas japonesas gigantes (verdes a subir, vermelhas a cair) dos dois lados da estrada, com pavio, a seguir uma
  "cotação" que sobe e desce ao longo da volta — e a linha da média móvel em néon amarelo por cima delas
· moedas gigantes a rodar no ar (RodaY), o TOURO verde e o URSO vermelho em estátua na reta da meta
· painéis de cotações em LED (fitas a brilhar) nas paredes e um foguetão "TO THE MOON" a apontar para a lua
Uso: python3 Ferramentas/remake/bolsa_grafico.py
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rio_brasil import Mapa, rodar, BRILHA, METAL
import numpy as np
RODA_Y = 1 << 27
VERDE, VERMELHO, AMARELO, OURO = 0x1aff7a, 0xff2a4a, 0xffd23f, 0xf2c230


def estatua_touro(m, x, y, z, yw, cor):
    m.g('caixa', x, y + 1.2, z, 2.6, 2.4, 5.0, cor, yw, METAL | BRILHA)                       # corpo
    dx, dz = rodar(0, 3.0, yw); m.g('caixa', x + dx, y + 2.2, z + dz, 1.8, 1.8, 1.8, cor, yw, METAL | BRILHA)   # cabeça
    for sd in (-1, 1):
        hx, hz = rodar(sd * 1.1, 3.2, yw); m.g('cone', x + hx, y + 3.0, z + hz, 0.5, 1.6, 0.5, 0xf4f0e0, yw)          # chifres
        for fr in (-1, 1):
            lx, lz = rodar(sd * 0.9, fr * 1.8, yw); m.g('cil', x + lx, y - 0.2, z + lz, 0.6, 1.6, 0.6, cor, yw, METAL | BRILHA)
    m.g('caixa', x, y - 0.4, z, 4, 0.6, 7, 0x2a2e3a, yw, METAL)                              # pedestal


def estatua_urso(m, x, y, z, yw, cor):
    m.g('esf', x, y + 1.0, z, 3.2, 3.2, 4.4, cor, yw, METAL | BRILHA)
    dx, dz = rodar(0, 2.4, yw); m.g('esf', x + dx, y + 2.6, z + dz, 2.0, 2.0, 2.0, cor, yw, METAL | BRILHA)
    for sd in (-1, 1):
        ox, oz = rodar(sd * 0.7, 2.4, yw); m.g('esf', x + ox, y + 3.6, z + oz, 0.7, 0.7, 0.4, cor, yw, METAL | BRILHA)   # orelhas
    m.g('caixa', x, y - 0.4, z, 4, 0.6, 6, 0x2a2e3a, yw, METAL)


def fazer(nome, seed):
    f = Mapa(nome).f; orig = json.load(open(f)); m = Mapa(nome)
    m.d = orig; m.d['objs'] = [o for o in orig['objs'] if not o.get('bc')]
    oc = [(o['p'][0], o['p'][2], 0.5 * math.hypot(o['s'][0], o['s'][2])) for o in m.d['objs']
          if o['t'].split(':')[0] in ('g_caixa', 'g_cil', 'g_esf') and o['s'][1] > 1.2 and 0.8 < 0.5 * math.hypot(o['s'][0], o['s'][2]) < 60]
    m.ocup = np.array(oc) if oc else np.zeros((0, 3))
    rng = random.Random(seed); N, P = m.N, m.P; feitos = dict(velas=0, moedas=0, paineis=0)
    def lado(i, d):
        fr = P[(i + 2) % N] - P[i - 2]; fr[1] = 0; fr /= np.linalg.norm(fr) + 1e-9
        return P[i] + np.array([fr[2], 0, -fr[0]]) * d, math.degrees(math.atan2(fr[0], fr[2]))
    preco = 9.0; media = []
    for i in range(0, N, 6):
        abre = preco; preco = max(4.0, min(22.0, preco + rng.gauss(0.25, 2.6))); sobe = preco >= abre
        lo, hi = min(abre, preco), max(abre, preco)
        for sd in (-1, 1):
            q, yw = lado(i, sd * (m.W[i] + 6.5))
            if not m.livre(q[0], q[2], 1.8, 0.5): continue
            y = m.chao(q[0], q[2]); c = VERDE if sobe else VERMELHO
            m.g('caixa', q[0], y + lo, q[2], 4.2, max(1.0, hi - lo), 4.2, c, yw, BRILHA)                  # corpo da vela
            m.g('cil', q[0], y + max(2.5, lo - rng.uniform(1, 4)), q[2], 0.6, (hi - lo) + rng.uniform(3, 7), 0.6, c, yw, BRILHA)   # pavio
            if sd == 1: media.append((q[0], y + (lo + hi) / 2 + 3, q[2]))
            feitos['velas'] += 1
    for k in range(1, len(media)):   # média móvel em néon (segmentos curtos)
        a, b = np.array(media[k - 1]), np.array(media[k]); d = np.linalg.norm(b - a)
        if d > 30: continue
        c = (a + b) / 2; yw = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
        m.g('caixa', c[0], c[1] - 0.2, c[2], 0.4, 0.4, d + 0.4, AMARELO, yw, BRILHA)
    for i in range(30, N, 55):   # moedas gigantes a rodar
        sd = rng.choice((-1, 1)); q, yw = lado(i, sd * (m.W[i] + rng.uniform(14, 30))); y = m.chao(q[0], q[2])
        r_ = rng.uniform(6, 10)
        m.g('cilh', q[0], y + 8 + r_, q[2], r_, r_, 1.2, OURO, yw, METAL | RODA_Y)
        feitos['moedas'] += 1
    for i in range(15, N, 90):   # painéis de cotações em LED
        sd = rng.choice((-1, 1)); q, yw = lado(i, sd * (m.W[i] + 3.5))
        if not m.livre(q[0], q[2], 2, 0.5): continue
        y = m.chao(q[0], q[2])
        m.g('caixa', q[0], y, q[2], 0.4, 4.5, 0.4, 0x2a2e3a, yw, METAL)
        m.g('caixa', q[0], y + 4.5, q[2], 10, 2.4, 0.4, 0x0a0e18, yw + 90, METAL)
        for k in range(3):
            m.g('caixa', q[0], y + 4.9 + k * 0.6, q[2], 9.4, 0.3, 0.45, (VERDE, VERMELHO, AMARELO)[(k + i) % 3], yw + 90, BRILHA)
        feitos['paineis'] += 1
    q, yw = lado(int(N * 0.02), 22); y = m.chao(q[0], q[2]); estatua_touro(m, q[0], y, q[2], yw + 200, 0x1fbf6a)
    q, yw = lado(int(N * 0.02), -22); y = m.chao(q[0], q[2]); estatua_urso(m, q[0], y, q[2], yw + 160, 0xd8304a)
    q, yw = lado(int(N * 0.5), 40); y = m.chao(q[0], q[2])   # foguetão TO THE MOON
    m.g('cil', q[0], y, q[2], 5, 24, 5, 0xf0f0f4, 0, METAL); m.g('cone', q[0], y + 24, q[2], 5, 8, 5, 0xff2a4a, 0)
    for sd in (-1, 1):
        dx, dz = rodar(sd * 3.2, 0, yw); m.g('pir', q[0] + dx, y, q[2] + dz, 2.6, 7, 1.0, 0xff2a4a, yw)
    m.g('esf', q[0], y - 1, q[2], 6, 4, 6, 0xff9a2a, 0, BRILHA)
    m.g('esf', P[0][0] + 260, P[0][1] + 260, P[0][2] - 200, 90, 90, 90, 0xf4f0dc, 0, BRILHA)   # a lua
    for n in m.novos: n.pop('br', None); n['bc'] = 1
    m.gravar(); print(' ', feitos)


if __name__ == '__main__':
    fazer('ITM_BolsaCripto', 1009)
