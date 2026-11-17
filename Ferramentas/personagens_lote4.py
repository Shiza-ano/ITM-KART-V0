# Personagens 31-34 (lote 4, v0.9q): MEI VOX (vocaloide, estilo idol virtual) e RUI TURBO (piloto de corrida),
# cada um com a sua skin: MEI SAKURA (cabelo cor-de-rosa) e RUI RETRO (piloto dos anos 70).
# Mesmo esqueleto do Paulo (os emotes funcionam). Uso: entra pelo personagens_extra.py.
import math
from personagens_extra import Ch, MATS, esqueleto

MATS.update({
    # Mei Vox (turquesa / cinzento / preto)
    'mv_pele': ('#f6dccb', 0.45, 0), 'mv_cabelo': ('#26c6c0', 0.55, 0), 'mv_cabelo_luz': ('#6ff0e6', 0.6, 0),
    'mv_top': ('#c9ccd4', 0.4, 0), 'mv_gravata': ('#20b8b0', 0.6, 0), 'mv_preto': ('#1a1c22', 0.45, 0),
    'mv_debrum': ('#2fd8cf', 0.7, 0, None, '#20c8c0', 0.6), 'mv_saia': ('#22252c', 0.35, 0), 'mv_auscultador': ('#e8eaf0', 0.8, 0.4),
    'mv_led': ('#ff4a8a', 0.9, 0, None, '#ff2a70', 1.6), 'mv_iris': ('#1fbab2', 0.9, 0, None, '#20d8d0', 0.8),
    'mv_laco': ('#e43a6a', 0.6, 0), 'mv_microfone': ('#3a3e48', 0.8, 0.8),
    # Mei Sakura (skin): cor-de-rosa / branco / vermelho-cereja
    'ms_cabelo': ('#ff9ac8', 0.55, 0), 'ms_cabelo_luz': ('#ffc6e0', 0.6, 0), 'ms_top': ('#fbf4f6', 0.4, 0),
    'ms_gravata': ('#e8467c', 0.6, 0), 'ms_preto': ('#5a2a3e', 0.45, 0), 'ms_debrum': ('#ff6fa6', 0.7, 0, None, '#ff4a8c', 0.6),
    'ms_saia': ('#7a2e4c', 0.35, 0), 'ms_iris': ('#e8467c', 0.9, 0, None, '#ff5a96', 0.8), 'ms_cereja': ('#d4142e', 0.8, 0),
    # Rui Turbo (fato de piloto vermelho, riscas brancas, patrocínios)
    'rt_pele': ('#e2b48c', 0.45, 0), 'rt_cabelo': ('#3a2416', 0.4, 0), 'rt_fato': ('#d81e28', 0.55, 0.05),
    'rt_fato_esc': ('#8e1018', 0.5, 0.05), 'rt_risca': ('#f6f6f6', 0.5, 0), 'rt_luva': ('#1c1c22', 0.5, 0),
    'rt_bota': ('#1c1c22', 0.6, 0.1), 'rt_bone': ('#d81e28', 0.4, 0), 'rt_amarelo': ('#ffd23f', 0.6, 0),
    'rt_azul': ('#2f6bea', 0.6, 0), 'rt_capacete': ('#f2f2f2', 0.85, 0.2), 'rt_viseira': ('#1e2a3a', 0.95, 0.6),
    # Rui Retro (skin): fato branco com riscas azuis, capacete aberto e óculos
    'rr_fato': ('#f2efe6', 0.5, 0), 'rr_fato_esc': ('#c8c2b2', 0.45, 0), 'rr_risca': ('#1f4fb8', 0.55, 0),
    'rr_capacete': ('#e8c23a', 0.8, 0.2), 'rr_oculos': ('#5a3a1e', 0.6, 0), 'rr_lente': ('#9fd8ff', 0.95, 0.3), 'rr_bigode': ('#3a2416', 0.4, 0),
})


def corpo_base(c, pele, calcas, sapato, sola, tronco_mat, manga, mao=None):
    """pernas, sapatos, anca, tronco, braços e mãos simples (iguais ao Paulo nas medidas)"""
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), calcas)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), calcas)
        c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.2, 0.13, 0.31), sapato, 0.35)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.206, 0.045, 0.316), sola, 0.3)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.14, 0.1313, 0.14), manga)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.135, 0.0687, 0.135), manga)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), mao or pele)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.42, 0.22, 0.29), calcas, 0.4)
    c.p('tronco', 'Tronco', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.47, 0.45, 0.3), tronco_mat, 0.4)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), pele)


def cara(c, pele, iris, sob, boca='boca', pestanas=False):
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.72, 0.68, 0.68), pele)
    c.sim('cabeca', 'cabeca', 'Orelha', 'Esfera', (-0.35, 0.31, -0.01), (0, 0, 0), (0.08, 0.12, 0.09), pele)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.13, 0.35, 0.3), (-4, s * 19.3, 0), (0.13, 0.17, 0.06), 'olho')
        c.p(K, 'Iris' + lado, 'Esfera', (s * 0.128, 0.345, 0.322), (-4, s * 19.3, 0), (0.08, 0.11, 0.03), iris)
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.145 - 0.02 * s, 0.39, 0.334), (0, 0, 0), (0.035, 0.035, 0.02), 'brilho')
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.13, 0.475, 0.29), (-18, s * 21.3, -s * 6), (0.12, 0.022, 0.03), sob, 0.5)
        if pestanas:
            for k in range(3):
                c.p(K, 'Pestana%d' % k + lado, 'CaixaRedonda', (s * (0.08 + k * 0.045), 0.44 + (0.012 if k == 1 else 0), 0.31), (0, 19 * s, s * (-30 + k * 30)), (0.012, 0.05, 0.012), sob, 0.5)
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.2, 0.26, 0.27), (0, 0, 0), (0.08, 0.04, 0.03), 'pa_bochecha')
    c.p(K, 'Sorriso', 'MeioDisco', (0, 0.235, 0.3025), (14, 0, 0), (0.15, 0.1, 0.07), boca)
    c.p(K, 'Dentes', 'CaixaRedonda', (0, 0.225, 0.316), (14, 0, 0), (0.12, 0.025, 0.04), 'dente', 0.5)


# ------------------------------------------------------------------ 31. Mei Vox / 33. Mei Sakura
def mei(sakura=False):
    c = Ch(32 if sakura else 30, 'C32_MeiSakura' if sakura else 'C30_MeiVox', 'Mei Sakura' if sakura else 'Mei Vox'); esqueleto(c)
    P = 'ms_' if sakura else 'mv_'
    CAB, LUZ, TOP, GRAV, PRE, DEB, SAIA, IRIS = (P + 'cabelo', P + 'cabelo_luz', P + 'top', P + 'gravata', P + 'preto', P + 'debrum', P + 'saia', P + 'iris')
    PELE = 'mv_pele'
    # botas altas pretas com debrum, coxas de pele, saia plissada
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.15, 0.1519, 0.15), PELE)
        c.p('perna' + lado, 'Meia' + lado, 'Capsula', (0, -0.17, 0), (0, 0, 0), (0.158, 0.09, 0.158), PRE)
        c.p('perna' + lado, 'MeiaDebrum' + lado, 'Cilindro', (0, -0.1, 0), (0, 0, 0), (0.165, 0.012, 0.165), DEB)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.16, 0.1181, 0.16), PRE)
        c.p('canela' + lado, 'Bota' + lado, 'CaixaRedonda', (0, -0.2, 0.04), (0, 0, 0), (0.19, 0.13, 0.29), PRE, 0.4)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.248, 0.04), (0, 0, 0), (0.196, 0.04, 0.296), DEB, 0.3)
        c.p('perna' + lado, 'SaiaCoxa' + lado, 'Capsula', (0, -0.07, 0.005), (0, 0, 0), (0.175, 0.09, 0.175), SAIA)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.57, 0), (0, 0, 0), (0.4, 0.18, 0.28), SAIA, 0.4)
    c.p('raiz', 'Saia', 'Cone', (0, 0.4, 0), (0, 0, 0), (0.6, 0.26, 0.48), SAIA)
    for k in range(12):   # pregas da saia com debrum
        a = k * 30
        c.p('raiz', 'Prega%d' % k, 'CaixaRedonda', (math.sin(math.radians(a)) * 0.25, 0.5, math.cos(math.radians(a)) * 0.2), (8, a, 0), (0.035, 0.19, 0.02), PRE, 0.4)
    c.p('raiz', 'SaiaDebrum', 'Cilindro', (0, 0.405, 0), (0, 0, 0), (0.62, 0.012, 0.5), DEB)
    # top cinzento sem mangas, gola com debrum e gravata
    c.p('tronco', 'Tronco', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.44, 0.44, 0.29), TOP, 0.4)
    c.p('tronco', 'Gola', 'CaixaRedonda', (0, 0.36, 0.03), (10, 0, 0), (0.32, 0.07, 0.24), TOP, 0.5)
    c.p('tronco', 'GolaDebrum', 'CaixaRedonda', (0, 0.335, 0.03), (10, 0, 0), (0.33, 0.015, 0.25), DEB, 0.5)
    c.p('tronco', 'Gravata', 'CaixaRedonda', (0, 0.2, 0.155), (0, 0, 0), (0.07, 0.24, 0.02), GRAV, 0.4)
    c.p('tronco', 'GravataNo', 'Esfera', (0, 0.32, 0.155), (0, 0, 0), (0.08, 0.06, 0.04), GRAV)
    c.p('tronco', 'Cinto', 'CaixaRedonda', (0, -0.04, 0), (0, 0, 0), (0.45, 0.04, 0.3), PRE, 0.4)
    c.p('tronco', 'Numero', 'CaixaRedonda', (-0.12, 0.3, -0.15), (0, 0, 0), (0.08, 0.05, 0.01), 'ms_cereja' if sakura else 'mv_laco', 0.4)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.12, 0.05, 0.12), PELE)
    # ombros de pele e mangas separadas pretas com debrum (o estilo das idols virtuais)
    for lado, s in (('E', -1), ('D', 1)):
        c.p('braco' + lado, 'Ombro' + lado, 'Esfera', (0, -0.03, 0), (0, 0, 0), (0.15, 0.15, 0.15), PELE)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.13, 0.1313, 0.13), PELE)
        c.p('braco' + lado, 'MangaSolta' + lado, 'Cone', (0, -0.11, 0), (0, 0, 0), (0.2, 0.17, 0.2), PRE)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.15, 0.0687, 0.15), PRE)
        c.p('antebraco' + lado, 'Punho' + lado, 'Cone', (0, -0.04, 0), (0, 0, 0), (0.22, 0.09, 0.22), PRE)
        c.p('antebraco' + lado, 'PunhoDebrum' + lado, 'Cilindro', (0, -0.085, 0), (0, 0, 0), (0.2, 0.012, 0.2), DEB)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.14, 0.14, 0.14), PELE)
    cara(c, PELE, IRIS, CAB, pestanas=True)
    K = 'cabeca'
    # cabelo com franja recta e as DUAS TRANÇAS compridas (rabos-de-cavalo gigantes até aos joelhos)
    c.p(K, 'Cabelo', 'Esfera', (0, 0.45, -0.06), (0, 0, 0), (0.8, 0.68, 0.74), CAB)
    for k in range(7):
        x = -0.27 + k * 0.09
        c.p(K, 'Franja%d' % k, 'CaixaRedonda', (x, 0.57 - abs(x) * 0.15, 0.25 - abs(x) * 0.25), (8, 0, -x * 25), (0.11, 0.17, 0.08), CAB, 0.6)
    c.p(K, 'Brilho', 'Esfera', (-0.1, 0.66, 0.16), (10, 0, -20), (0.22, 0.05, 0.1), LUZ)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Madeixa' + lado, 'CaixaRedonda', (s * 0.31, 0.25, 0.14), (0, 0, s * 4), (0.08, 0.36, 0.1), CAB, 0.6)
        # elástico do rabo e o "laço" (cor da gravata)
        c.p(K, 'Laco' + lado, 'CaixaRedonda', (s * 0.36, 0.62, -0.1), (0, 0, s * 30), (0.1, 0.16, 0.06), 'ms_cereja' if sakura else 'mv_laco', 0.5)
        for k in range(16):   # o rabo: 16 segmentos sobrepostos a descer em arco, a engrossar a meio e a afinar na ponta
            t = k / 15.0
            x = s * (0.42 + 0.22 * math.sin(t * math.pi * 0.7))
            y = 0.56 - t * 1.05
            z = -0.16 - 0.08 * math.sin(t * math.pi)
            r = 0.17 + 0.07 * math.sin(t * math.pi) - 0.08 * t
            c.p(K, 'Rabo%d' % k + lado, 'Esfera', (x, y, z), (0, 0, s * (10 - t * 20)), (r, 0.2, r * 0.9), CAB)
        c.p(K, 'RaboLuz' + lado, 'CaixaRedonda', (s * 0.52, 0.2, -0.12), (0, 0, s * 8), (0.04, 0.5, 0.08), LUZ, 0.6)
    # auscultadores com microfone e LEDs (ou as cerejas, na Sakura)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Auscultador' + lado, 'Cilindro', (s * 0.37, 0.36, 0.0), (0, 0, 90), (0.2, 0.04, 0.2), 'mv_auscultador')
        c.p(K, 'AuscLed' + lado, 'Cilindro', (s * 0.415, 0.36, 0.0), (0, 0, 90), (0.12, 0.012, 0.12), 'ms_cereja' if sakura else 'mv_led')
    c.p(K, 'Arco', 'Cilindro', (0, 0.43, -0.02), (0, 0, 90), (0.08, 0.38, 0.08), 'mv_auscultador')
    c.p(K, 'Microfone', 'Capsula', (-0.28, 0.24, 0.2), (0, -40, 70), (0.018, 0.13, 0.018), 'mv_microfone')
    c.p(K, 'MicrofonePonta', 'Esfera', (-0.17, 0.22, 0.29), (0, 0, 0), (0.045, 0.045, 0.045), 'mv_preto')
    if sakura:
        for s in (-1, 1):
            c.p(K, 'Cereja%s' % ('E' if s < 0 else 'D'), 'Esfera', (s * 0.4, 0.66, -0.04), (0, 0, 0), (0.07, 0.07, 0.07), 'ms_cereja')
    return c


# ------------------------------------------------------------------ 32. Rui Turbo / 34. Rui Retro
def rui(retro=False):
    c = Ch(33 if retro else 31, 'C33_RuiRetro' if retro else 'C31_RuiTurbo', 'Rui Retro' if retro else 'Rui Turbo'); esqueleto(c)
    F, FE, R = ('rr_fato', 'rr_fato_esc', 'rr_risca') if retro else ('rt_fato', 'rt_fato_esc', 'rt_risca')
    PELE = 'rt_pele'
    corpo_base(c, PELE, F, 'rt_bota', 'rt_luva' if not retro else 'rr_fato_esc', F, F, mao='rt_luva')
    for lado, s in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'RiscaPerna' + lado, 'CaixaRedonda', (s * 0.085, -0.13, 0), (0, 0, 0), (0.02, 0.27, 0.06), R, 0.5)
        c.p('canela' + lado, 'RiscaCanela' + lado, 'CaixaRedonda', (s * 0.085, -0.1, 0), (0, 0, 0), (0.02, 0.2, 0.06), R, 0.5)
        c.p('braco' + lado, 'RiscaBraco' + lado, 'CaixaRedonda', (s * 0.068, -0.1, 0), (0, 0, 0), (0.02, 0.24, 0.05), R, 0.5)
        c.p('antebraco' + lado, 'Luva' + lado, 'Cilindro', (0, -0.1, 0), (0, 0, 0), (0.16, 0.035, 0.16), 'rt_luva')
        c.p('braco' + lado, 'Ombro' + lado, 'CaixaRedonda', (0, -0.04, 0), (0, 0, 0), (0.18, 0.16, 0.18), F, 0.5)
    # fato de piloto: gola alta, fecho, riscas, patrocínios e cinto
    c.p('tronco', 'Gola', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.2, 0.05, 0.19), FE)
    c.p('tronco', 'Fecho', 'CaixaRedonda', (0, 0.17, 0.152), (0, 0, 0), (0.02, 0.42, 0.01), FE, 0.5)
    c.p('tronco', 'RiscaPeito', 'CaixaRedonda', (0, 0.26, 0.153), (0, 0, 0), (0.46, 0.05, 0.01), R, 0.5)
    c.p('tronco', 'RiscaLado1', 'CaixaRedonda', (-0.234, 0.17, 0), (0, 0, 0), (0.01, 0.44, 0.06), R, 0.5)
    c.p('tronco', 'RiscaLado2', 'CaixaRedonda', (0.234, 0.17, 0), (0, 0, 0), (0.01, 0.44, 0.06), R, 0.5)
    c.p('tronco', 'Patrocinio1', 'CaixaRedonda', (-0.12, 0.12, 0.153), (0, 0, 0), (0.12, 0.06, 0.01), 'rt_amarelo', 0.4)
    c.p('tronco', 'Patrocinio2', 'CaixaRedonda', (0.12, 0.12, 0.153), (0, 0, 0), (0.12, 0.06, 0.01), 'rt_azul', 0.4)
    c.p('tronco', 'Patrocinio3', 'CaixaRedonda', (0, 0.04, 0.153), (0, 0, 0), (0.2, 0.05, 0.01), 'rt_risca' if not retro else 'rr_risca', 0.4)
    c.p('tronco', 'Numero', 'Cilindro', (0, 0.2, -0.153), (90, 0, 0), (0.2, 0.01, 0.2), 'rt_risca' if not retro else 'rr_risca')
    c.p('tronco', 'Cinto', 'CaixaRedonda', (0, -0.05, 0), (0, 0, 0), (0.48, 0.05, 0.31), 'rt_luva', 0.4)
    c.p('tronco', 'Fivela', 'CaixaRedonda', (0, -0.05, 0.16), (0, 0, 0), (0.08, 0.05, 0.02), 'gv_metal', 0.4)
    cara(c, PELE, 'olho', 'rt_cabelo')
    K = 'cabeca'
    if retro:
        # capacete aberto amarelo, óculos de proteção na testa, bigode dos anos 70
        c.p(K, 'Capacete', 'Esfera', (0, 0.47, -0.04), (0, 0, 0), (0.8, 0.62, 0.76), 'rr_capacete')
        c.p(K, 'CapaceteRisca', 'CaixaRedonda', (0, 0.6, -0.04), (0, 0, 0), (0.12, 0.42, 0.78), 'rr_risca', 0.5)
        c.p(K, 'CapaceteBorda', 'Cilindro', (0, 0.3, -0.04), (8, 0, 0), (0.8, 0.02, 0.76), 'rr_risca')
        c.p(K, 'OculosFita', 'Cilindro', (0, 0.55, -0.02), (10, 0, 0), (0.82, 0.03, 0.78), 'rr_oculos')
        for s, lado in ((-1, 'E'), (1, 'D')):
            c.p(K, 'OculosAro' + lado, 'Cilindro', (s * 0.11, 0.58, 0.28), (65, s * 14, 0), (0.16, 0.03, 0.16), 'rr_oculos')
            c.p(K, 'OculosLente' + lado, 'Cilindro', (s * 0.11, 0.585, 0.29), (65, s * 14, 0), (0.12, 0.035, 0.12), 'rr_lente')
            c.p(K, 'Bigode' + lado, 'Capsula', (s * 0.07, 0.27, 0.33), (0, 0, s * 70), (0.05, 0.08, 0.04), 'rr_bigode')
            c.p(K, 'Patilha' + lado, 'CaixaRedonda', (s * 0.33, 0.28, 0.08), (0, 0, 0), (0.06, 0.16, 0.08), 'rt_cabelo', 0.5)
    else:
        # boné de piloto vermelho com pala, cabelo curto e o capacete debaixo do braço... no kart vai com ele!
        c.p(K, 'Cabelo', 'Esfera', (0, 0.43, -0.07), (0, 0, 0), (0.77, 0.6, 0.7), 'rt_cabelo')
        c.p(K, 'Bone', 'Esfera', (0, 0.52, -0.02), (0, 0, 0), (0.76, 0.48, 0.72), 'rt_bone')
        c.p(K, 'Pala', 'CaixaRedonda', (0, 0.55, 0.33), (-8, 0, 0), (0.5, 0.04, 0.3), 'rt_bone', 0.5)
        c.p(K, 'BoneLogo', 'CaixaRedonda', (0, 0.62, 0.32), (-30, 0, 0), (0.18, 0.08, 0.02), 'rt_risca', 0.5)
        c.p(K, 'BoneBotao', 'Esfera', (0, 0.76, -0.02), (0, 0, 0), (0.06, 0.04, 0.06), 'rt_risca')
        for s, lado in ((-1, 'E'), (1, 'D')):
            c.p(K, 'Patilha' + lado, 'CaixaRedonda', (s * 0.34, 0.3, 0.06), (0, 0, 0), (0.05, 0.12, 0.08), 'rt_cabelo', 0.5)
    return c


def lote4():
    return [mei(False), rui(False), mei(True), rui(True)]
