# Karts ITM (remodelação ao estilo da arte do menu): go-karts "gordinhos" com nariz redondo e placa com emblema,
# pontões laterais grossos com risca, banco alto, motor e para-choques atrás, néons por baixo e jantes.
# Os 8 karts ITM (itm:0..7) usam estes modelos (ITMKarts.AplicarSkin -> ITMKartsEspeciais, a seguir aos especiais).
# Mesmo referencial dos outros carros (cm, kart clássico: x direita, y cima, z frente).
from carros_especiais import Carro, jantes, barra
from carros_vida import escape, neon

# nome, corpo, detalhe, escuro, emblema da frente, emblema dos lados, néon, jantes (cor, metal)
CORES = [
    ('PretoCoroa', '#121214', '#ffc93c', '#1c1c20', 'coroa', 'coroa', 'n_amarelo', ('#e8b43a', 0.95)),
    ('AzulDino',   '#1f4fd8', '#ffffff', '#16245e', 'estrela', None, 'n_azul', ('#d8dde5', 1.0)),
    ('BrancoPreto','#f2f2f2', '#16161a', '#1a1a1a', 'raio', 'raio', 'n_ciano', ('#2b2e36', 0.8)),
    ('Magma',      '#1c0e0e', '#ff5a1f', '#3a0e0e', 'chama', 'chama', 'n_laranja', ('#2b2e36', 0.8)),
    ('AmareloAzul','#ffc93c', '#2b2f8f', '#2b2f8f', 'raio', None, 'n_azul', ('#d8dde5', 1.0)),
    ('ITM',        '#2b2f8f', '#ffc93c', '#12164a', 'itm', 'coroa', 'n_amarelo', ('#ffc93c', 0.6)),
    ('RosaFavela', '#ed5c94', '#40cccc', '#2b2f8f', 'estrela', 'estrela', 'n_rosa', ('#d8dde5', 1.0)),
    ('VerdeAmarelo','#1fa34a', '#ffd23f', '#12164a', 'estrela', 'estrela', 'n_verde', ('#d8dde5', 1.0)),
]

# kart do MODO PESADELO (monta-se com as peças da pizzaria): roxo-escuro, vermelho e olhos a brilhar
PESADELO = ('Pesadelo', '#1a0f24', '#ff2a4a', '#0b0610', 'olhos', 'olhos', 'n_vermelho', ('#2b0f14', 0.7))

MATS_ITM = {}
for i, (nome, corpo, det, esc, em, lados, ne, (cj, mj)) in enumerate(CORES + [PESADELO]):
    p = 'i%d_' % i if i < len(CORES) else 'pz_'
    MATS_ITM[p + 'corpo'] = (corpo, 0.9, 0.35, None, 0, None)
    MATS_ITM[p + 'det'] = (det, 0.85, 0.6 if i in (0, 5) else 0.2, None, 0, None)
    MATS_ITM[p + 'escuro'] = (esc, 0.6, 0.3, None, 0, None)
    MATS_ITM[p + 'jante'] = (cj, 0.9, mj, None, 0, None)
    MATS_ITM[p + 'emblema'] = ('#ffffff', 0.6, 0.0, None, 0, em)
    if lados: MATS_ITM[p + 'lados'] = ('#ffffff', 0.6, 0.0, None, 0, lados)
MATS_ITM['n_vermelho'] = ('#ff2a4a', 0.6, 0.0, '#ff2a4a', 3.2, None)
MATS_ITM['pz_olho'] = ('#ff3040', 0.9, 0.0, '#ff2030', 4.0, None)
MATS_ITM['k_preto'] = ('#15161b', 0.5, 0.1, None, 0, None)
MATS_ITM['k_banco'] = ('#202228', 0.35, 0.0, None, 0, None)
MATS_ITM['k_motor'] = ('#3a3d44', 0.6, 0.7, None, 0, None)
MATS_ITM['k_farol'] = ('#ffffff', 0.9, 0.0, '#fff6dd', 2.4, None)
MATS_ITM['k_farolin'] = ('#ff2a2a', 0.9, 0.0, '#ff1a1a', 2.6, None)


def kart_itm(i, cores=None, p=None, nome_carro=None):
    nome, corpo, det, esc, em, lados, ne, _ = cores or CORES[i]
    p = p or 'i%d_' % i
    C, D, E = p + 'corpo', p + 'det', p + 'escuro'
    c = Carro(nome_carro or 'ITM_' + nome)
    preto = 'k_preto'
    # ---- chão e chassis
    c.prim('Cube', preto, (0, 8, -8), (0, 0, 0), (74, 4, 176), 'Chao')
    # ---- nariz redondo e grande (frente), com lábio preto por baixo
    c.prim('Sphere', C, (0, 23, 82), (0, 0, 0), (78, 34, 56), 'Nariz')
    c.prim('Sphere', C, (0, 28, 62), (-10, 0, 0), (64, 38, 46), 'NarizTras')
    c.prim('Cube', C, (0, 26, 46), (0, 0, 0), (56, 22, 30), 'NarizBase')
    c.prim('Capsule', preto, (0, 11, 103), (0, 0, 90), (13, 37, 13), 'LabioFrente')
    for s in (1, -1):
        c.prim('Sphere', E, (s * 30, 14, 100), (0, s * 20, 0), (22, 14, 14), 'CantoFrente')
    # placa grande com o emblema (como nos karts do menu), com moldura da cor de detalhe
    # (inclinada para a frente, como nos karts do menu)
    c.prim('Cube', D, (0, 39, 80), (32, 0, 0), (46, 2.6, 34), 'PlacaMoldura')
    c.prim('Cube', E, (0, 39.9, 80.6), (32, 0, 0), (41, 2.6, 29), 'Placa')
    c.prim('Quad', p + 'emblema', (0, 41.5, 81.6), (90 + 32, 0, 0), (34, 24 if em == 'itm' else 28, 1), 'Emblema')
    # faróis
    for s in (1, -1):
        c.prim('Sphere', 'k_farol', (s * 21, 25, 106), (0, 0, 0), (9, 6, 4), 'Farol')
    # ---- guarda-lamas pretos por cima das rodas da frente
    for s in (1, -1):
        c.prim('Sphere', preto, (s * 46, 26, 58), (0, 0, 0), (16, 8, 30), 'GuardaLamas')
    # ---- pontões laterais grossos (cor) com risca e emblema
    for s in (1, -1):
        c.prim('Capsule', C, (s * 41, 20, -6), (90, 0, 0), (26, 37, 24), 'Pontao')
        c.prim('Capsule', D, (s * 41, 32.4, -6), (90, 0, 0), (8, 33, 4), 'PontaoRisca')
        c.prim('Capsule', E, (s * 42, 11, -6), (90, 0, 0), (22, 37, 10), 'PontaoFundo')
        if lados:
            c.prim('Quad', p + 'lados', (s * 54.6, 21, -6), (0, -s * 90, 0), (20, 16, 1), 'EmblemaLado')
    # ---- habitáculo: painel, volante, banco alto
    c.prim('Cube', C, (0, 38, 34), (-22, 0, 0), (50, 12, 18), 'Painel')
    c.prim('Cube', D, (0, 44.2, 30.5), (-22, 0, 0), (50, 1.2, 12), 'PainelRisca')
    c.prim('Cylinder', preto, (0, 47, 24), (60, 0, 0), (4, 9, 4), 'Coluna')
    c.prim('Cylinder', preto, (0, 55, 17), (60, 0, 0), (22, 1.3, 22), 'Volante')
    c.prim('Cylinder', E, (0, 55.6, 17.6), (60, 0, 0), (12, 1.5, 12), 'VolanteMiolo')
    c.prim('Cube', 'k_banco', (0, 22, -36), (0, 0, 0), (42, 8, 36), 'BancoAssento')
    c.prim('Cube', 'k_banco', (0, 48, -55), (-12, 0, 0), (44, 46, 9), 'BancoCostas')
    c.prim('Cube', D, (0, 48, -50.5), (-12, 0, 0), (5, 40, 1), 'BancoRisca')
    for s in (1, -1):
        c.prim('Cube', 'k_banco', (s * 22, 44, -50), (-12, s * -16, 0), (8, 34, 12), 'BancoAbas')
    # ---- motor e escapes atrás do banco
    c.prim('Cube', 'k_motor', (0, 30, -80), (0, 0, 0), (34, 22, 24), 'Motor')
    c.prim('Cube', E, (0, 42, -80), (0, 0, 0), (36, 3, 26), 'MotorTampa')
    for k in range(4):
        c.prim('Cube', 'k_motor', (0, 30, -70 - k * 6), (0, 0, 0), (38, 18, 1.5), 'Aleta')
    for s in (1, -1):
        escape(c, s * 11, 34, -96, 4)
    # ---- para-choques de trás (preto, largo) e farolins
    c.prim('Capsule', preto, (0, 17, -104), (0, 0, 90), (14, 54, 14), 'ParaChoques')
    c.prim('Capsule', D, (0, 23.5, -104), (0, 0, 90), (4, 50, 4), 'ParaChoquesRisca')
    for s in (1, -1):
        c.prim('Cube', 'k_farolin', (s * 30, 20, -111.2), (0, 0, 0), (12, 4, 1.5), 'Farolim')
    # ---- tampa do motor com risca (sem aileron, como nos karts do menu)
    c.prim('Sphere', C, (0, 36, -86), (0, 0, 0), (44, 20, 34), 'TampaTras')
    c.prim('Cube', D, (0, 46, -86), (0, 0, 0), (6, 1.2, 30), 'TampaRisca')
    # ---- néon por baixo e jantes
    neon(c, ne, 44, 5, 40, -50, frente=96, tras=-100)
    jantes(c, p + 'jante', 'k_motor' if i != 0 else p + 'det', 'k_farolin')
    return c


def kart_pesadelo():
    c = kart_itm(-1, PESADELO, 'pz_', 'Pesadelo')
    # chifres e olhos vermelhos por cima do nariz (como um animatrónico)
    for s in (1, -1):
        c.prim('Sphere', 'pz_olho', (s * 15, 33, 98), (0, 0, 0), (13, 8, 5), 'Olho')
        c.prim('Capsule', 'pz_det', (s * 18, 66, -58), (0, 0, s * -25), (4, 10, 4), 'Chifre')
    return c


def todos():
    return [kart_itm(i) for i in range(len(CORES))]
