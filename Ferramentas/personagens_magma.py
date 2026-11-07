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
    # v0.8e: GORDINHO como na carta (barriga grande e redonda, braços e pernas curtos e grossos, a cabeça larga
    # assente no corpo); os espinhos nascem DENTRO da cabeça/costas (o cone do ITMKit tem a base no pivô)
    c = Ch(13, 'C13_Magma', 'Magma')
    esqueleto(c, anca=0.42, tronco=0.48, ombro=(0.38, 0.3), canela=-0.2, antebraco=-0.17, cabeca=0.46, abrir=24)
    R, RE, RL, L = 'mg_rocha', 'mg_rocha_esc', 'mg_rocha_luz', 'mg_lava'

    def fenda(pai, nome, x, y, z, rz, comp, ry=0, rx=0, grossa=0.034):
        c.p(pai, nome, 'Capsula', (x, y, z), (rx, ry, rz), (grossa, comp / 2, grossa * 0.8), L)

    def y_fenda(pai, nome, x, y, z, esc=1.0, rz0=0, ry=0):
        """fenda em Y: um tronco e dois ramos (mais grossas quanto maior)"""
        g = 0.03 + 0.005 * esc
        fenda(pai, nome + 'a', x, y - 0.05 * esc, z, rz0, 0.12 * esc, ry, grossa=g)
        fenda(pai, nome + 'b', x - 0.035 * esc, y + 0.045 * esc, z, rz0 + 40, 0.09 * esc, ry, grossa=g)
        fenda(pai, nome + 'c', x + 0.035 * esc, y + 0.045 * esc, z, rz0 - 40, 0.09 * esc, ry, grossa=g)

    # --------------------------------------------------------------- pernas curtas e GROSSAS
    for lado, s in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.33, 0.13, 0.33), R)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.31, 0.1, 0.31), R)
        c.p('canela' + lado, 'Pe' + lado, 'CaixaRedonda', (0, -0.16, 0.05), (0, 0, 0), (0.34, 0.13, 0.4), R, 0.55)
        for k in range(3):
            c.p('canela' + lado, 'Dedo%d' % k + lado, 'Esfera', ((k - 1) * 0.09, -0.17, 0.23), (0, 0, 0), (0.1, 0.09, 0.08), RL)
        fenda('perna' + lado, 'FendaCoxa' + lado, s * 0.05, -0.08, 0.16, s * 25, 0.1)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.44, 0), (0, 0, 0), (0.64, 0.3, 0.46), RE, 0.55)

    # --------------------------------------------------------------- corpo PODEROSO (v0.8f: meio-termo): peito largo
    # e forte, barriga firme (nem gordo nem "maromba"), ombros de pedra, braços grossos
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.15, 0), (0, 0, 0), (0.82, 0.66, 0.56), R, 0.62)
    c.p('tronco', 'Peito', 'CaixaRedonda', (0, 0.3, 0.1), (0, 0, 0), (0.7, 0.3, 0.44), R, 0.6)
    c.p('tronco', 'Barriga', 'Esfera', (0, 0.02, 0.08), (0, 0, 0), (0.66, 0.46, 0.5), R)
    y_fenda('tronco', 'FendaBarriga', 0.0, 0.07, 0.325, 1.4, 180)
    for lado, s in (('E', -1), ('D', 1)):
        y_fenda('tronco', 'FendaPeito' + lado, s * 0.17, 0.3, 0.325, 1.2, s * -15)
        fenda('tronco', 'FendaFlanco' + lado, s * 0.41, 0.1, 0.12, s * 55, 0.13, ry=s * 60)
        fenda('tronco', 'FendaCostas' + lado, s * 0.16, 0.2, -0.285, s * 30, 0.14)
    for k, (x, y, rz) in enumerate(((-0.12, 0.36, 30), (0.15, 0.32, -20), (0.0, 0.1, 10), (-0.24, 0.0, -40), (0.24, 0.02, 35))):
        c.p('tronco', 'PedraCostas%d' % k, 'CaixaRedonda', (x, y, -0.27), (20, 0, rz), (0.18, 0.14, 0.1), RE, 0.5)

    # --------------------------------------------------------------- braços fortes: ombro de pedra, antebraço grosso, punho grande
    for lado, s in (('E', -1), ('D', 1)):
        c.p('braco' + lado, 'Ombro' + lado, 'Esfera', (0, 0.0, 0), (0, 0, 0), (0.31, 0.29, 0.31), RL)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.25, 0.12, 0.25), R)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.05, 0), (0, 0, 0), (0.27, 0.09, 0.27), R)
        c.p('antebraco' + lado, 'Punho' + lado, 'Esfera', (0, -0.15, 0.02), (0, 0, 0), (0.28, 0.26, 0.28), RL)
        for k in range(3):
            c.p('antebraco' + lado, 'Nodulo%d' % k + lado, 'Esfera', ((k - 1) * 0.07, -0.18, 0.13), (0, 0, 0), (0.08, 0.07, 0.06), R)
        fenda('braco' + lado, 'FendaOmbro' + lado, s * 0.04, 0.0, 0.15, s * 40, 0.1)
        y_fenda('antebraco' + lado, 'FendaAntebraco' + lado, s * 0.02, -0.05, 0.13, 0.7, s * 15)

    # --------------------------------------------------------------- cabeça larga e quadrada assente no corpo, focinho chato
    K = 'cabeca'
    c.p(K, 'Cabeca', 'CaixaRedonda', (0, 0.3, 0), (0, 0, 0), (0.76, 0.58, 0.62), R, 0.62)
    c.p(K, 'Focinho', 'CaixaRedonda', (0, 0.17, 0.24), (0, 0, 0), (0.68, 0.2, 0.24), RL, 0.6)
    c.p(K, 'Boca', 'CaixaRedonda', (0, 0.105, 0.33), (0, 0, 0), (0.56, 0.018, 0.08), RE, 0.5)
    for lado, s in (('E', -1), ('D', 1)):
        c.p(K, 'PontoV' + lado, 'CaixaRedonda', (s * 0.15, 0.11, 0.365), (0, 0, 0), (0.022, 0.08, 0.02), 'mg_ponto', 0.4)
        c.p(K, 'PontoH' + lado, 'CaixaRedonda', (s * 0.15, 0.115, 0.37), (0, 0, 0), (0.07, 0.02, 0.02), 'mg_ponto', 0.4)
        c.p(K, 'Narina' + lado, 'Esfera', (s * 0.09, 0.22, 0.365), (0, 0, 0), (0.05, 0.03, 0.02), RE)
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.13, 0.4, 0.3), (-4, s * 16, 0), (0.1, 0.13, 0.05), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.13 - 0.02, 0.44, 0.32), (0, 0, 0), (0.03, 0.03, 0.015), 'brilho')
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.13, 0.5, 0.3), (-10, s * 16, s * -18), (0.15, 0.035, 0.05), RE, 0.5)
        fenda(K, 'FendaCara' + lado, s * 0.32, 0.36, 0.22, s * 50, 0.08, ry=s * 40, grossa=0.022)
    # 5 espinhos brancos a NASCER do alto da cabeça (base do cone = pivô, metida 4 cm dentro da cabeça)
    for k, (x, y, z, rz, e) in enumerate(((0, 0.55, 0.04, 0, 1.0), (-0.18, 0.54, 0.02, 14, 0.85), (0.18, 0.54, 0.02, -14, 0.85),
                                          (-0.31, 0.47, 0.0, 48, 0.72), (0.31, 0.47, 0.0, -48, 0.72))):
        c.p(K, 'Espinho%d' % k, 'Cone', (x, y, z), (-6, 0, rz), (0.13 * e, 0.2 * e, 0.13 * e), 'mg_espinho')
    for k in range(3):
        c.p('tronco', 'EspinhoCostas%d' % k, 'Cone', ((k - 1) * 0.18, 0.32 - abs(k - 1) * 0.06, -0.3), (-60, 0, (1 - k) * 15), (0.09, 0.14, 0.09), 'mg_espinho')
    return c

def aplicar_no_elenco(caminho):
    """troca o C13_Magma() antigo de ITMElenco.cs por este"""
    src = open(caminho).read()
    a = src.index('        // 14. Magma\n')
    b = src.index('\n        }\n', src.index('static GameObject C13_Magma()')) + len('\n        }\n')
    novo = magma().fim()
    if src[a:b] != novo:
        open(caminho, 'w').write(src[:a] + novo + src[b:])
