# Ajudas comuns para os mapas "feitos à mão" (v0.7): as mesmas do mapa do Colégio (mapa_colgaia.py),
# mas presas a um mapa qualquer. Uso: K = Kit(m) ; K.G('caixa', ...) ; K.painel(...) ; K.parede(...)
import math
import numpy as np
from mapas_base import BRILHA, COLIDE, METAL

class Kit:
    def __init__(s, m, rng):
        s.m = m; s.P = m.pista; s.rng = rng; s.tirados = []

    # ---- índices da pista
    def idx(s, x, z):
        d, i = s.P.arvore.query([x, z]); return int(i)
    def faixa_idx(s, x0, z0, x1, z1):
        a, b = s.idx(x0, z0), s.idx(x1, z1)
        if b < a: b += s.P.N
        return [k % s.P.N for k in range(a, b + 1)]
    def ao_longo(s, ids, passo_m):
        return ids[::max(1, int(round(passo_m / 2.0)))]
    def lado(s, i, lat, alto=0.0):
        return s.P.ponto(i, lat, alto)

    # ---- igual ao ITMConstrutorMapa.InvadePista
    def invade(s, x, z, yaw, sx, sz, y0, y1, folga=0.9, teto=4.5):
        P = s.P
        r = math.radians(yaw); ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
        nu = max(1, min(60, math.ceil(sx / 2))); nv = max(1, min(60, math.ceil(sz / 2)))
        raio = math.hypot(sx, sz) * 0.5
        for i in P.arvore.query_ball_point([x, z], raio + float(P.W.max()) + 2):
            if y1 < P.P[i, 1] - 0.25 or y0 > P.P[i, 1] + teto: continue
            F = P.F[i]; Dd = P.D[i]
            for a in range(nu + 1):
                for b in range(nv + 1):
                    qx = x + ex[0] * ((a / nu - 0.5) * sx) + ez[0] * ((b / nv - 0.5) * sz)
                    qz = z + ex[1] * ((a / nu - 0.5) * sx) + ez[1] * ((b / nv - 0.5) * sz)
                    dx, dz = qx - P.P[i, 0], qz - P.P[i, 2]
                    if abs(dx * F[0] + dz * F[2]) < 1.6 and abs(dx * Dd[0] + dz * Dd[2]) < P.W[i] + folga: return True
        return False

    def altura_pista_perto(s, x, z, raio):
        """y mais alto da pista que passa debaixo deste sítio (ou None)"""
        l = s.P.arvore.query_ball_point([x, z], raio + float(s.P.W.max()))
        ys = [s.P.P[i, 1] for i in l if math.hypot(x - s.P.P[i, 0], z - s.P.P[i, 2]) < raio + s.P.W[i] + 1.5]
        return max(ys) if ys else None

    def G(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None, forcar=False):
        if forma != 'luz' and not forcar:
            yy0, yy1 = min(y, y + sy), max(y, y + sy)
            if s.invade(x, z, r, sx, sz, yy0, yy1):
                s.tirados.append((forma, round(x), round(z))); return False
            # v0.7.1: lajes grandes soltas por cima da estrada (até 14 m) = "tetos a voar" -> não
            if sx * sz > 6.0 and s.invade(x, z, r, sx, sz, yy0, yy1, folga=-0.5, teto=14.0):
                s.tirados.append((forma, round(x), round(z))); return False
        s.m.g(forma, x, y, z, sx, sy, sz, cor, r, flags, tex)
        return True

    def bloco(s, x, y0, z, sx, alto, sz, cor, r=0.0, flags=COLIDE, tex=None, teto=5.4):
        """bloco maciço (bancada, prédio...) que, se a pista passar por baixo, fica a 'teto' m por cima dela (túnel)"""
        y1 = y0 + alto
        if not s.invade(x, z, r, sx, sz, y0, y1):
            s.m.g('caixa', x, y0, z, sx, alto, sz, cor, r, flags, tex); return True
        yp = s.altura_pista_perto(x, z, max(sx, sz) * 0.6)
        if yp is None: return False
        nb = yp + teto
        if y1 - nb < 0.4: return False
        if s.invade(x, z, r, sx, sz, nb, y1): return False
        s.m.g('caixa', x, nb, z, sx, y1 - nb, sz, cor, r, flags, tex)
        return True

    def luz(s, x, y, z, alcance, intens, cor='fff4e0'):
        s.m.g('luz', x, y, z, alcance, intens, 1, cor)

    def painel(s, tex, x, y, z, larg, alt, yaw, esp=0.06, cor='3a3a3e', brilha=False):
        s.m.add('painel:' + tex, (x, y, z), yaw, (larg, alt, esp), int(cor, 16) | (BRILHA if brilha else 0))

    def parede(s, x0, z0, x1, z1, y, h, esp, cor, tex=None, colide=True, passo=6.0, folga=1.0):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, int(math.ceil(L / passo)))
        yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            cx = x0 + (x1 - x0) * (t0 + t1) / 2; cz = z0 + (z1 - z0) * (t0 + t1) / 2
            if s.invade(cx, cz, yaw, esp, L / n + 0.05, y, y + h, folga): continue
            s.m.g('caixa', cx, y, cz, esp, h, L / n + 0.05, cor, yaw, COLIDE if colide else 0, tex)

    def corredor(s, ids, alt, cor_parede, tex_parede=None, cor_teto='e8e8e4', luzes=True, folga_lado=2.4, esp=0.5, passo=4.0, cada_luz=4):
        """paredes dos dois lados + teto (laje) + painéis de luz, ao longo de um troço da pista (como o Setor D).
        v0.7.1: paredes descem até ao chão (não se vê lá para fora por baixo), troços sobrepostos nas curvas
        e teto com colisor (a câmara não o atravessa com o turbo)"""
        P = s.P
        for n_, i in enumerate(s.ao_longo(ids, passo)):
            p = P.P[i]; yaw = float(P.yaw[i]); w = float(P.W[i])
            for sd in (-1, 1):
                q = s.lado(i, sd * (w + folga_lado))
                y0 = min(p[1] - 0.4, s.m.chao(q[0], q[2]) - 0.3)
                s.m.g('caixa', q[0], y0, q[2], esp, p[1] + alt + 0.2 - y0, passo * 1.6 + 0.6, cor_parede, yaw, COLIDE, tex_parede)
            s.m.g('caixa', p[0], p[1] + alt, p[2], 2 * (w + folga_lado + 0.6), 0.4, passo * 1.6 + 0.6, cor_teto, yaw, COLIDE)
            if luzes and n_ % 2 == 0:
                s.m.g('caixa', p[0], p[1] + alt - 0.12, p[2], 3.0, 0.1, 1.0, 'fffbe8', yaw, BRILHA)
            if luzes and n_ % cada_luz == 1:
                s.luz(p[0], p[1] + alt - 1.0, p[2], 16, 1.8)
