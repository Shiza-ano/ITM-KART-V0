# Carros novos (folha de ideias do grupo): Foguete, JDM 09, Cachorro-Quente, Fusca Azul, Bolha, Chuveiro e Tanque.
# Mesmo referencial dos outros (cm, kart clássico: x direita, y cima, z frente). O piloto fica sentado por volta de
# z -50..-15 (tronco) e a cabeça chega a y ~120, por isso os carros fechados têm a cabine em vidro.
import math, random
from carros_especiais import Carro, RODAS, interp, sub, add, mul, cross, dot, barra, jantes, lathe

MATS_NOVOS = {
    'x_vidro': ('#a9d6f5', 0.95, 0.3, None, 0, None, 0.32), 'x_preto': ('#15161b', 0.55, 0.2, None, 0, None),
    'x_interior': ('#1c1c22', 0.25, 0.0, None, 0, None), 'x_cromado': ('#d8dde5', 0.95, 1.0, None, 0, None),
    'x_farol': ('#ffffff', 0.9, 0.0, '#fff6dd', 2.2, None), 'x_farolin': ('#ff2a2a', 0.9, 0.0, '#ff1a1a', 2.6, None),
    'x_coroa': ('#ffffff', 0.6, 0.0, None, 0, 'coroa'), 'x_logo': ('#ffffff', 0.6, 0.0, None, 0, 'logo'),
    'x_jante': ('#2b2e36', 0.8, 0.8, None, 0, None), 'x_borracha': ('#1b1b1f', 0.3, 0.0, None, 0, None),
    # Foguete
    'o_azul': ('#2b3fd0', 0.85, 0.4, None, 0, None), 'o_amarelo': ('#ffd23f', 0.7, 0.2, None, 0, None),
    'o_chama': ('#ffb020', 0.6, 0.0, '#ff7a10', 3.0, None), 'o_chama2': ('#fff2a0', 0.6, 0.0, '#ffe080', 3.0, None),
    # JDM 09
    'j_vermelho': ('#c8102e', 0.88, 0.35, None, 0, None), 'j_preto_brilho': ('#101114', 0.9, 0.3, None, 0, None),
    # Cachorro-quente
    'h_pao': ('#e0a35a', 0.35, 0.0, None, 0, None), 'h_pao_escuro': ('#b8732f', 0.35, 0.0, None, 0, None),
    'h_salsicha': ('#c4502e', 0.6, 0.0, None, 0, None), 'h_mostarda': ('#ffcf1f', 0.6, 0.0, None, 0, None),
    'h_ketchup': ('#d1121c', 0.75, 0.0, None, 0, None), 'h_alface': ('#4caf3a', 0.5, 0.0, None, 0, None),
    # Fusca
    'u_azul': ('#7db6e8', 0.85, 0.3, None, 0, None), 'u_creme': ('#f4ead2', 0.5, 0.0, None, 0, None),
    # Bolha
    'b_menta': ('#7fd6c2', 0.85, 0.3, None, 0, None), 'b_branco': ('#f6f6f2', 0.6, 0.1, None, 0, None),
    'b_bolha': ('#ffffff', 0.95, 0.0, None, 0, 'bolha', 0.3), 'b_brilho': ('#ffffff', 1.0, 0.0, '#ffffff', 1.5, None, 0.75),
    'j_vidro': ('#18202c', 0.95, 0.4, None, 0, None, 0.55),
    # detalhes comuns: matrícula e néons por baixo
    'x_placa': ('#f4f4f2', 0.5, 0.0, None, 0, None), 'x_placa_azul': ('#2b2f8f', 0.5, 0.0, None, 0, None),
    'n_ciano': ('#40e0ff', 0.6, 0.0, '#40e0ff', 3.0, None), 'n_rosa': ('#ff40c8', 0.6, 0.0, '#ff40c8', 3.0, None),
    'n_verde': ('#40ff80', 0.6, 0.0, '#40ff80', 3.0, None), 'n_amarelo': ('#ffd23f', 0.6, 0.0, '#ffc020', 3.0, None),
    'n_azul': ('#4080ff', 0.6, 0.0, '#4080ff', 3.0, None), 'n_laranja': ('#ff9f1c', 0.6, 0.0, '#ff8a10', 3.0, None),
    # Chuveiro
    'c_esmalte': ('#f7f7f4', 0.9, 0.1, None, 0, None), 'c_agua': ('#7fd0ff', 0.95, 0.1, None, 0, None, 0.55),
    'c_espuma': ('#ffffff', 0.4, 0.0, None, 0, None), 'c_ouro': ('#e8b43a', 0.85, 0.9, None, 0, None),
    'c_pato': ('#ffd23f', 0.6, 0.0, None, 0, None), 'c_bico': ('#ff8a12', 0.6, 0.0, None, 0, None),
    'c_toalha': ('#e63946', 0.2, 0.0, None, 0, None), 'c_gota': ('#9fdcff', 0.9, 0.1, None, 0, None, 0.6),
    # Tanque
    't2_verde': ('#56632f', 0.35, 0.1, None, 0, None), 't2_verde_escuro': ('#3b4520', 0.35, 0.1, None, 0, None),
    't2_areia': ('#9a8a55', 0.35, 0.1, None, 0, None), 't2_lagarta': ('#2a2b2e', 0.4, 0.5, None, 0, None),
    't2_metal': ('#5d6066', 0.6, 0.7, None, 0, None),
}

def zs_de(z0, z1, passo=2.5):
    l = []; z = z0
    while z > z1: l.append(z); z -= passo
    l.append(z1)
    return l

def arco(z, folga=4.5):
    y = None
    for zc, r, xc, xo in RODAS:
        R = r + folga
        if abs(z - zc) < R:
            h = r + math.sqrt(R * R - (z - zc) ** 2) - 1.5
            y = h if y is None else max(y, h)
    return y

def corpo(c, K, mats, cockpit=None, arcos=True, passo=2.5, yc_cockpit=30, wt_cockpit=41):
    """Carroçaria por secções (como a do Fúria). mats: (fundo, saia, lado, ombro, topo, interior)."""
    zs = zs_de(K[0][0], K[-1][0], passo)
    def anel(z):
        yb, wb, yl, wl, ys, ws, yt, wt, yc = interp(K, z)
        a = arco(z) if arcos else None
        if a is not None:
            yb = max(yb, a); yl = max(yl, min(a + 3, ys - 4))
        dentro = cockpit is not None and cockpit[1] < z < cockpit[0]
        if dentro: yc = yc_cockpit; wt = min(wt, wt_cockpit)
        return [(0, yb), (wb, yb), (wl, yl), (ws, ys), (wt, yt), (0, yc)], dentro
    aneis = [anel(z) for z in zs]
    grupos = {}
    for k in range(len(zs) - 1):
        (pa, da), (pb, db) = aneis[k], aneis[k + 1]
        za, zb = zs[k], zs[k + 1]
        for lado in (1, -1):
            for i in range(5):
                a0 = (lado * pa[i][0], pa[i][1], za); a1 = (lado * pa[i + 1][0], pa[i + 1][1], za)
                b0 = (lado * pb[i][0], pb[i][1], zb); b1 = (lado * pb[i + 1][0], pb[i + 1][1], zb)
                fora = sub(mul(add(a0, a1), 0.5), (0, 30, (za + zb) / 2))
                if i == 4: fora = (lado * 0.2, 1, 0) if not (da or db) else (-lado * 1, 0.6, 0)
                if i == 0: fora = (0, -1, 0)
                gk = (lado, i, da or db)
                if gk not in grupos: grupos[gk] = c.novo_grupo()
                m = mats[5] if (i == 4 and (da or db)) else mats[i]
                c.quad(m, a0, a1, b1, b0, fora, grupos[gk])
    for k, sinal in ((0, 1), (len(zs) - 1, -1)):
        p, _ = aneis[k]; z = zs[k]; g = c.novo_grupo()
        ring = [(x, y) for x, y in p] + [(-x, y) for x, y in reversed(p[1:-1])]
        cy = sum(y for _, y in ring) / len(ring)
        for i in range(len(ring)):
            x0, y0 = ring[i]; x1, y1 = ring[(i + 1) % len(ring)]
            a, b, d = (0, cy, z), (x0, y0, z), (x1, y1, z)
            if cross(sub(b, a), sub(d, a))[2] * sinal < 0: b, d = d, b
            c.tri(mats[2] if sinal > 0 else mats[0], a, b, d, g)
    if cockpit:
        for zc, sinal in ((cockpit[0], -1), (cockpit[1], 1)):
            p, _ = anel(zc + sinal * 3)
            yt, wt = p[4][1], p[4][0]
            c.quad(mats[5], (-wt, yc_cockpit, zc), (wt, yc_cockpit, zc), (wt, yt, zc), (-wt, yt, zc), (0, 0, sinal))
    return anel

def cabine(c, base, topo, mat_vidro='x_vidro', mat_teto=None, mat_pilar='x_preto', espessura_teto=4):
    """Cabine de vidro: base = (z_frente, z_tras, y, meia_largura); topo = (z_frente, z_tras, y, meia_largura)."""
    zf0, zt0, y0, w0 = base; zf1, zt1, y1, w1 = topo
    A = [(-w0, y0, zf0), (w0, y0, zf0), (w0, y0, zt0), (-w0, y0, zt0)]
    B = [(-w1, y1, zf1), (w1, y1, zf1), (w1, y1, zt1), (-w1, y1, zt1)]
    c.quad(mat_vidro, A[0], A[1], B[1], B[0], (0, 0.5, 1))          # para-brisas
    c.quad(mat_vidro, A[2], A[3], B[3], B[2], (0, 0.5, -1))         # vidro de trás
    c.quad(mat_vidro, A[1], A[2], B[2], B[1], (1, 0.3, 0))          # lado direito
    c.quad(mat_vidro, A[3], A[0], B[0], B[3], (-1, 0.3, 0))         # lado esquerdo
    if mat_teto:
        c.prim('Cube', mat_teto, (0, y1 + espessura_teto / 2, (zf1 + zt1) / 2), (0, 0, 0), (2 * w1 + 6, espessura_teto, zf1 - zt1 + 8), 'Teto')
    for i in range(4):
        barra(c, mat_pilar, A[i], B[i], 7, nome='Pilar')
    zm0, zm1 = (zf0 + zt0) / 2, (zf1 + zt1) / 2
    for s in (1, -1):
        barra(c, mat_pilar, (s * w0, y0, zm0), (s * w1, y1, zm1), 3, nome='PilarB')

def volante(c, z=18, y=55, mat='x_preto'):
    c.prim('Cylinder', mat, (0, y, z), (60, 0, 0), (21, 1.2, 21), 'Volante')
    c.prim('Cylinder', 'x_interior', (0, y + 0.5, z + 0.6), (60, 0, 0), (13, 1.4, 13), 'VolanteMiolo')
    c.prim('Cylinder', mat, (0, y - 5, z + 8), (60, 0, 0), (4, 8, 4), 'Coluna')

def farol_redondo(c, x, y, z, r=7, rot=(90, 0, 0)):
    c.prim('Cylinder', 'x_cromado', (x, y, z), rot, (r * 2 + 2, 1.2, r * 2 + 2), 'FarolAro')
    c.prim('Sphere', 'x_farol', (x, y, z + 0.8), (0, 0, 0), (r * 2, r * 2, 3), 'Farol')

# ================================================================== Foguete (carro-foguete)
def foguete():
    c = Carro('Foguete')
    K = [(104, 16, 38, 20, 44, 32, 46, 36, 38, 38), (95, 9, 50, 14, 55, 38, 56, 44, 46, 47), (70, 8, 53, 15, 58, 42, 58, 48, 46, 51),
         (40, 8, 53, 16, 57, 42, 57, 47, 42, 49), (-50, 8, 54, 16, 58, 46, 58, 53, 42, 55), (-82, 8, 55, 16, 60, 50, 60, 58, 46, 60),
         (-100, 13, 50, 19, 55, 50, 55, 57, 44, 58)]
    corpo(c, K, ('x_preto', 'x_preto', 'o_azul', 'o_azul', 'o_azul', 'x_interior'), cockpit=(26, -50))
    # riscas amarelas a todo o comprimento
    for s in (1, -1):
        c.prim('Cube', 'o_amarelo', (s * 14, 50.8, 68), (-8, 0, 0), (8, 1, 50), 'Risca')
        c.prim('Cube', 'o_amarelo', (s * 14, 57.5, -72), (6, 0, 0), (8, 1, 40), 'Risca')
        c.prim('Cube', 'o_amarelo', (s * 58.6, 30, -10), (0, 0, 0), (1.5, 6, 150), 'RiscaLado')
        # guarda-lamas largos
        c.prim('Sphere', 'o_azul', (s * 50, 30, 58.6), (0, 0, 0), (22, 26, 44), 'GuardaLamas')
        c.prim('Sphere', 'o_azul', (s * 51, 34, -68.1), (0, 0, 0), (24, 30, 50), 'GuardaLamas')
        farol_redondo(c, s * 32, 36, 98, 6, (80, 0, 0))
        c.prim('Cube', 'x_farolin', (s * 34, 48, -100.5), (0, 0, 0), (22, 4, 1.5), 'Farolim')
        # aileron alto
        c.prim('Cube', 'x_preto', (s * 30, 68, -92), (0, 0, 0), (3, 22, 6), 'ApoioAileron')
        c.prim('Cube', 'o_amarelo', (s * 54, 79, -94), (0, 0, 0), (2, 12, 24), 'PlacaAileron')
        # entradas de ar no capô
        c.prim('Cube', 'x_preto', (s * 24, 49.6, 45), (-6, s * 8, 0), (14, 2, 18), 'Entrada')
    c.prim('Cube', 'x_preto', (0, 78, -94), (-6, 0, 0), (110, 3, 22), 'Aileron')
    # para-choques grande à frente e santantónio
    c.prim('Capsule', 'x_preto', (0, 16, 103), (0, 0, 90), (14, 46, 14), 'ParaChoques')
    for s in (1, -1):
        barra(c, 'x_preto', (s * 34, 54, -54), (s * 28, 92, -58), 5, nome='SantoAntonio')
    barra(c, 'x_preto', (-28, 92, -58), (28, 92, -58), 5, nome='SantoAntonio')
    # propulsor: tubeira cromada com chama
    c.prim('Cylinder', 'x_cromado', (0, 36, -103), (90, 0, 0), (26, 6, 26), 'Propulsor')
    c.prim('Cylinder', 'x_preto', (0, 36, -109.2), (90, 0, 0), (20, 0.5, 20), 'PropulsorBoca')
    c.prim('Sphere', 'o_chama', (0, 36, -118), (0, 0, 0), (18, 18, 26), 'Chama')
    c.prim('Sphere', 'o_chama2', (0, 36, -112), (0, 0, 0), (11, 11, 14), 'ChamaMiolo')
    c.prim('Quad', 'x_coroa', (0, 50.6, 70), (90 - 8, 0, 0), (26, 26, 1), 'Coroa')
    for s in (1, -1):
        c.prim('Quad', 'x_logo', (s * 58.9, 39, -8), (0, -s * 90, 0), (26, 13, 1), 'Logo')
    volante(c)
    c.prim('Cube', 'x_interior', (0, 52, -46), (-12, 0, 0), (40, 40, 9), 'Banco')
    jantes(c, 'o_amarelo', 'x_cromado', None)
    return c

# ================================================================== JDM 09 (sedan de 2009, sem marcas)
def jdm():
    c = Carro('JDM09')
    K = [(104, 12, 40, 16, 46, 26, 48, 30, 40, 30), (96, 8, 50, 13, 55, 33, 56, 38, 46, 40), (70, 7, 53, 14, 57, 41, 57, 46, 46, 48),
         (34, 7, 53, 15, 57, 47, 57, 51, 46, 52), (-78, 7, 54, 15, 57, 49, 57, 53, 46, 54), (-96, 9, 52, 16, 55, 48, 55, 52, 46, 53),
         (-105, 14, 46, 19, 50, 45, 50, 49, 42, 49)]
    corpo(c, K, ('x_preto', 'j_preto_brilho', 'j_vermelho', 'j_vermelho', 'j_vermelho', 'x_interior'))
    cabine(c, (40, -86, 51, 47), (-2, -54, 124, 36), mat_vidro='j_vidro', mat_teto='j_vermelho', mat_pilar='j_preto_brilho', espessura_teto=6)
    for s in (1, -1):
        # faróis em triângulo e farolins
        c.prim('Cube', 'x_vidro', (s * 38, 37.5, 93), (-16, s * 22, s * 4), (26, 4, 12), 'FarolCaixa')
        c.prim('Cube', 'x_farol', (s * 40, 38.2, 93.5), (-16, s * 22, s * 4), (16, 2, 8), 'Farol')
        c.prim('Cube', 'x_farolin', (s * 40, 46, -102), (0, s * -20, 0), (26, 5, 3), 'Farolim')
        # linhas das portas, puxadores e espelhos
        c.prim('Cube', 'x_preto', (s * 57.4, 32, 2), (0, 0, 0), (0.6, 30, 1), 'Porta')
        c.prim('Cube', 'x_preto', (s * 57.4, 32, -40), (0, 0, 0), (0.6, 30, 1), 'Porta')
        c.prim('Cube', 'x_cromado', (s * 57.6, 42, -12), (0, 0, 0), (1, 2, 8), 'Puxador')
        c.prim('Cube', 'x_cromado', (s * 57.6, 42, -52), (0, 0, 0), (1, 2, 8), 'Puxador')
        c.prim('Sphere', 'j_vermelho', (s * 54, 60, 26), (0, s * 10, 0), (12, 8, 8), 'Espelho')
        # aileron JDM
        c.prim('Cube', 'j_preto_brilho', (s * 30, 60, -96), (0, 0, 0), (3, 14, 6), 'ApoioAileron')
        c.prim('Cube', 'j_preto_brilho', (s * 48, 66, -98), (0, 0, 0), (2, 8, 16), 'PlacaAileron')
        # saias laterais
        c.prim('Cube', 'j_preto_brilho', (s * 56.5, 11, -5), (0, 0, 0), (4, 5, 80), 'Saia')
    c.prim('Cube', 'j_preto_brilho', (0, 68, -98), (-8, 0, 0), (98, 2.5, 16), 'Aileron')
    c.prim('Cube', 'x_preto', (0, 22, 102.5), (0, 0, 0), (60, 10, 3), 'Grelha')
    c.prim('Cube', 'j_preto_brilho', (0, 8, 100), (0, 0, 0), (96, 3, 10), 'Splitter')
    c.prim('Cylinder', 'x_cromado', (24, 15, -104), (90, 0, 0), (12, 4, 12), 'Escape')
    c.prim('Cylinder', 'x_preto', (24, 15, -108.2), (90, 0, 0), (9, 0.5, 9), 'EscapeFuro')
    c.prim('Quad', 'x_coroa', (0, 47.6, 66), (90 - 10, 0, 0), (22, 22, 1), 'Coroa')
    volante(c, z=20, y=58)
    jantes(c, 'j_preto_brilho', 'x_cromado', 'j_vermelho')
    return c

# ================================================================== Cachorro-quente
def hotdog():
    c = Carro('HotDog')
    # pão: base e duas metades
    c.prim('Sphere', 'h_pao', (0, 22, -5), (0, 0, 0), (112, 34, 200), 'PaoBase')
    for s in (1, -1):
        c.prim('Capsule', 'h_pao', (s * 40, 40, -5), (90, 0, 0), (40, 92, 46), 'PaoMetade')
        c.prim('Capsule', 'h_pao_escuro', (s * 41, 48, -5), (90, 0, 0), (34, 86, 34), 'PaoTopo')
        c.prim('Capsule', 'h_alface', (s * 24, 42, -5), (90, 0, 0), (12, 88, 22), 'Alface')
    # salsicha gigante ao centro (o piloto vai em cima)
    c.prim('Capsule', 'h_salsicha', (0, 40, 0), (90, 0, 0), (36, 118, 36), 'Salsicha')
    # mostarda e ketchup em zigue-zague
    for i in range(10):
        z0 = 112 - i * 9; z1 = z0 - 9
        if 15 < z0 < 30: continue
        x0, x1 = (8 if i % 2 == 0 else -8), (-8 if i % 2 == 0 else 8)
        barra(c, 'h_mostarda', (x0, 57, z0), (x1, 57, z1), 3.2, nome='Mostarda', tipo='Capsule')
    for i in range(6):
        z0 = -62 - i * 9; z1 = z0 - 9
        x0, x1 = (8 if i % 2 == 0 else -8), (-8 if i % 2 == 0 else 8)
        barra(c, 'h_ketchup', (x0, 57, z0), (x1, 57, z1), 3.2, nome='Ketchup', tipo='Capsule')
    # sésamo no pão
    random.seed(9)
    for i in range(18):
        s = random.choice((1, -1))
        c.prim('Sphere', 'u_creme', (s * random.uniform(34, 48), 59 + random.uniform(-2, 1), random.uniform(-80, 70)), (0, random.uniform(0, 180), 0), (2.4, 1.2, 4), 'Sesamo')
    for s in (1, -1):
        c.prim('Quad', 'x_coroa', (s * 62.5, 34, -5), (0, -s * 90, 0), (24, 24, 1), 'Coroa')
    volante(c, z=24, y=62)
    c.prim('Cube', 'x_interior', (0, 58, -52), (-12, 0, 0), (36, 36, 8), 'Banco')
    jantes(c, 'h_mostarda', 'x_cromado', None)
    return c

# ================================================================== Fusca azul (redondinho, sem marcas)
def fusca():
    c = Carro('Fusca')
    c.prim('Sphere', 'u_azul', (0, 34, -4), (0, 0, 0), (104, 66, 206), 'Carroceria')
    c.prim('Sphere', 'u_azul', (0, 42, 52), (12, 0, 0), (86, 30, 90), 'Capo')
    c.prim('Sphere', 'u_azul', (0, 44, -66), (-14, 0, 0), (90, 34, 84), 'Traseira')
    for zc, r, xc, xo in RODAS:
        for s in (1, -1):
            c.prim('Sphere', 'u_azul', (s * 46, r + 8, zc), (0, 0, 0), (22, r * 2 + 14, r * 2 + 26), 'GuardaLamas')
    for s in (1, -1):
        c.prim('Cube', 'x_preto', (s * 52, 12, -5), (0, 0, 0), (12, 3, 70), 'Estribo')
        farol_redondo(c, s * 46, 38, 66, 6.5, (70, 0, 0))
        c.prim('Sphere', 'x_farolin', (s * 47, 40, -86), (0, 0, 0), (7, 10, 4), 'Farolim')
        c.prim('Cube', 'x_cromado', (s * 52.6, 40, -16), (0, 0, 0), (1, 2, 7), 'Puxador')
        c.prim('Sphere', 'x_cromado', (s * 44, 66, 22), (0, 0, 0), (6, 5, 3), 'Espelho')
    # para-choques cromados
    c.prim('Capsule', 'x_cromado', (0, 18, 91), (0, 0, 90), (5, 52, 5), 'ParaChoques')
    c.prim('Capsule', 'x_cromado', (0, 18, -98), (0, 0, 90), (5, 52, 5), 'ParaChoques')
    for i in range(5):
        c.prim('Cube', 'x_preto', (0, 50 - i * 0.5, -88 - i * 4.5), (-30, 0, 0), (30, 1.2, 2), 'Grelha')
    # cabine redonda de vidro e tejadilho azul
    c.prim('Sphere', 'x_vidro', (0, 76, -22), (0, 0, 0), (82, 92, 118), 'Vidro')
    c.prim('Quad', 'x_coroa', (0, 57.3, 58), (90 - 25, 0, 0), (22, 22, 1), 'Coroa')
    volante(c, z=20, y=58)
    jantes(c, 'u_creme', 'x_cromado', None)
    return c

# ================================================================== Bolha (carro-bolha)
def bolha():
    # uma bolha de sabão com rodas: transparente, só se vê o contorno irisado (shader ITM/Bolha)
    c = Carro('Bolha')
    c.prim('Sphere', 'b_bolha', (0, 64, -6), (0, 0, 0), (120, 116, 196), 'Bolha')
    c.prim('Sphere', 'b_bolha', (0, 15, -6), (0, 0, 0), (100, 6, 170), 'Chao')
    c.prim('Sphere', 'b_bolha', (0, 44, -48), (0, 0, 0), (44, 34, 14), 'Banco')
    c.prim('Sphere', 'b_brilho', (-34, 102, 34), (20, 0, -30), (16, 9, 4), 'Reflexo')
    c.prim('Sphere', 'b_brilho', (-46, 88, 52), (20, 0, -30), (5, 3, 2), 'Reflexo')
    for zc, r, xc, xo in RODAS:
        for s_ in (1, -1):
            c.prim('Sphere', 'b_bolha', (s_ * (xo - 4), r, zc), (0, 0, 0), (16, r * 2 + 6, r * 2 + 6), 'BolhaRoda')
    volante(c, z=18, y=58)
    jantes(c, 'b_branco', 'x_cromado', None)
    return c

# ================================================================== Chuveiro (banheira com chuveiro)
def chuveiro():
    c = Carro('Chuveiro')
    CX, CZ, KZ, R = 0.0, -8.0, 1.55, 46.0
    Y0 = 30
    lathe(c, 'c_esmalte', [(R - 8, Y0), (R - 2, Y0 + 3), (R, Y0 + 10), (R + 2, Y0 + 40)], CX, CZ, KZ)
    lathe(c, 'c_esmalte', [(R + 2, Y0 + 40), (R + 5, Y0 + 42), (R + 5, Y0 + 45), (R - 1, Y0 + 45.5)], CX, CZ, KZ)
    lathe(c, 'c_esmalte', [(R - 1, Y0 + 45.5), (R - 1, Y0 + 20)], CX, CZ, KZ)
    seg = 40
    g1, g2 = c.novo_grupo(), c.novo_grupo()
    for i in range(seg):
        t0 = 2 * math.pi * i / seg; t1 = 2 * math.pi * (i + 1) / seg
        P = lambda r, t, y: (CX + r * math.cos(t), y, CZ + r * math.sin(t) * KZ)
        c.quad('c_esmalte', (CX, Y0, CZ), (CX, Y0, CZ), P(R - 8, t1, Y0), P(R - 8, t0, Y0), (0, -1, 0), g1)
        c.quad('c_agua', (CX, Y0 + 30, CZ), (CX, Y0 + 30, CZ), P(R - 1, t1, Y0 + 30), P(R - 1, t0, Y0 + 30), (0, 1, 0), g2)
    # espuma
    random.seed(3)
    for i in range(30):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(10, R - 4)
        x, z = CX + r * math.cos(a), CZ + r * math.sin(a) * KZ
        if -55 < z < 5 and abs(x) < 22: continue
        k = random.uniform(5, 11)
        c.prim('Sphere', 'c_espuma', (x, Y0 + 31, z), (0, 0, 0), (k, k * 0.7, k), 'Espuma')
    # pés de leão dourados
    for s in (1, -1):
        for zz in (36, -54):
            barra(c, 'c_ouro', (s * 30, Y0 + 2, zz), (s * 34, 6, zz + (6 if zz > 0 else -6)), 6, nome='Pe', tipo='Capsule')
            c.prim('Sphere', 'c_ouro', (s * 34, 5, zz + (6 if zz > 0 else -6)), (0, 0, 0), (10, 6, 12), 'Garra')
    # torneira à frente
    c.prim('Cylinder', 'c_ouro', (0, Y0 + 48, 66), (0, 0, 0), (4, 6, 4), 'Torneira')
    barra(c, 'c_ouro', (0, Y0 + 54, 66), (0, Y0 + 52, 56), 4, nome='Bica', tipo='Capsule')
    for s in (1, -1):
        c.prim('Sphere', 'c_ouro', (s * 8, Y0 + 52, 66), (0, 0, 0), (6, 4, 6), 'Manipulo')
    # chuveiro: varão atrás, curva por cima do piloto e chuveiro virado para baixo
    barra(c, 'x_cromado', (0, Y0 + 40, -70), (0, 150, -70), 3.5, nome='Varao', tipo='Capsule')
    barra(c, 'x_cromado', (0, 150, -70), (0, 158, -54), 3.5, nome='Varao', tipo='Capsule')
    barra(c, 'x_cromado', (0, 158, -54), (0, 154, -32), 3.5, nome='Varao', tipo='Capsule')
    c.prim('Cylinder', 'x_cromado', (0, 150, -30), (0, 0, 0), (20, 2.5, 20), 'Chuveiro')
    c.prim('Cylinder', 'x_preto', (0, 147.4, -30), (0, 0, 0), (16, 0.3, 16), 'Crivo')
    random.seed(5)
    for i in range(16):
        x, z = random.uniform(-7, 7), -30 + random.uniform(-7, 7)
        y = random.uniform(70, 140)
        c.prim('Capsule', 'c_gota', (x * (1 + (146 - y) / 120), y, z + (z + 30) * (146 - y) / 120), (0, 0, 0), (1.6, 4, 1.6), 'Gota')
    # patinho de borracha e toalha
    c.prim('Sphere', 'c_pato', (26, Y0 + 50, 58), (0, 0, 0), (14, 11, 16), 'Pato')
    c.prim('Sphere', 'c_pato', (26, Y0 + 59, 63), (0, 0, 0), (9, 9, 9), 'PatoCabeca')
    c.prim('Sphere', 'c_bico', (26, Y0 + 58, 68), (0, 0, 0), (5, 2.5, 5), 'PatoBico')
    c.prim('Sphere', 'x_preto', (22.5, Y0 + 61, 66), (0, 0, 0), (1.5, 1.5, 1.5), 'PatoOlho')
    c.prim('Sphere', 'x_preto', (29.5, Y0 + 61, 66), (0, 0, 0), (1.5, 1.5, 1.5), 'PatoOlho')
    c.prim('Cube', 'c_toalha', (-R - 4, Y0 + 30, -20), (0, 0, 8), (3, 34, 30), 'Toalha')
    c.prim('Cube', 'c_toalha', (-R + 1, Y0 + 46, -20), (0, 0, 0), (10, 2, 30), 'ToalhaTopo')
    for s in (1, -1):
        c.prim('Quad', 'x_coroa', (s * (R + 2.6), Y0 + 22, -8), (0, -s * 90, 0), (22, 22, 1), 'Coroa')
    volante(c, z=22, y=62, mat='c_ouro')
    jantes(c, 'c_ouro', 'x_cromado', None)
    return c

# ================================================================== Tanque
def tanque():
    c = Carro('Tanque')
    K = [(106, 16, 36, 20, 40, 32, 42, 36, 40, 36), (92, 14, 40, 20, 42, 42, 42, 48, 40, 48), (-96, 14, 40, 20, 42, 48, 42, 52, 40, 52),
         (-106, 16, 38, 22, 40, 46, 40, 50, 38, 50)]
    corpo(c, K, ('t2_verde_escuro', 't2_verde', 't2_verde', 't2_verde', 't2_verde', 'x_interior'), arcos=False, passo=4)
    # lagartas dos dois lados (cobrem as rodas do kart)
    for s in (1, -1):
        c.prim('Capsule', 't2_lagarta', (s * 48, 18, -4), (90, 0, 0), (18, 96, 36), 'Lagarta')
        c.prim('Cube', 't2_verde', (s * 48, 37, -4), (0, 0, 0), (22, 3, 190), 'GuardaLamas')
        for i in range(6):
            z = 62 - i * 26
            c.prim('Cylinder', 't2_metal', (s * 57.4, 15, z), (0, 0, 90), (20, 1.2, 20), 'RodaLagarta')
            c.prim('Cylinder', 't2_verde_escuro', (s * 58.2, 15, z), (0, 0, 90), (8, 0.8, 8), 'RodaMiolo')
        for i in range(26):
            z = 88 - i * 7
            c.prim('Cube', 't2_metal', (s * 48, 35.6, z), (0, 0, 0), (19, 1.2, 3), 'Rasto')
    # camuflado
    random.seed(11)
    for i in range(14):
        s = random.choice((1, -1))
        c.prim('Sphere', random.choice(('t2_verde_escuro', 't2_areia')), (s * random.uniform(8, 38), 52, random.uniform(-90, 85)), (0, random.uniform(0, 180), 0),
               (random.uniform(12, 24), 1.5, random.uniform(16, 30)), 'Camuflado')
    # torre à volta do piloto, com escotilha aberta e canhão
    lathe(c, 't2_verde', [(34, 50), (36, 56), (36, 74), (31, 80)], 0, -28, 1.15, seg=32)
    lathe(c, 't2_verde_escuro', [(31, 80), (25, 80.5)], 0, -28, 1.15, seg=32)
    lathe(c, 'x_interior', [(25, 80.5), (25, 56)], 0, -28, 1.15, seg=32)
    c.prim('Cylinder', 't2_verde_escuro', (0, 96, -66), (-70, 0, 0), (34, 2, 34), 'Escotilha')
    c.prim('Cylinder', 't2_verde', (0, 70, 14), (90, 0, 0), (16, 8, 16), 'Mantelete')
    c.prim('Cylinder', 't2_verde', (0, 70, 70), (90, 0, 0), (10, 52, 10), 'Canhao')
    c.prim('Cylinder', 't2_verde_escuro', (0, 70, 124), (90, 0, 0), (15, 6, 15), 'Boca')
    c.prim('Cylinder', 'x_preto', (0, 70, 130.2), (90, 0, 0), (8, 0.4, 8), 'BocaFuro')
    barra(c, 't2_metal', (24, 80, -50), (30, 150, -56), 1.2, nome='Antena', tipo='Cylinder')
    c.prim('Cube', 'o_azul', (36, 142, -56), (0, 0, 0), (12, 8, 0.8), 'Bandeira')
    c.prim('Quad', 'x_coroa', (0, 53.4, 60), (90 - 3, 0, 0), (30, 30, 1), 'Coroa')
    for s in (1, -1):
        c.prim('Quad', 'x_coroa', (s * 36.7, 66, -28), (0, -s * 90, 0), (18, 18, 1), 'CoroaTorre')
        c.prim('Cube', 't2_metal', (s * 20, 52, 98), (0, 0, 0), (8, 4, 6), 'Gancho')
    volante(c, z=18, y=62)
    return c

def todos():
    return [foguete(), jdm(), hotdog(), fusca(), bolha(), chuveiro(), tanque()]
