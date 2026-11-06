# 14. MAGMA remodelado (v0.8d), como a carta: um bruto de ROCHA vulcânica com FENDAS DE LAVA a brilhar.
# Cabeça larga e quadrada com focinho chato e comprido, olhos pretos grandes e sobrancelhas preocupadas,
# os dois "pontos" brancos nos cantos da boca e 5 espinhos brancos no alto da cabeça; ombros e antebraços
# enormes (estilo "bruto"), punhos grandes, peitorais e pés de pedra, fendas em Y no peito, braços e pernas.
# LENDÁRIO: sem efeitos (partículas/aura são só dos celestiais); a lava é só o material a brilhar.
# Usa o esqueleto do Paulo (emotes e sentar no kart iguais aos outros). O C13_Magma() de ITMElenco.cs é
# substituído por este quando se corre Ferramentas/personagens_extra.py.
import math
from personagens_extra import Ch, MATS, esqueleto

MATS.update({
    'mg_rocha': ('#5c2c20', 0.2, 0), 'mg_rocha_esc': ('#3a1a13', 0.15, 0), 'mg_rocha_luz': ('#7c4130', 0.25, 0),
    'mg_lava': ('#ff9a2a', 0.85, 0, None, '#ff7a10', 2.2), 'mg_lava_fundo': ('#ff5a12', 0.8, 0, None, '#ff4a0a', 1.4),
    'mg_espinho': ('#f6f0e4', 0.55, 0), 'mg_ponto': ('#fbf7ee', 0.6, 0),
})

def magma():
    c = Ch(13, 'C13_Magma', 'Magma')
    esqueleto(c, anca=0.5, tronco=0.56, ombro=(0.38, 0.36), canela=-0.235, antebraco=-0.2, cabeca=0.46, abrir=18)
    R, RE, RL, L, LF = 'mg_rocha', 'mg_rocha_esc', 'mg_rocha_luz', 'mg_lava', 'mg_lava_fundo'

    def fenda(pai, nome, x, y, z, rz, comp, ry=0, rx=0, grossa=0.032):
        c.p(pai, nome, 'Capsula', (x, y, z), (rx, ry, rz), (grossa, comp / 2, grossa * 0.8), L)

    def y_fenda(pai, nome, x, y, z, esc=1.0, rz0=0, ry=0):
        """fenda em Y: um tronco e dois ramos"""
        fenda(pai, nome + 'a', x, y - 0.05 * esc, z, rz0, 0.12 * esc, ry)
        a = math.radians(rz0)
        bx, by = x - math.sin(a) * 0.0 , y + 0.01 * esc
        fenda(pai, nome + 'b', bx - 0.035 * esc, by + 0.035 * esc, z, rz0 + 40, 0.09 * esc, ry)
        fenda(pai, nome + 'c', bx + 0.035 * esc, by + 0.035 * esc, z, rz0 - 40, 0.09 * esc, ry)

    # --------------------------------------------------------------- pernas curtas e grossas, pés de pedra
    for lado, s in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.27, 0.14, 0.27), R)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.25, 0.11, 0.25), R)
        c.p('canela' + lado, 'Pe' + lado, 'CaixaRedonda', (0, -0.2, 0.06), (0, 0, 0), (0.32, 0.14, 0.38), R, 0.5)
        c.p('canela' + lado, 'PeTopo' + lado, 'Esfera', (0, -0.15, 0.1), (0, 0, 0), (0.24, 0.1, 0.24), RL)
        for k in range(3):
            fenda('canela' + lado, 'FendaDedo%d' % k + lado, (k - 1) * 0.08, -0.205, 0.245, 0, 0.06, rx=90, grossa=0.024)
        fenda('perna' + lado, 'FendaCoxa' + lado, s * 0.06, -0.1, 0.135, s * 25, 0.12)
        fenda('canela' + lado, 'FendaCanela' + lado, s * -0.05, -0.07, 0.125, s * -20, 0.09)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.5, 0), (0, 0, 0), (0.6, 0.26, 0.42), RE, 0.5)

    # --------------------------------------------------------------- tronco: peito largo, peitorais e barriga de pedra
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.84, 0.6, 0.54), R, 0.6)
    for lado, s in (('E', -1), ('D', 1)):
        c.p('tronco', 'Peito' + lado, 'Esfera', (s * 0.17, 0.29, 0.17), (0, 0, s * -8), (0.38, 0.26, 0.22), RL)
        c.p('tronco', 'Flanco' + lado, 'Esfera', (s * 0.33, 0.1, 0.06), (0, 0, 0), (0.22, 0.34, 0.36), R)
        y_fenda('tronco', 'FendaPeito' + lado, s * 0.17, 0.28, 0.28, 1.0, s * -12)
        fenda('tronco', 'FendaFlanco' + lado, s * 0.41, 0.12, 0.12, s * 60, 0.12, ry=s * 50)
        fenda('tronco', 'FendaCostas' + lado, s * 0.16, 0.24, -0.27, s * 30, 0.16)
    c.p('tronco', 'Barriga', 'Esfera', (0, 0.04, 0.18), (0, 0, 0), (0.46, 0.3, 0.24), R)
    y_fenda('tronco', 'FendaBarriga', 0, 0.02, 0.3, 1.2, 180)
    fenda('tronco', 'FendaEsterno', 0, 0.17, 0.29, 0, 0.1)
    for k, (x, y, rz) in enumerate(((-0.12, 0.42, 30), (0.14, 0.38, -20), (0.0, 0.14, 10), (-0.2, -0.02, -40), (0.2, 0.0, 35))):
        c.p('tronco', 'PedraCostas%d' % k, 'CaixaRedonda', (x, y, -0.25), (20, 0, rz), (0.2, 0.15, 0.1), RE, 0.5)

    # --------------------------------------------------------------- braços de bruto: ombros-pedregulho, antebraços grossos, punhos
    for lado, s in (('E', -1), ('D', 1)):
        c.p('braco' + lado, 'Ombro' + lado, 'Esfera', (s * 0.02, 0.0, 0), (0, 0, 0), (0.36, 0.32, 0.36), RL)
        c.p('braco' + lado, 'OmbroPedra' + lado, 'CaixaRedonda', (s * 0.05, 0.08, -0.04), (20, 30 * s, s * -15), (0.2, 0.12, 0.18), R, 0.5)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.24, 0.13, 0.24), R)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.29, 0.1, 0.29), R)
        c.p('antebraco' + lado, 'Punho' + lado, 'CaixaRedonda', (0, -0.17, 0.02), (0, 0, 0), (0.28, 0.24, 0.28), RL, 0.6)
        for k in range(3):
            c.p('antebraco' + lado, 'Nodulo%d' % k + lado, 'Esfera', ((k - 1) * 0.075, -0.2, 0.14), (0, 0, 0), (0.08, 0.08, 0.06), R)
        fenda('braco' + lado, 'FendaOmbro' + lado, s * 0.06, 0.02, 0.16, s * 40, 0.12)
        y_fenda('antebraco' + lado, 'FendaAntebraco' + lado, s * 0.02, -0.04, 0.14, 0.8, s * 15)
        fenda('antebraco' + lado, 'FendaPunho' + lado, 0, -0.16, 0.145, 90, 0.12, grossa=0.024)
        fenda('braco' + lado, 'FendaBraco' + lado, s * -0.11, -0.1, 0.04, s * 10, 0.1, ry=s * 70)

    # --------------------------------------------------------------- cabeça larga e quadrada, focinho chato
    K = 'cabeca'
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.44, 0), (0, 0, 0), (0.34, 0.06, 0.3), RE)
    c.p(K, 'Cabeca', 'CaixaRedonda', (0, 0.3, 0), (0, 0, 0), (0.74, 0.58, 0.6), R, 0.62)
    c.p(K, 'Testa', 'CaixaRedonda', (0, 0.46, 0.06), (0, 0, 0), (0.66, 0.2, 0.5), R, 0.6)
    c.p(K, 'Focinho', 'CaixaRedonda', (0, 0.17, 0.27), (0, 0, 0), (0.66, 0.2, 0.3), RL, 0.6)
    c.p(K, 'Boca', 'CaixaRedonda', (0, 0.105, 0.37), (0, 0, 0), (0.54, 0.018, 0.08), RE, 0.5)
    for lado, s in (('E', -1), ('D', 1)):
        # os "pontos" brancos dos cantos da boca (como na carta)
        c.p(K, 'PontoV' + lado, 'CaixaRedonda', (s * 0.15, 0.11, 0.42), (0, 0, 0), (0.022, 0.08, 0.02), 'mg_ponto', 0.4)
        c.p(K, 'PontoH' + lado, 'CaixaRedonda', (s * 0.15, 0.115, 0.425), (0, 0, 0), (0.07, 0.02, 0.02), 'mg_ponto', 0.4)
        c.p(K, 'Narina' + lado, 'Esfera', (s * 0.09, 0.22, 0.42), (0, 0, 0), (0.05, 0.03, 0.02), RE)
        # olhos pretos grandes e brilhantes, sobrancelhas preocupadas (ponta de dentro mais alta)
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.13, 0.4, 0.29), (-4, s * 16, 0), (0.1, 0.13, 0.05), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.13 - 0.02, 0.44, 0.31), (0, 0, 0), (0.03, 0.03, 0.015), 'brilho')
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.13, 0.5, 0.3), (-10, s * 16, s * -18), (0.15, 0.035, 0.05), RE, 0.5)
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.28, 0.2, 0.18), (0, 0, 0), (0.18, 0.18, 0.18), R)
        fenda(K, 'FendaCara' + lado, s * 0.3, 0.36, 0.22, s * 50, 0.08, ry=s * 40, grossa=0.022)
    # 5 espinhos brancos no alto da cabeça
    for k, (x, y, z, rz, e) in enumerate(((0, 0.66, 0.06, 0, 1.0), (-0.17, 0.64, 0.02, 18, 0.85), (0.17, 0.64, 0.02, -18, 0.85),
                                          (-0.3, 0.51, -0.02, 50, 0.75), (0.3, 0.51, -0.02, -50, 0.75))):
        c.p(K, 'Espinho%d' % k, 'Cone', (x, y, z), (-8, 0, rz), (0.12 * e, 0.2 * e, 0.12 * e), 'mg_espinho')
    for k in range(3):
        c.p('tronco', 'EspinhoCostas%d' % k, 'Cone', ((k - 1) * 0.18, 0.4 - abs(k - 1) * 0.06, -0.27), (-60, 0, (1 - k) * 15), (0.09, 0.14, 0.09), 'mg_espinho')
    return c

def aplicar_no_elenco(caminho):
    """troca o C13_Magma() antigo de ITMElenco.cs por este"""
    src = open(caminho).read()
    a = src.index('        // 14. Magma\n')
    b = src.index('\n        }\n', src.index('static GameObject C13_Magma()')) + len('\n        }\n')
    novo = magma().fim()
    if src[a:b] != novo:
        open(caminho, 'w').write(src[:a] + novo + src[b:])
