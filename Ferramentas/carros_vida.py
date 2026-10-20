# Detalhes comuns que dão "vida" aos carros ITM: matrículas, néons por baixo, escapes (de onde sai fumo
# e chamas no turbo - ver ITMVidaCarro.cs), faróis e farolins onde faltavam.
# As peças com nome "Escape"/"Chamine"/"Neon"/"Farolim" são usadas pelo ITMVidaCarro em jogo.
from carros_novos import farol_redondo

def placa(c, x, y, z, tras=False):
    ry = 180 if tras else 0
    c.prim('Cube', 'x_placa', (x, y, z), (0, ry, 0), (26, 7, 0.8), 'Placa')
    c.prim('Cube', 'x_placa_azul', (x - 10.5 if not tras else x + 10.5, y, z + (0.3 if not tras else -0.3)), (0, ry, 0), (4, 6.6, 0.8), 'PlacaUE')
    c.prim('Quad', 'x_logo', (x + (1.5 if not tras else -1.5), y, z + (0.5 if not tras else -0.5)), (0, ry, 0), (17, 6, 1), 'PlacaLogo')

def neon(c, mat, x, y, z0, z1, frente=None, tras=None):
    for s in (1, -1):
        c.prim('Cube', mat, (s * x, y, (z0 + z1) / 2), (0, 0, 0), (2, 1.2, z0 - z1), 'Neon')
    if frente is not None: c.prim('Cube', mat, (0, y, frente), (0, 0, 0), (2 * x, 1.2, 2), 'Neon')
    if tras is not None: c.prim('Cube', mat, (0, y, tras), (0, 0, 0), (2 * x, 1.2, 2), 'Neon')

def escape(c, x, y, z, r=4.5, nome='Escape'):
    c.prim('Cylinder', 'x_cromado', (x, y, z), (90, 0, 0), (r * 2, 5, r * 2), nome)
    c.prim('Cylinder', 'x_preto', (x, y, z - 5.2), (90, 0, 0), (r * 1.4, 0.4, r * 1.4), 'Furo')

def farolins(c, x, y, z, w=10, h=5):
    for s in (1, -1):
        c.prim('Cube', 'x_farolin', (s * x, y, z), (0, 0, 0), (w, h, 2), 'Farolim')

def detalhes(c):
    n = c.nome
    if n == 'Furia':
        placa(c, 0, 18, 105.2); placa(c, 0, 30, -110.4, True)
        neon(c, 'n_ciano', 52, 6, 80, -80)
    elif n == 'Tacho':
        for s in (1, -1):
            farol_redondo(c, s * 22, 40, 56, 5.5, (90, 0, 0))
        farolins(c, 22, 40, -71, 8, 6)
        placa(c, 0, 28, 63.8); placa(c, 0, 28, -79.6, True)
        c.prim('Cylinder', 'x_cromado', (34, 74, -52), (0, 0, 0), (7, 18, 7), 'Chamine')
        c.prim('Cylinder', 'x_preto', (34, 83.2, -52), (0, 0, 0), (5, 0.4, 5), 'Furo')
        neon(c, 'n_verde', 34, 5, 40, -50)
    elif n == 'Foguete':
        placa(c, 0, 20, 108.6); placa(c, 0, 16, -122, True)
        for s in (1, -1): escape(c, s * 42, 18, -112, 4)
        neon(c, 'n_azul', 54, 5, 80, -90)
    elif n == 'JDM09':
        placa(c, 0, 15, 104.6); placa(c, 0, 30, -107.4, True)
        escape(c, -24, 15, -104, 6, 'Escape')
        neon(c, 'n_rosa', 50, 5, 85, -85)
    elif n == 'HotDog':
        for s in (1, -1):
            c.prim('Sphere', 'x_farol', (s * 30, 34, 101), (0, 0, 0), (12, 9, 4), 'Farol')
            c.prim('Sphere', 'x_farolin', (s * 30, 34, -108), (0, 0, 0), (12, 8, 4), 'Farolim')
            escape(c, s * 16, 12, -110, 3.5)
        placa(c, 0, 14, 107.5); placa(c, 0, 14, -111, True)
        neon(c, 'n_amarelo', 44, 4, 80, -85)
    elif n == 'Fusca':
        placa(c, 0, 24, 93.6); placa(c, 0, 28, -99.6, True)
        escape(c, 24, 12, -98, 3.5)
        neon(c, 'n_azul', 40, 5, 70, -80)
    elif n == 'Chuveiro':
        for s in (1, -1):
            c.prim('Sphere', 'x_farol', (s * 26, 42, 64), (0, 0, 0), (10, 10, 4), 'Farol')
        farolins(c, 26, 42, -82, 9, 6)
        placa(c, 0, 26, 66); placa(c, 0, 26, -84, True)
        neon(c, 'n_ciano', 40, 5, 50, -60)
    elif n == 'Tanque':
        for s in (1, -1):
            c.prim('Cylinder', 'x_cromado', (s * 44, 48, 100), (90, 0, 0), (12, 2, 12), 'FarolAro')
            c.prim('Sphere', 'x_farol', (s * 44, 48, 101), (0, 0, 0), (10, 10, 3), 'Farol')
            escape(c, s * 30, 52, -104, 5)
        farolins(c, 52, 42, -105, 8, 5)
    return c
