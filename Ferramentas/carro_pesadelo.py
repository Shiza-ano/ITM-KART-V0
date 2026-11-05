# PESADELO (v0.7): o kart CELESTIAL. Remodelação completa, inspirada nos carros de super-herói dos anos 80/90:
# comprido e rasteiro, capô enorme com uma turbina à frente, cockpit recuado com para-brisas baixo,
# "asas" de demónio atrás e um reator a meio da traseira. Preto brilhante com linhas vermelhas a brilhar.
# (sem símbolos de marcas / personagens: desenho original ITM)
# Mesmo referencial dos outros carros: cm, kart clássico; x direita, y cima, z frente. Rodas: carros_especiais.RODAS.
# As peças "Neon" pulsam, os "Escape" deitam fumo e chamas no turbo e os "Farolim" acendem a travar (ITMVidaCarro).
import math
from carros_especiais import Carro, barra, jantes
from carros_novos import corpo, volante

MATS_PESADELO = {
    'pb_preto': ('#0a0a0e', 0.94, 0.55, None, 0, None),          # pintura preta brilhante
    'pb_carbono': ('#16171c', 0.7, 0.4, None, 0, None),
    'pb_cinza': ('#2a2c33', 0.85, 0.85, None, 0, None),           # metal escuro (turbinas)
    'pb_tinta': ('#7a0a12', 0.88, 0.45, None, 0, None),           # vermelho escuro (detalhes pintados)
    'pb_neon': ('#ff1a2a', 0.6, 0.0, '#ff1426', 4.0, None),       # linhas a brilhar
    'pb_brasa': ('#ff3a1a', 0.6, 0.0, '#ff2a10', 6.0, None),      # dentro das turbinas
    'pb_vidro': ('#1a0a0e', 0.96, 0.4, None, 0, None, 0.55),
    'pb_farol': ('#fff0e8', 0.9, 0.0, '#ffd8c8', 3.0, None),
}

def asa(c, s, mat):
    """Uma asa traseira (lado s = +1/-1): placa fina em forma de garra, com a aresta da frente em néon."""
    a = (s * 40, 44, -38); b = (s * 50, 47, -108); t = (s * 66, 104, -134); m = (s * 52, 74, -66)
    esp = 1.6
    for k in (1, -1):
        off = (s * esp * k, 0, 0)
        pa, pb, pt, pm = [tuple(p[i] + off[i] for i in range(3)) for p in (a, b, t, m)]
        c.quad(mat, pa, pb, pt, pm, (s * k, 0, 0))
    # bordas (fecham a espessura) e néon na aresta da frente
    barra(c, 'pb_neon', a, m, 2.4, nome='Neon')
    barra(c, 'pb_neon', m, t, 2.4, nome='Neon')
    barra(c, mat, b, t, 3.2, nome='AsaBorda')
    barra(c, 'pb_tinta', (s * 46, 46, -80), (s * 58, 86, -110), 1.2, prof=3.4, nome='AsaRisca')

def turbina(c, pos, r, frente=True, nome='Turbina'):
    """Turbina vista de fora: aro escuro, fundo em brasa, pás e cone por cima (do lado de fora do carro)."""
    x, y, z = pos
    sg = 1 if frente else -1
    c.prim('Cylinder', 'pb_cinza', (x, y, z), (90, 0, 0), (r * 2 + 5, 8, r * 2 + 5), nome)
    c.prim('Cylinder', 'pb_brasa', (x, y, z + sg * 4.3), (90, 0, 0), (r * 1.7, 0.6, r * 1.7), nome + 'Brilho')
    for k in range(10):
        ang = k * 36
        c.prim('Cube', 'pb_cinza', (x + math.sin(math.radians(ang)) * r * 0.45, y + math.cos(math.radians(ang)) * r * 0.45, z + sg * 4.9),
               (0, 0, -ang), (r * 0.16, r * 0.8, 1.0), nome + 'Pa')
    c.prim('Sphere', 'pb_cinza', (x, y, z + sg * 5.2), (0, 0, 0), (r * 0.4, r * 0.4, r * 0.5), nome + 'Cone')
    c.prim('Cylinder', 'pb_neon', (x, y, z + sg * 4.0), (90, 0, 0), (r * 2 + 6, 0.5, r * 2 + 6), 'Neon')

def pesadelo():
    c = Carro('Pesadelo')
    #     z    yb  wb  yl  wl  ys  ws  yt  wt  yc
    K = [(130, 20, 10, 23, 12, 27, 12, 29, 8, 29),
         (116, 12, 30, 18, 34, 30, 30, 35, 20, 37),
         (90, 8, 46, 16, 52, 36, 46, 41, 30, 45),
         (45, 8, 50, 16, 55, 38, 48, 45, 34, 49),
         (5, 8, 50, 16, 54, 38, 46, 46, 34, 50),
         (-50, 8, 53, 16, 58, 40, 52, 48, 40, 50),
         (-96, 9, 55, 18, 59, 42, 54, 48, 44, 48),
         (-114, 14, 46, 20, 50, 40, 46, 44, 36, 44)]
    corpo(c, K, ('pb_carbono', 'pb_carbono', 'pb_preto', 'pb_preto', 'pb_preto', 'x_interior'),
          cockpit=(20, -54), yc_cockpit=30, wt_cockpit=34)

    # ---- frente: turbina enorme no nariz, capô com duas quilhas e faróis em fenda
    turbina(c, (0, 25, 124), 13, True, 'TurbinaFrente')
    for s in (1, -1):
        barra(c, 'pb_preto', (s * 13, 36, 104), (s * 14, 46.5, 24), 4.5, prof=5, nome='Quilha')
        barra(c, 'pb_neon', (s * 13, 38.8, 102), (s * 14, 49.3, 26), 1.2, prof=1.4, nome='Neon')
        c.prim('Cube', 'pb_farol', (s * 36, 33, 99), (0, s * -18, 0), (20, 2.4, 1.4), 'Farol')
        c.prim('Cube', 'pb_neon', (s * 36, 30, 98.6), (0, s * -18, 0), (20, 0.8, 1.4), 'Neon')
        # para-lamas dianteiros afiados por cima das rodas
        c.prim('Sphere', 'pb_preto', (s * 50, 29, 58.6), (0, 0, 0), (17, 26, 46), 'ParaLamas')
        # entrada de ar lateral atrás da roda da frente, com grelha vermelha
        c.prim('Cube', 'pb_carbono', (s * 54.2, 26, 18), (0, 0, 0), (2, 14, 26), 'EntradaAr')
        for k in range(4):
            c.prim('Cube', 'pb_tinta', (s * 55.4, 21 + k * 3.4, 18), (0, 0, 0), (0.8, 1.2, 24), 'Grelha')
        # linha de néon a todo o comprimento (lado) e por baixo
        c.prim('Cube', 'pb_neon', (s * 55.6, 30, -10), (0, 0, 0), (1.2, 1.4, 170), 'Neon')
        c.prim('Cube', 'pb_neon', (s * 42, 6.5, -10), (0, 0, 0), (2, 1.2, 150), 'Neon')

    # ---- cockpit: para-brisas baixo e envolvente, encosto alto com "chifres" (o Pesadelo da pizzaria)
    c.prim('Cube', 'pb_vidro', (0, 57, 22), (-52, 0, 0), (66, 26, 1.6), 'ParaBrisas')
    for s in (1, -1):
        c.prim('Cube', 'pb_vidro', (s * 34, 55, 10), (-40, s * 20, s * 12), (1.4, 18, 22), 'ParaBrisasLado')
        barra(c, 'pb_preto', (s * 33, 46, 30), (s * 30, 66, 14), 3, nome='Pilar')
    barra(c, 'pb_preto', (-30, 66, 14), (30, 66, 14), 3, nome='Pilar')
    volante(c, z=18, y=55, mat='pb_carbono')
    c.prim('Cube', 'x_interior', (0, 52, -48), (-10, 0, 0), (42, 44, 9), 'Banco')
    c.prim('Cube', 'pb_tinta', (0, 52, -46.4), (-10, 0, 0), (24, 36, 1), 'BancoRisca')
    for s in (1, -1):
        c.prim('Capsule', 'pb_preto', (s * 16, 80, -58), (0, 0, s * -28), (5, 12, 5), 'Chifre')
        c.prim('Sphere', 'pb_neon', (s * 22, 92, -58), (0, 0, 0), (3, 3, 3), 'Neon')
    # painel com luzes vermelhas
    c.prim('Cube', 'pb_carbono', (0, 48, 26), (-20, 0, 0), (56, 6, 10), 'Painel')
    for k in range(5):
        c.prim('Cube', 'pb_neon', (-16 + k * 8, 50.8, 25), (-20, 0, 0), (4, 1, 1), 'Neon')

    # ---- traseira: asas, reator central e dois escapes laterais
    for s in (1, -1):
        asa(c, s, 'pb_preto')
        c.prim('Cube', 'pb_neon', (s * 30, 40, -114.6), (0, 0, 0), (26, 3, 1.4), 'Farolim')
        c.prim('Cylinder', 'pb_cinza', (s * 40, 22, -114), (90, 0, 0), (10, 6, 10), 'Escape')
        c.prim('Cylinder', 'pb_brasa', (s * 40, 22, -117.2), (90, 0, 0), (6, 0.4, 6), 'Furo')
        # para-lamas traseiros largos
        c.prim('Sphere', 'pb_preto', (s * 52, 34, -68.1), (0, 0, 0), (20, 32, 56), 'ParaLamasTras')
    turbina(c, (0, 32, -116), 15, False, 'Reator')
    c.prim('Cylinder', 'pb_cinza', (0, 32, -116), (90, 0, 0), (34, 4, 34), 'Escape')   # o fogo do turbo sai daqui
    c.prim('Cube', 'pb_preto', (0, 50, -104), (0, 0, 0), (70, 3, 16), 'Asa')
    c.prim('Cube', 'pb_neon', (0, 51.8, -111.6), (0, 0, 0), (70, 1, 1.2), 'Neon')

    jantes(c, 'pb_carbono', 'pb_neon', 'pb_tinta')
    return c
