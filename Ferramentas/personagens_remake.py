# REMAKE (18/12/2026): mudanças por personagem pedidas pelo Augusto.
# Este ficheiro é executado DENTRO do personagens_hd.py (usa _pp, _gt, _g, _m, novos, chars...).
# Preenche: RK_BASE_DE (corpo base copiado de outra personagem), RK_RECOR, RK_REMOVER, RK_AJUSTAR, RK_AJUSTAR_G (grupos), RK_EXTRA.
import math as _rm
import random as _rr

def _cor(cor, liso=0.4, metal=0.0, em=None, emi=0.0): return dict(cor=cor, liso=liso, metal=metal, em=em, emi=emi, tex=None, rec=False)


RK_BASE_DE, RK_RECOR, RK_REMOVER, RK_AJUSTAR, RK_AJUSTAR_G, RK_EXTRA, RK_NOVOS = {}, {}, {}, {}, {}, {}, {}


def _fio(g, nome, mat, n, larg, y0, queda, z0, zq=0.012, tam=0.024, achatar=0.7):
    """colar/corrente em arco à frente do peito"""
    o = []
    for k in range(n):
        a = -1 + 2.0 * k / (n - 1)
        o.append(_pp(g, '%s%d' % (nome, k), 'Esfera', (a * larg, y0 - (1 - a * a) * queda, z0 + (1 - a * a) * zq), (0, 0, 0), (tam, tam, tam * achatar), mat))
    return o


def _estrela(g, nome, pos, raio, mat, esp=0.012, rot_y=0):
    """estrela de 5 pontas feita com 5 losangos"""
    o = []
    for k in range(5):
        a = k * 72
        dx, dy = _rm.sin(_rm.radians(a)) * raio * 0.5, _rm.cos(_rm.radians(a)) * raio * 0.5
        o.append(_pp(g, '%s%d' % (nome, k), 'CaixaRedonda', (pos[0] + dx, pos[1] + dy, pos[2]), (0, rot_y, -a + 45), (raio * 0.42, raio * 0.42, esp), mat, 0.2))
    o.append(_pp(g, nome + 'C', 'Esfera', pos, (0, 0, 0), (raio * 0.5, raio * 0.5, esp * 1.2), mat))
    return o


def _sapatilha_rk(m, acento, lingua='rk_sapatilha', bainha=None, larg=1.0):
    """detalhes de sapatilha chunky (o mesmo do Paulo): língua, calcanhar e faixa na sola; bainha empilhada opcional"""
    out = []
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        if bainha:
            for k in range(2):
                out.append(_pp(g, 'RK_Bainha%d' % k, 'Esfera', (0, -0.125 + k * 0.045, 0.0), (0, k * 40, 0), ((0.27 - k * 0.01) * larg, 0.05, (0.265 - k * 0.01) * larg), bainha))
        out.append(_pp(g, 'RK_Lingua', 'CaixaRedonda', (0, -0.125, 0.06), (-25, 0, 0), (0.13, 0.045, 0.11), lingua, 0.5))
        out.append(_pp(g, 'RK_Calcanhar', 'CaixaRedonda', (0, -0.18, -0.118), (0, 0, 0), (0.19, 0.1, 0.035), acento, 0.45))
        out.append(_pp(g, 'RK_FaixaSola', 'CaixaRedonda', (0, -0.236, 0.045), (0, 0, 0), (0.245, 0.014, 0.355), acento, 0.3))
    return out


# =================================================================== MOURÃO (10): sem corrente, mais "cheiinho"
RK_REMOVER[10] = r'^Fio(_\d+)?$'
RK_AJUSTAR[10] = [
    (r'^Tronco$', dict(esc=(1.17, 1.03, 1.27))),
    (r'^Casaco(_17)?$', dict(esc=(1.12, 1.03, 1.27), mpos=(1.15, 1, 1))),
    (r'^Casaco_20$', dict(esc=(1.16, 1.03, 1.27), mpos=(1, 1, 1.3))),
    (r'^(Gola|Bolso)(_\d+)?$', dict(mpos=(1.15, 1, 1.27))),
    (r'^Anca$', dict(esc=(1.15, 1.05, 1.22))),
    (r'^Perna(_\d+)?(_B)?$', dict(esc=(1.13, 1, 1.13))),
    (r'^Braco(_\d+)?(_B)?$', dict(esc=(1.12, 1, 1.12))),
    (r'^Pescoco$', dict(esc=(1.3, 1, 1.3))),
    (r'^Cabeca_\d+$', dict(esc=(1.04, 1, 1.03))),
    (r'^Orelha(_\d+)?$', dict(mpos=(1.04, 1, 1))),
]
RK_AJUSTAR_G[10] = [(r'^Braco[ED]$', dict(mpos=(1.12, 1, 1))), (r'^Perna[ED]$', dict(mpos=(1.1, 1, 1)))]


def _mourao_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_Barriga', 'Esfera', (0, 0.05, 0.12), (0, 0, 0), (0.36, 0.34, 0.22), 'rk_auto_tshirt_preta'))
    return out


# =================================================================== JHONNY B. (11): sobretudo, camisola de malha e cachecol universitário
novos['rk_jh_casaco'] = _g('#c89a68', '#7a5534', 0.3)
novos['rk_jh_casaco_esc'] = _cor('#6b4a2c', 0.35)
novos['rk_jh_malha'] = _g('#f1e6d2', '#bfae92', 0.2)
novos['rk_jh_malha_risca'] = _cor('#d9ccb4', 0.2)
novos['rk_jh_bota'] = _g('#6a4026', '#2c180c', 0.6)
novos['rk_jh_botao'] = _cor('#2b1a10', 0.7)
novos['rk_uni_bordo'] = _g('#8e2434', '#4e0f19', 0.25)
novos['rk_uni_ouro'] = _cor('#e0b04a', 0.3)
novos['rk_uni_azul'] = _cor('#1d2b55', 0.3)
RK_RECOR[11] = [(r'^Tronco', 'hoodie_cinza', 'rk_jh_malha'), (r'.*', 'hoodie_cinza', 'rk_jh_casaco'), (r'.*', 'hoodie_cinza2', 'rk_jh_casaco'),
                (r'^Punho', '.*', 'rk_jh_malha'), (r'^Sapato', 'branco', 'rk_jh_bota')]
RK_REMOVER[11] = r'^(Capuz|Cordao(_\d+)?|Bolso|Estampa)$'


def _jhonny_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # sobretudo aberto: painéis da frente, costas, lapelas, botões e bolsos
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Sobretudo', 'CaixaRedonda', (s_ * 0.19, 0.16, 0.012), (0, 0, 0), (0.24, 0.5, 0.345), 'rk_jh_casaco', 0.4))
        out.append(_pp(T, 'RK_Lapela', 'CaixaRedonda', (s_ * 0.1, 0.29, 0.172), (-12, s_ * 8, s_ * -24), (0.085, 0.2, 0.03), 'rk_jh_casaco_esc', 0.4))
        out.append(_pp('raiz', 'RK_Aba', 'CaixaRedonda', (s_ * 0.2, 0.5, -0.01), (0, 0, s_ * 4), (0.09, 0.26, 0.3), 'rk_jh_casaco', 0.4))
        out.append(_pp(T, 'RK_Ombro', 'Esfera', (s_ * 0.23, 0.36, 0), (0, 0, 0), (0.2, 0.11, 0.33), 'rk_jh_casaco'))
    out.append(_pp(T, 'RK_SobretudoCostas', 'CaixaRedonda', (0, 0.16, -0.04), (0, 0, 0), (0.58, 0.5, 0.3), 'rk_jh_casaco', 0.4))
    out.append(_pp('raiz', 'RK_AbaCostas', 'CaixaRedonda', (0, 0.5, -0.05), (0, 0, 0), (0.5, 0.28, 0.25), 'rk_jh_casaco', 0.4))
    out.append(_pp(T, 'RK_Costura', 'Cubo', (0, 0.1, -0.192), (0, 0, 0), (0.012, 0.4, 0.02), 'rk_jh_casaco_esc'))
    for k in range(2):
        out.append(_pp(T, 'RK_Botao%d' % k, 'Cilindro', (-0.115, 0.1 - k * 0.11, 0.185), (90, 0, 0), (0.035, 0.012, 0.035), 'rk_jh_botao'))
    # camisola de malha: gola alta e riscas canelado
    out.append(_pp(T, 'RK_GolaAlta', 'Cilindro', (0, 0.39, 0), (0, 0, 0), (0.2, 0.07, 0.19), 'rk_jh_malha'))
    for k in range(4):
        out.append(_pp(T, 'RK_Canelado%d' % k, 'Cubo', (-0.03 + k * 0.02, 0.1, 0.16), (0, 0, 0), (0.006, 0.36, 0.012), 'rk_jh_malha_risca'))
    # cachecol universitário (bordô, dourado e azul) com franjas
    out.append(_pp(T, 'RK_CachecolVolta', 'Cilindro', (0, 0.375, 0.012), (6, 0, 0), (0.32, 0.075, 0.3), 'rk_uni_bordo'))
    out.append(_pp(T, 'RK_CachecolVolta2', 'Cilindro', (0, 0.325, 0.025), (12, 0, 0), (0.33, 0.06, 0.31), 'rk_uni_bordo'))
    for s_, comp in ((-1, 0.36), (1, 0.27)):
        x = s_ * 0.075; yc = 0.33 - comp / 2
        out.append(_pp(T, 'RK_CachecolPonta', 'CaixaRedonda', (x, yc, 0.178), (4, 0, s_ * -4), (0.1, comp, 0.035), 'rk_uni_bordo', 0.35))
        for k in range(3):
            y = yc - comp / 2 + 0.05 + k * 0.035
            out.append(_pp(T, 'RK_CachecolRisca%d' % k, 'CaixaRedonda', (x + s_ * (yc - y) * 0.07, y, 0.181), (4, 0, s_ * -4), (0.104, 0.016 if k != 1 else 0.01, 0.038), 'rk_uni_ouro' if k != 1 else 'rk_uni_azul', 0.3))
        for k in range(4):
            out.append(_pp(T, 'RK_Franja%d' % k, 'Cilindro', (x - 0.036 + k * 0.024 + s_ * comp * 0.035, yc - comp / 2 - 0.015, 0.178), (0, 0, 0), (0.012, 0.022, 0.012), 'rk_uni_bordo'))
    out.append(_pp(T, 'RK_Brasao', 'CaixaRedonda', (-0.075, 0.2, 0.198), (4, 0, 4), (0.045, 0.05, 0.008), 'rk_uni_ouro', 0.6))
    return out


# =================================================================== SANTOS (12): estilo Starboy (o melhor dos base)
novos['rk_st_tee'] = _g('#2a2a30', '#0b0b0e', 0.35)
novos['rk_st_couro'] = _g('#3a3a42', '#070708', 0.82)
novos['rk_st_cetim'] = _g('#e0213a', '#7a0614', 0.85)
novos['rk_st_calca'] = _g('#2b2d33', '#0e0f12', 0.3)
novos['rk_st_bota'] = _g('#3b3b44', '#050506', 0.92)
novos['rk_st_estrela'] = _cor('#ff3b4e', 0.7, 0.2, '#ff2238', 2.2)
novos['rk_st_rasgo'] = _cor('#f2eee8', 0.2)
RK_RECOR[12] = [(r'^(Blusa)', 'blusa_preta', 'rk_st_tee'), (r'.*', 'couro', 'rk_st_couro'), (r'.*', 'ganga_escura', 'rk_st_calca'),
                (r'.*', 'bota_preta', 'rk_st_bota'), (r'^Gola', '.*', 'rk_st_cetim')]
RK_REMOVER[12] = r'^Peitoral(_\d+)?$'


def _santos_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # forro vermelho de cetim a espreitar nas bandas do casaco
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Forro', 'CaixaRedonda', (s_ * 0.118, 0.17, 0.17), (0, s_ * -10, 0), (0.02, 0.42, 0.03), 'rk_st_cetim', 0.3))
        for k in range(4):   # tachas nos ombros
            out.append(_pp(T, 'RK_TachaOmbro', 'Cone', (s_ * (0.17 + k * 0.03), 0.385 - k * 0.006, 0.02 - k * 0.03), (0, 0, 0), (0.024, 0.03, 0.024), 'hd_prata'))
        out.append(_pp(T, 'RK_BolsoFecho', 'Cubo', (s_ * 0.19, 0.06, 0.178), (0, s_ * -12, s_ * 25), (0.11, 0.008, 0.01), 'hd_prata'))
    # estrela vermelha a brilhar na t-shirt
    out += _estrela(T, 'RK_EstrelaTee', (0.0, 0.08, 0.185), 0.07, 'rk_st_estrela', 0.01)
    # dois fios: um curto com estrela de prata, um comprido com cruz
    out += _fio(T, 'RK_FioCurto', 'hd_prata', 11, 0.085, 0.375, 0.08, 0.17, tam=0.018)
    out += _estrela(T, 'RK_Pendente', (0.0, 0.282, 0.2), 0.05, 'hd_prata', 0.012)
    out += _fio(T, 'RK_FioLongo', 'hd_prata', 15, 0.11, 0.385, 0.17, 0.175, tam=0.016)
    out.append(_pp(T, 'RK_CruzV', 'CaixaRedonda', (0, 0.17, 0.198), (0, 0, 0), (0.022, 0.085, 0.012), 'hd_prata', 0.2))
    out.append(_pp(T, 'RK_CruzH', 'CaixaRedonda', (0, 0.188, 0.198), (0, 0, 0), (0.06, 0.02, 0.012), 'hd_prata', 0.2))
    # brinco em cruz e anéis
    out.append(_pp(C, 'RK_BrincoCruz', 'CaixaRedonda', (-0.362, 0.2, 0.0), (0, 0, 0), (0.012, 0.05, 0.01), 'hd_prata', 0.2))
    out.append(_pp(C, 'RK_BrincoCruzH', 'CaixaRedonda', (-0.362, 0.212, 0.0), (0, 0, 0), (0.012, 0.012, 0.03), 'hd_prata', 0.2))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_Anel', 'Cilindro', (0, -0.19, 0.05), (0, 0, 0), (0.05, 0.02, 0.05), 'hd_prata'))
    # cinto com tachas e corrente de carteira
    out.append(_pp('raiz', 'RK_Cinto', 'CaixaRedonda', (0, 0.645, 0), (0, 0, 0), (0.465, 0.045, 0.31), 'rk_st_couro', 0.4))
    for k in range(7):
        a = -0.18 + k * 0.06
        if abs(a) < 0.03: continue
        out.append(_pp('raiz', 'RK_TachaCinto', 'Esfera', (a, 0.645, 0.15 - abs(a) * 0.12), (0, 0, 0), (0.02, 0.02, 0.014), 'hd_prata'))
    for k in range(5):
        out.append(_pp('raiz', 'RK_CorrenteCarteira%d' % k, 'Esfera', (0.15 + k * 0.012, 0.6 - (k * 0.2) ** 2 * 0.25 - k * 0.012, 0.13 - k * 0.006), (0, 0, 0), (0.02, 0.02, 0.014), 'hd_prata'))
    # rasgos nos joelhos e fecho nas botas
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Joelho', 'CaixaRedonda', (0, 0.0, 0.085), (0, 0, 0), (0.09, 0.05, 0.02), 'santos_pele', 0.4))
        for k in range(3):
            out.append(_pp(g, 'RK_Fio%d' % k, 'Cubo', (0, -0.015 + k * 0.015, 0.094), (0, 0, 0), (0.1, 0.004, 0.006), 'rk_st_rasgo'))
        out.append(_pp(g, 'RK_FechoBota', 'Cubo', (0.1, -0.14, 0.01), (0, 0, 0), (0.008, 0.11, 0.02), 'hd_prata'))
        out.append(_pp(g, 'RK_Salto', 'CaixaRedonda', (0, -0.255, -0.08), (0, 0, 0), (0.2, 0.035, 0.08), 'hd_prata', 0.3))
    # mais caracóis por cima (mais volume)
    rnd = _rr.Random(12)
    for k in range(14):
        u = rnd.uniform(0, 2 * _rm.pi); dy = rnd.uniform(0.55, 0.95); rr_ = _rm.sqrt(1 - dy * dy)
        dx, dz = rr_ * _rm.cos(u), rr_ * _rm.sin(u)
        if dz > 0.6: continue
        out.append(_pp(C, 'RK_Caracol%d' % k, 'Esfera', (dx * 0.39, 0.45 + dy * 0.3, -0.07 + dz * 0.34), (0, 0, 0), (0.12, 0.1, 0.12), 'rk_auto_santos_cabelo'))
    return out


# =================================================================== MJC (15): professora mais cuidada
novos['rk_mjc_bota'] = _g('#7a4a2c', '#3a1f10', 0.55)
novos['rk_mjc_cartao'] = _cor('#f5f7fb', 0.4)
novos['rk_mjc_fita'] = _cor('#1e4fb4', 0.35)
novos['rk_mjc_perola'] = _cor('#f4efe4', 0.9, 0.1)
RK_RECOR[15] = [(r'^Sapato', 'dt_sapato', 'rk_mjc_bota')]


def _mjc_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # madeixas onduladas que caem pelos ombros (com pontas viradas para fora)
    for s_ in (-1, 1):
        for k, (x, y, z, sy, rz) in enumerate(((0.3, 0.42, 0.13, 0.24, 8), (0.34, 0.2, 0.08, 0.26, -6), (0.36, 0.0, 0.02, 0.22, 10), (0.28, -0.12, -0.12, 0.2, -14))):
            out.append(_pp(C, 'RK_Madeixa%d' % k, 'Esfera', (s_ * x, y, z), (0, 0, s_ * rz), (0.15, sy, 0.17), 'rk_auto_dt_cabelo'))
        out.append(_pp(C, 'RK_PontaCaracol', 'Esfera', (s_ * 0.42, -0.2, -0.02), (0, 0, s_ * 40), (0.12, 0.09, 0.12), 'rk_auto_dt_cabelo'))
    for k in range(5):   # camadas na franja
        out.append(_pp(C, 'RK_Franja%d' % k, 'CaixaRedonda', (-0.2 + k * 0.1, 0.62 - abs(k - 2) * 0.03, 0.22 - abs(k - 2) * 0.03), (40, 0, (k - 2) * -12), (0.13, 0.05, 0.16), 'rk_auto_dt_cabelo', 0.6))
    for k in range(6):   # volume atrás
        a = -0.25 + k * 0.1
        out.append(_pp(C, 'RK_Volume%d' % k, 'Esfera', (a, 0.1 - abs(a) * 0.3, -0.3), (0, 0, 0), (0.15, 0.3, 0.14), 'rk_auto_dt_cabelo'))
    # cordão do cartão de professora + cartão ITM
    out += _fio(T, 'RK_Fita', 'rk_mjc_fita', 13, 0.1, 0.38, 0.34, 0.165, zq=0.01, tam=0.02, achatar=0.5)
    out.append(_pp(T, 'RK_Cartao', 'CaixaRedonda', (0, -0.01, 0.185), (0, 0, 0), (0.08, 0.11, 0.01), 'rk_mjc_cartao', 0.3))
    out.append(_pp(T, 'RK_CartaoBanda', 'CaixaRedonda', (0, 0.025, 0.19), (0, 0, 0), (0.08, 0.025, 0.008), 'rk_mjc_fita', 0.3))
    out.append(_pp(T, 'RK_CartaoFoto', 'CaixaRedonda', (-0.018, -0.025, 0.191), (0, 0, 0), (0.025, 0.03, 0.006), 'dt_pele', 0.3))
    # colar de pérolas curto
    out += _fio(T, 'RK_Perola', 'rk_mjc_perola', 11, 0.07, 0.385, 0.045, 0.14, tam=0.022, achatar=1)
    # botins de salto
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_CanoBota', 'Cilindro', (0, -0.15, 0.005), (0, 0, 0), (0.19, 0.06, 0.19), 'rk_mjc_bota'))
        out.append(_pp(g, 'RK_Salto', 'CaixaRedonda', (0, -0.255, -0.09), (0, 0, 0), (0.08, 0.05, 0.07), 'rk_mjc_bota', 0.3))
    return out


# =================================================================== VICENTE (18): marcas caras (monograma inventado "VC", sem logótipos reais)
novos['rk_vi_monograma'] = dict(cor='#ffffff', liso=0.45, metal=0, em=None, emi=0, tex='rk_monograma', rec=False)
novos['rk_vi_couro'] = _g('#6b4325', '#2e1a0b', 0.6)
novos['rk_vi_preto'] = _g('#2a2a2e', '#0d0d10', 0.35)
novos['rk_vi_canelado'] = _cor('#141416', 0.3)
novos['rk_vi_branco'] = _g('#ffffff', '#e5e2dc', 0.6)
novos['rk_vi_lente'] = _cor('#1b1410', 0.95, 0.3)
RK_RECOR[18] = [(r'^(TroncoRoupa|Gola)$', 'vi_tshirt', 'rk_vi_preto'), (r'^Manga', 'vi_tshirt', 'rk_vi_couro'), (r'^(Braco|Antebraco)', 'vi_pele', 'rk_vi_couro'),
                (r'.*', 'vi_calca', 'rk_vi_preto'), (r'^Sapato', 'branco', 'rk_vi_branco'), (r'.*', 'vi_cinto', 'rk_vi_couro'), (r'^Fivela', 'metal', 'hd_ouro')]


def _vicente_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # blusão com monograma (frente aberta, costas, gola e punhos canelados)
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Blusao', 'CaixaRedonda', (s_ * 0.17, 0.17, 0.01), (0, 0, 0), (0.22, 0.46, 0.33), 'rk_vi_monograma', 0.4))
        out.append(_pp(T, 'RK_Fecho', 'Cubo', (s_ * 0.06, 0.17, 0.175), (0, 0, 0), (0.012, 0.42, 0.012), 'hd_ouro'))
    out.append(_pp(T, 'RK_BlusaoCostas', 'CaixaRedonda', (0, 0.17, -0.03), (0, 0, 0), (0.52, 0.46, 0.29), 'rk_vi_monograma', 0.4))
    out.append(_pp(T, 'RK_BainhaBlusao', 'CaixaRedonda', (0, -0.05, -0.005), (0, 0, 0), (0.54, 0.06, 0.345), 'rk_vi_canelado', 0.4))
    out.append(_pp(T, 'RK_GolaBlusao', 'Cilindro', (0, 0.385, -0.01), (0, 0, 0), (0.26, 0.045, 0.24), 'rk_vi_canelado'))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if g:
            out.append(_pp(g, 'RK_PunhoBlusao', 'Cilindro', (0, -0.085, 0), (0, 0, 0), (0.15, 0.03, 0.15), 'rk_vi_canelado'))
    # fio de ouro fino
    out += _fio(T, 'RK_FioOuro', 'hd_ouro', 11, 0.07, 0.385, 0.07, 0.16, tam=0.018)
    # cinto com fivela grande em "V"
    for s_ in (-1, 1):
        out.append(_pp('raiz', 'RK_FivelaV', 'CaixaRedonda', (s_ * 0.022, 0.643, 0.168), (0, 0, s_ * 22), (0.022, 0.07, 0.016), 'hd_ouro', 0.2))
    # mala a tiracolo com monograma e alça dourada
    out.append(_pp('raiz', 'RK_Mala', 'CaixaRedonda', (0.2, 0.6, 0.13), (0, -20, 0), (0.14, 0.12, 0.06), 'rk_vi_monograma', 0.4))
    out.append(_pp('raiz', 'RK_MalaFecho', 'CaixaRedonda', (0.2, 0.635, 0.158), (0, -20, 0), (0.05, 0.02, 0.012), 'hd_ouro', 0.3))
    for k in range(9):
        t = k / 9.0
        out.append(_pp(T, 'RK_Alca%d' % k, 'Esfera', (0.21 - t * 0.38, -0.02 + t * 0.4, 0.17 + _rm.sin(t * _rm.pi) * 0.02), (0, 0, 0), (0.02, 0.02, 0.014), 'hd_ouro'))
    # óculos de sol em cima da cabeça
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_Lente', 'CaixaRedonda', (s_ * 0.1, 0.63, 0.22), (-35, s_ * 12, 0), (0.15, 0.08, 0.02), 'rk_vi_lente', 0.5))
        out.append(_pp(C, 'RK_Haste', 'CaixaRedonda', (s_ * 0.3, 0.58, 0.05), (0, s_ * 60, 0), (0.26, 0.015, 0.015), 'hd_ouro', 0.3))
    out.append(_pp(C, 'RK_PonteOculos', 'CaixaRedonda', (0, 0.64, 0.235), (-35, 0, 0), (0.05, 0.015, 0.012), 'hd_ouro', 0.3))
    # topete curto (mantém o buzz loiro)
    for k in range(5):
        out.append(_pp(C, 'RK_Topete%d' % k, 'CaixaRedonda', (-0.12 + k * 0.06, 0.69 - abs(k - 2) * 0.01, 0.12), (-30, 0, (k - 2) * -8), (0.09, 0.05, 0.16), 'rk_auto_vi_cabelo', 0.6))
    # sapatilhas de luxo: calcanhar dourado
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_CalcanharOuro', 'CaixaRedonda', (0, -0.18, -0.118), (0, 0, 0), (0.16, 0.09, 0.03), 'hd_ouro', 0.45))
    return out


# =================================================================== CRIA DO RIO (22): de chinelo, pés à mostra
novos['rk_cr_chinelo'] = _g('#1a1a1d', '#050505', 0.35)
novos['rk_cr_chinelo_cima'] = _cor('#e8222f', 0.35)
RK_RECOR[22] = [(r'^Pe[ED]$', 'cr_meia', 'cr_pele'), (r'^Chinelo', 'cr_preto', 'rk_cr_chinelo')]
RK_REMOVER[22] = r'^(Meia[ED]|Tira[ED])$'


def _cria_rk(gr, pa):
    m = _gt(gr); out = []
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Tornozelo', 'Esfera', (0, -0.175, 0.0), (0, 0, 0), (0.13, 0.1, 0.13), 'cr_pele'))
        out.append(_pp(g, 'RK_SolaCima', 'CaixaRedonda', (0, -0.232, 0.05), (0, 0, 0), (0.205, 0.014, 0.325), 'rk_cr_chinelo_cima', 0.35))
        for k in range(5):   # dedos
            x = -0.055 + k * 0.027
            r = 0.04 if k == 0 or k == 4 else 0.034
            out.append(_pp(g, 'RK_Dedo%d' % k, 'Esfera', (x if lado == 'CanelaD' else -x, -0.218, 0.17 - abs(k - 1.2) * 0.008), (0, 0, 0), (r, r * 0.8, r), 'cr_pele'))
        # tira em "V" do chinelo
        sx = 1 if lado == 'CanelaD' else -1
        out.append(_pp(g, 'RK_Poste', 'Cilindro', (sx * -0.035, -0.222, 0.14), (0, 0, 0), (0.014, 0.025, 0.014), 'rk_cr_chinelo_cima'))
        for s_ in (-1, 1):
            out.append(_pp(g, 'RK_Tira', 'CaixaRedonda', (sx * -0.035 + s_ * 0.05, -0.2, 0.09), (0, s_ * 35, 0), (0.018, 0.022, 0.14), 'rk_cr_chinelo_cima', 0.3))
    return out


# =================================================================== PAULA (29): versão dela do novo Paulo
RK_RECOR[29] = [(r'.*', 'paulo_tshirt', 'rk_paulo_tshirt'), (r'.*', 'manga_preta', 'paulo_pele'), (r'^(Perna|Canela)[ED]$', 'paulo_pele', 'rk_ganga_lavada'),
                (r'^Sapato', 'branco', 'rk_sapatilha'), (r'^Sola', 'sola_escura', 'rk_sola'), (r'.*', 'pa_cabelo', 'rk_paulo_cabelo')]
RK_REMOVER[29] = r'^(Saia|SaiaCoxa[ED]|SaiaBainha[ED])$'
RK_AJUSTAR[29] = [
    (r'^Tronco$', dict(esc=(1.1, 1.08, 1.1), pos=(0, -0.02, 0))),
    (r'^Manga(_\d+)?$', dict(esc=(1.15, 1.45, 1.15), pos=(0, -0.035, 0))),
    (r'^Estampa$', dict(pos=(0, -0.02, 0.014))),
    (r'^Perna[ED]$', dict(esc=(1.75, 1.05, 1.75))),
    (r'^Canela[ED]$', dict(esc=(1.85, 1.08, 1.85))),
    (r'^Sapato(_\d+)?$', dict(esc=(1.15, 1.15, 1.1))),
    (r'^Sola(_\d+)?$', dict(esc=(1.16, 1.55, 1.11), pos=(0, -0.006, 0))),
    (r'^Cos$', dict(esc=(1.02, 1, 1.02))),
]


def _paula_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp('raiz', 'RK_Anca', 'CaixaRedonda', (0, 0.555, 0), (0, 0, 0), (0.44, 0.2, 0.3), 'rk_ganga_lavada', 0.4))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_CosturaLado', 'Cubo', (s_ * 0.255, 0.14, 0), (0, 0, 0), (0.012, 0.42, 0.03), 'rk_paulo_tshirt_esc'))
        # pontas das tranças com argolas douradas
        out.append(_pp(C, 'RK_PontaTranca', 'Esfera', (s_ * 0.33, -0.17, -0.18), (0, 0, 0), (0.12, 0.13, 0.12), 'rk_paulo_cabelo'))
        out.append(_pp(C, 'RK_AnelTranca', 'Cilindro', (s_ * 0.34, -0.1, -0.17), (0, 0, 0), (0.1, 0.03, 0.1), 'hd_ouro'))
        out.append(_pp(C, 'RK_AnelTranca2', 'Cilindro', (s_ * 0.36, 0.13, -0.09), (0, 0, 0), (0.12, 0.025, 0.12), 'hd_ouro'))
    out += _fio(T, 'RK_Elo', 'hd_prata', 9, 0.1, 0.385, 0.06, 0.168, tam=0.022)
    out += _sapatilha_rk(m, 'rk_teal', bainha='rk_ganga_lavada', larg=1.0)
    return out


# =================================================================== TEAM DINO GUY (8) e TEAM MAGMA GUY (9): novos do zero
# corpo humano de base (o do Vicente), por cima: capuz de dinossauro, máscara, uniforme, colete, cauda
RK_BASE_DE[8] = 18
RK_BASE_DE[9] = 18
novos['rk_td_capuz'] = _g('#2f8cff', '#123f99', 0.35)
novos['rk_td_hoodie'] = _g('#2a7ff0', '#0f347f', 0.3)
novos['rk_td_escuro'] = _g('#1b2440', '#0a0e1c', 0.35)
novos['rk_td_acento'] = _g('#ffd23a', '#f08a10', 0.45)
novos['rk_td_barriga'] = _g('#9fd8ff', '#4d9ae6', 0.35)
novos['rk_td_luva'] = _cor('#161a24', 0.4)
novos['rk_td_bota'] = _g('#2a2f3c', '#0b0d12', 0.5)
novos['rk_td_dente'] = _cor('#f6f4ea', 0.6)
novos['rk_td_pele'] = _cor('#e8b892', 0.4)
novos['rk_tm_capuz'] = _g('#ff3b2b', '#8f0d0a', 0.35)
novos['rk_tm_hoodie'] = _g('#e5332a', '#7c0c0c', 0.3)
novos['rk_tm_escuro'] = _g('#2a2224', '#0d0a0b', 0.35)
novos['rk_tm_lava'] = _cor('#ff7a12', 0.6, 0, '#ff5a00', 2.4)
novos['rk_tm_obsidiana'] = _g('#3b3540', '#0b090d', 0.85)
novos['rk_tm_pele'] = _cor('#9a5f3c', 0.4)
for _c, cap, hood, esc, pele in ((8, 'rk_td_capuz', 'rk_td_hoodie', 'rk_td_escuro', 'rk_td_pele'), (9, 'rk_tm_capuz', 'rk_tm_hoodie', 'rk_tm_escuro', 'rk_tm_pele')):
    RK_RECOR[_c] = [(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', hood), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', hood), (r'^Mao', 'vi_pele', 'rk_td_luva'),
                    (r'.*', 'vi_pele', pele), (r'.*', 'vi_calca', esc), (r'^Sapato', 'branco', 'rk_td_bota'), (r'^Sola', '.*', 'rk_td_luva'),
                    (r'.*', 'vi_cinto', 'rk_td_luva'), (r'.*', 'vi_cabelo', 'rk_td_luva')]
    RK_REMOVER[_c] = r'^(Buzz\w*|Sorriso|Dentes|Fivela)$'


def _team_rk(magma):
    esp_ = magma == 'espectro'
    if esp_:
        cap, esc, ac, esp, barr = 'rk_te_capuz', 'rk_te_escuro', 'rk_te_runa', 'rk_te_chifre', 'rk_te_runa'
    else:
        cap = 'rk_tm_capuz' if magma else 'rk_td_capuz'
        esc = 'rk_tm_escuro' if magma else 'rk_td_escuro'
        ac = 'rk_tm_lava' if magma else 'rk_td_acento'
        esp = 'rk_tm_obsidiana' if magma else 'rk_td_acento'
        barr = 'rk_tm_lava' if magma else 'rk_td_barriga'

    def fn(gr, pa):
        m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
        # capuz de dinossauro: emoldura a cara, com focinho/pala, dentes, olhos e narinas
        out.append(_pp(C, 'RK_Capuz', 'Esfera', (0, 0.42, -0.1), (0, 0, 0), (0.84, 0.78, 0.74), cap))
        out.append(_pp(C, 'RK_Focinho', 'CaixaRedonda', (0, 0.66, 0.2), (-12, 0, 0), (0.6, 0.14, 0.34), cap, 0.55))
        for k in range(9):
            a = -1 + k * 0.25
            out.append(_pp(C, 'RK_Dente%d' % k, 'Cone', (a * 0.26, 0.565, 0.33 - a * a * 0.08), (180, 0, 0), (0.045, 0.06, 0.045), 'rk_td_dente'))
        for s_ in (-1, 1):
            out.append(_pp(C, 'RK_OlhoDino', 'Esfera', (s_ * 0.16, 0.77, 0.24), (0, 0, 0), (0.12, 0.12, 0.1), 'rk_td_dente'))
            out.append(_pp(C, 'RK_PupilaDino', 'Esfera', (s_ * 0.16, 0.775, 0.285), (0, 0, 0), (0.06, 0.07, 0.03), 'olho'))
            out.append(_pp(C, 'RK_Narina', 'Esfera', (s_ * 0.07, 0.69, 0.37), (0, 0, 0), (0.035, 0.02, 0.02), esc))
            if magma:   # chifres de obsidiana
                out.append(_pp(C, 'RK_Chifre', 'Cone', (s_ * 0.27, 0.8, 0.0), (0, 0, s_ * -30), (0.09, 0.2, 0.09), esp))
        # placas/espinhos ao longo do capuz até às costas
        for k in range(6):
            t = k / 5.0
            ang = _rm.radians(-10 - t * 120)
            y, z = 0.42 + _rm.cos(ang - _rm.pi / 2 + _rm.pi / 2) * 0.0, 0
            py = 0.42 + 0.39 * _rm.cos(_rm.radians(t * 115))
            pz = -0.1 + 0.37 * _rm.sin(_rm.radians(t * 115)) * -1
            out.append(_pp(C, 'RK_Espinho%d' % k, 'Cone', (0, py, pz), (-t * 115, 0, 0), (0.05, 0.13 - t * 0.03, 0.13 - t * 0.03), esp))
        # máscara (bandana) a tapar a boca e o nariz, com o símbolo da equipa ao centro
        out.append(_pp(C, 'RK_Mascara', 'Esfera', (0, 0.17, 0.09), (0, 0, 0), (0.7, 0.32, 0.53), esc))
        out.append(_pp(C, 'RK_MascaraPonta', 'Cone', (0, 0.05, 0.3), (180, 0, 0), (0.12, 0.08, 0.04), esc))
        # uniforme: colete tático, emblema, bolsos, faixa da barriga
        out.append(_pp(T, 'RK_Colete', 'CaixaRedonda', (0, 0.19, 0), (0, 0, 0), (0.5, 0.34, 0.33), esc, 0.35))
        out.append(_pp(T, 'RK_Emblema', 'Quad', (0, 0.22, 0.168), (0, 0, 0), (0.17, 0.17, 1), 'rk_te_emblema' if esp_ else ('emblema_magma' if magma else 'emblema_dino')))
        for s_ in (-1, 1):
            out.append(_pp(T, 'RK_BolsoColete', 'CaixaRedonda', (s_ * 0.15, 0.08, 0.17), (0, 0, 0), (0.1, 0.09, 0.04), esc, 0.4))
            out.append(_pp(T, 'RK_AbaBolso', 'CaixaRedonda', (s_ * 0.15, 0.12, 0.19), (0, 0, 0), (0.105, 0.025, 0.03), ac, 0.4))
            out.append(_pp(T, 'RK_Ombreira', 'CaixaRedonda', (s_ * 0.24, 0.37, 0), (0, 0, s_ * -15), (0.16, 0.05, 0.26), esc, 0.4))
            out.append(_pp(T, 'RK_EspinhoOmbro', 'Cone', (s_ * 0.27, 0.42, 0), (0, 0, s_ * -20), (0.05, 0.08, 0.05), esp))
        out.append(_pp(T, 'RK_FaixaBarriga', 'CaixaRedonda', (0, -0.01, 0.12), (0, 0, 0), (0.3, 0.12, 0.08), barr, 0.4))
        # cinto com bolsa
        out.append(_pp('raiz', 'RK_Cinto', 'CaixaRedonda', (0, 0.645, 0), (0, 0, 0), (0.46, 0.05, 0.31), 'rk_td_luva', 0.4))
        out.append(_pp('raiz', 'RK_Fivela', 'CaixaRedonda', (0, 0.645, 0.158), (0, 0, 0), (0.08, 0.06, 0.02), ac, 0.3))
        out.append(_pp('raiz', 'RK_Bolsa', 'CaixaRedonda', (-0.2, 0.6, 0.06), (0, 30, 0), (0.1, 0.1, 0.08), esc, 0.4))
        # joelheiras e botas com biqueira
        for lado in ('CanelaE', 'CanelaD'):
            g = m.get(lado)
            if not g: continue
            out.append(_pp(g, 'RK_Joelheira', 'CaixaRedonda', (0, 0.01, 0.08), (0, 0, 0), (0.15, 0.12, 0.06), ac if not magma else 'rk_tm_obsidiana', 0.45))
            out.append(_pp(g, 'RK_CanoBota', 'Cilindro', (0, -0.14, 0), (0, 0, 0), (0.19, 0.07, 0.19), 'rk_td_bota'))
            out.append(_pp(g, 'RK_Biqueira', 'CaixaRedonda', (0, -0.215, 0.15), (0, 0, 0), (0.2, 0.08, 0.1), ac if not magma else 'rk_tm_obsidiana', 0.45))
            for k in range(3):
                out.append(_pp(g, 'RK_Garra%d' % k, 'Cone', (-0.06 + k * 0.06, -0.235, 0.2), (90, 0, 0), (0.035, 0.05, 0.035), 'rk_td_dente'))
        for lado in ('AntebracoE', 'AntebracoD'):
            g = m.get(lado)
            if not g: continue
            out.append(_pp(g, 'RK_Punho', 'Cilindro', (0, -0.075, 0), (0, 0, 0), (0.16, 0.04, 0.16), ac))
            for k in range(3):
                out.append(_pp(g, 'RK_GarraMao%d' % k, 'Cone', (-0.04 + k * 0.04, -0.215, 0.05), (160, 0, 0), (0.025, 0.04, 0.025), 'rk_td_dente'))
        # cauda (presa à anca, a descer para trás)
        for k in range(6):
            t = k / 5.0
            r = 0.2 - t * 0.13
            out.append(_pp('raiz', 'RK_Cauda%d' % k, 'Esfera', (0, 0.6 - t * 0.38, -0.2 - t * 0.33), (0, 0, 0), (r, r, r * 1.4), cap))
            if k < 5:
                out.append(_pp('raiz', 'RK_CaudaEsp%d' % k, 'Cone', (0, 0.6 - t * 0.38 + r * 0.45, -0.2 - t * 0.33), (-35, 0, 0), (0.04, 0.08 - t * 0.03, 0.08), esp))
        if magma and not esp_:
            out.append(_pp('raiz', 'RK_CaudaLava', 'Esfera', (0, 0.22, -0.53), (0, 0, 0), (0.08, 0.08, 0.1), 'rk_tm_lava'))
            for k in range(4):   # fendas de lava no capuz
                out.append(_pp(C, 'RK_Fenda%d' % k, 'CaixaRedonda', (-0.25 + k * 0.17, 0.55 + (k % 2) * 0.12, -0.38 + (k % 2) * 0.05), (20, 0, 30 - k * 20), (0.12, 0.018, 0.03), 'rk_tm_lava', 0.3))
        return out
    return fn


RK_EXTRA = {
    8: ('trocar', _team_rk(False)),
    9: ('trocar', _team_rk(True)),
    10: ('juntar', _mourao_rk),
    11: ('trocar', juntar(_pulseira('E'), _jhonny_rk)),
    12: ('trocar', juntar(_relogio('D'), _santos_rk)),
    15: ('juntar', _mjc_rk),
    18: ('juntar', _vicente_rk),
    22: ('juntar', _cria_rk),
    29: ('juntar', _paula_rk),
}


# =================================================================== REMODEL NOTÁVEL DOS RESTANTES (mantém a essência)
novos['rk_itm'] = dict(cor='#ffffff', liso=0.4, metal=0, em=None, emi=0, tex='itm', rec=True)
novos['rk_branco_tecido'] = _g('#ffffff', '#d9dde6', 0.25)
novos['rk_vermelho'] = _g('#ff3a3a', '#a30d16', 0.35)
novos['rk_creme'] = _cor('#f2e3c4', 0.4)
novos['rk_metal_escuro'] = _g('#5a5f6b', '#1c1e24', 0.8, 0.7)
novos['rk_ferrugem'] = _cor('#7a4321', 0.2)
novos['rk_fio_cobre'] = _cor('#c8742e', 0.6, 0.6)
novos['rk_lava'] = _cor('#ff7a12', 0.6, 0, '#ff5a00', 2.4)
novos['rk_obsidiana'] = _g('#46404e', '#0b090d', 0.9)
novos['rk_azul_sel'] = _cor('#2d7ff9', 0.4, 0, '#2d7ff9', 0.6)
novos['rk_madeira'] = _cor('#d8b27a', 0.35)
novos['rk_verde_bandeira'] = _cor('#1f8a3b', 0.35)
novos['rk_molho'] = _g('#ff6a1e', '#b8320a', 0.75)
novos['rk_lama'] = _cor('#5b4126', 0.15)
novos['rk_fedor'] = _cor('#9adf3a', 0.3, 0, '#7acc22', 0.8)
novos['rk_remendo1'] = _cor('#6f8a3c', 0.25)
novos['rk_remendo2'] = _cor('#8a5a9c', 0.25)
novos['rk_refletor'] = _cor('#e9f3ff', 0.7, 0.3, '#bcd8ff', 0.5)
novos['rk_runa'] = _cor('#c77dff', 0.5, 0, '#b04bff', 2.0)
novos['rk_corrente_esc'] = _g('#6a6f7a', '#2a2c33', 0.8, 0.8)
novos['rk_azul_dragao_claro'] = _cor('#8fd8ff', 0.5)
novos['rk_pena_clara'] = _cor('#f6efe2', 0.3)
novos['rk_crosta'] = _g('#e8a04a', '#a85c1c', 0.35)
novos['rk_guardanapo_risca'] = _cor('#e23a3a', 0.3)
novos['rk_led_ciano'] = _cor('#5ff6ff', 0.6, 0, '#26e8ff', 2.2)
novos['rk_led_rosa'] = _cor('#ff7ad9', 0.6, 0, '#ff3fc2', 2.0)
novos['rk_patch_amarelo'] = _cor('#ffd23a', 0.4)
novos['rk_patch_azul'] = _cor('#1c4fd8', 0.4)
novos['rk_xadrez_preto'] = _cor('#141414', 0.4)
novos['rk_toalha'] = _g('#ffffff', '#cfd6e0', 0.15)
novos['rk_garrafa'] = _cor('#3ec6ff', 0.9, 0.1)
novos['rk_sakura'] = _cor('#ffb7d5', 0.45)
novos['rk_sakura_centro'] = _cor('#ff5c9a', 0.45)
novos['rk_couro_retro'] = _g('#8a5a34', '#3e2412', 0.5)


def _anel_corrente(g, nome, centro, raio, n, mat, eixo='y', tam=0.022):
    o = []
    for k in range(n):
        a = 2 * _rm.pi * k / n
        if eixo == 'y': p = (centro[0] + _rm.cos(a) * raio, centro[1], centro[2] + _rm.sin(a) * raio)
        else: p = (centro[0], centro[1] + _rm.sin(a) * raio, centro[2] + _rm.cos(a) * raio)
        o.append(_pp(g, '%s%d' % (nome, k), 'Esfera', p, (0, 0, 0), (tam, tam, tam), mat))
    return o


def _kuma_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Hachimaki', 'Cilindro', (0, 0.56, 0), (0, 0, 0), (0.86, 0.08, 0.77), 'rk_branco_tecido'))
    out.append(_pp(C, 'RK_HachimakiSol', 'Cilindro', (0, 0.56, 0.383), (90, 0, 0), (0.075, 0.01, 0.075), 'rk_vermelho'))
    out.append(_pp(C, 'RK_HachimakiNo', 'Esfera', (0, 0.56, -0.38), (0, 0, 0), (0.09, 0.08, 0.06), 'rk_branco_tecido'))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_HachimakiPonta', 'CaixaRedonda', (s_ * 0.05, 0.46, -0.4), (15, 0, s_ * 18), (0.06, 0.2, 0.02), 'rk_branco_tecido', 0.4))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Almofada', 'Esfera', (0, -0.15, 0.07), (0, 0, 0), (0.09, 0.08, 0.05), 'rk_auto_kuma_creme'))
        for k in range(3):
            out.append(_pp(g, 'RK_Garra%d' % k, 'Cone', (-0.045 + k * 0.045, -0.195, 0.05), (150, 0, 0), (0.03, 0.05, 0.03), 'rk_creme'))
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        for k in range(3):
            out.append(_pp(g, 'RK_GarraPe%d' % k, 'Cone', (-0.06 + k * 0.06, -0.24, 0.17), (90, 0, 0), (0.035, 0.05, 0.035), 'rk_creme'))
    for k in range(2):   # riscas douradas do cinto negro (5.º dan)
        for x in (0.02, 0.085):
            out.append(_pp('raiz', 'RK_Dan%d' % k, 'CaixaRedonda', (x, 0.51 + k * 0.03, 0.21), (0, 0, 0), (0.05, 0.012, 0.012), 'hd_ouro', 0.3))
    out.append(_pp(T, 'RK_EmblemaCostas', 'Quad', (0, 0.2, -0.185), (0, 180, 0), (0.2, 0.2, 1), 'rk_itm'))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_CosturaGi', 'Cubo', (s_ * 0.26, 0.15, 0), (0, 0, 0), (0.012, 0.42, 0.04), 'rk_auto_kuma_gi_sombra'))
    return out


def _animatronic_rk(laco, micro):
    def fn(gr, pa):
        m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
        for s_ in (-1, 1):   # laço de palco
            out.append(_pp(T, 'RK_Laco', 'Cone', (s_ * 0.06, 0.37, 0.15), (0, 0, s_ * 90), (0.08, 0.09, 0.04), laco))
            out.append(_pp(C, 'RK_Dobradica', 'Cilindro', (s_ * 0.3, 0.17, 0.17), (0, 0, 90), (0.06, 0.02, 0.06), 'rk_metal_escuro'))
            out.append(_pp(C, 'RK_ParafusoMax', 'Esfera', (s_ * 0.315, 0.17, 0.17), (0, 0, 0), (0.03, 0.03, 0.03), 'metal'))
        out.append(_pp(T, 'RK_LacoNo', 'Esfera', (0, 0.37, 0.16), (0, 0, 0), (0.05, 0.05, 0.04), laco))
        for k in range(3):   # costelas de metal no rasgão
            out.append(_pp(T, 'RK_Costela%d' % k, 'Cilindro', (-0.09, 0.2 + k * 0.03, 0.15), (0, 0, 90), (0.012, 0.06, 0.012), 'metal'))
        for k, (x, y) in enumerate(((0.12, 0.05), (-0.16, -0.02), (0.05, 0.3))):   # ferrugem
            out.append(_pp(T, 'RK_Ferrugem%d' % k, 'Esfera', (x, y, 0.15), (0, 0, 0), (0.07, 0.05, 0.015), 'rk_ferrugem'))
        for k in range(4):   # fios a sair da cabeça
            out.append(_pp(C, 'RK_FioCabeca%d' % k, 'Capsula', (0.2 + k * 0.015, 0.62 + k * 0.015, 0.02 - k * 0.02), (0, 0, -20 + k * 14), (0.014, 0.08, 0.014), 'rk_fio_cobre' if k % 2 else 'rk_auto_fio_vermelho'))
        g = m.get('AntebracoE')
        if g:   # microfone de palco
            out.append(_pp(g, 'RK_MicroCabo', 'Cilindro', (0, -0.17, 0.07), (70, 0, 0), (0.035, 0.08, 0.035), micro))
            out.append(_pp(g, 'RK_MicroGrelha', 'Esfera', (0, -0.14, 0.15), (0, 0, 0), (0.07, 0.07, 0.07), 'rk_metal_escuro'))
        return out
    return fn


def _dino_rk(mecha):
    def fn(gr, pa):
        m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
        for k in range(5):   # riscas da barriga
            y = -0.08 + k * 0.1
            w = 0.42 - abs(k - 2) * 0.06
            out.append(_pp(T, 'RK_RiscaBarriga%d' % k, 'CaixaRedonda', (0, y, 0.335 - abs(k - 2) * 0.03), (0, 0, 0), (w, 0.018, 0.05), 'rk_metal_escuro' if mecha else 'rk_auto_dino_barriga', 0.3))
        if not mecha:
            out += _fio(T, 'RK_FioOuro', 'hd_ouro', 13, 0.18, 0.47, 0.08, 0.22, zq=0.03, tam=0.03)
            out.append(_pp(T, 'RK_DentePendente', 'Cone', (0, 0.35, 0.27), (180, 0, 0), (0.06, 0.11, 0.04), 'rk_creme'))
            out.append(_pp(C, 'RK_EmblemaBone', 'Quad', (0, 0.64, 0.22), (-35, 0, 0), (0.16, 0.16, 1), 'emblema_dino'))
        else:
            for s_ in (-1, 1):   # escapes nas costas
                out.append(_pp(T, 'RK_Escape', 'Cilindro', (s_ * 0.16, 0.36, -0.28), (-20, 0, 0), (0.09, 0.14, 0.09), 'rk_metal_escuro'))
                out.append(_pp(T, 'RK_EscapeFogo', 'Esfera', (s_ * 0.16, 0.43, -0.31), (0, 0, 0), (0.06, 0.04, 0.06), 'rk_lava'))
        for lado in ('CanelaE', 'CanelaD'):
            g = m.get(lado)
            if not g: continue
            for k in range(3):
                out.append(_pp(g, 'RK_Unha%d' % k, 'Cone', (-0.08 + k * 0.08, -0.17, 0.29), (90, 0, 0), (0.04, 0.06, 0.04), 'rk_creme'))
        for lado in ('AntebracoE', 'AntebracoD'):
            g = m.get(lado)
            if g: out.append(_pp(g, 'RK_Munhequeira', 'Cilindro', (0, -0.02, 0), (0, 0, 0), (0.125, 0.04, 0.125), 'rk_auto_dino_amarelo' if not mecha else 'hd_prata'))
        return out
    return fn


def _magma_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_NucleoAnel', 'Cilindro', (0, 0.3, 0.3), (90, 0, 0), (0.2, 0.03, 0.2), 'rk_obsidiana'))
    out.append(_pp(T, 'RK_Nucleo', 'Esfera', (0, 0.3, 0.31), (0, 0, 0), (0.15, 0.15, 0.07), 'rk_lava'))
    for k in range(5):   # coroa de obsidiana entre os espinhos
        a = -0.24 + k * 0.12
        out.append(_pp(C, 'RK_Coroa%d' % k, 'Cone', (a, 0.56 - abs(a) * 0.25, 0.12), (10, 0, -a * 60), (0.06, 0.13, 0.06), 'rk_obsidiana'))
    for s_ in (-1, 1):
        for k in range(2):   # lava a escorrer dos ombros
            out.append(_pp(m.get('BracoE' if s_ < 0 else 'BracoD'), 'RK_Escorre%d' % k, 'Capsula', (s_ * (0.05 + k * 0.06), -0.06 - k * 0.04, 0.13), (0, 0, 0), (0.035, 0.08 + k * 0.03, 0.03), 'rk_lava'))
        out.append(_pp(C, 'RK_FendaTesta', 'Capsula', (s_ * 0.08, 0.5, 0.3), (0, 0, s_ * 30), (0.02, 0.05, 0.018), 'rk_lava'))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if not g: continue
        for k in range(3):
            out.append(_pp(g, 'RK_Nodulo%d' % k, 'Esfera', (-0.07 + k * 0.07, -0.205, 0.16), (0, 0, 0), (0.04, 0.03, 0.02), 'rk_lava'))
    return out


def _png_rk(gr, pa):
    """caixa de seleção de editor de imagem à volta do .PNG Guy: tracejado azul, 8 pegas e a pega de rodar"""
    out = []
    W, y0, y1 = 0.475, 0.005, 1.715
    n = 0
    for x0, ya, xb, yb in ((-W, y0, W, y0), (-W, y1, W, y1), (-W, y0, -W, y1), (W, y0, W, y1)):
        comp = max(abs(xb - x0), abs(yb - ya)); k = 0; t = 0.0
        while t < comp - 0.02:
            c = min(t + 0.035, comp - 0.02)
            if x0 == xb: out.append(_pp('raiz', 'RK_Traco%d' % n, 'Cubo', (x0, ya + c, 0), (0, 0, 0), (0.014, 0.06, 0.02), 'rk_azul_sel'))
            else: out.append(_pp('raiz', 'RK_Traco%d' % n, 'Cubo', (x0 + c, ya, 0), (0, 0, 0), (0.06, 0.014, 0.02), 'rk_azul_sel'))
            t += 0.1; n += 1
    for x in (-W, 0, W):
        for y in (y0, (y0 + y1) / 2, y1):
            if x == 0 and y == (y0 + y1) / 2: continue
            out.append(_pp('raiz', 'RK_Pega', 'Cubo', (x, y, 0), (0, 0, 0), (0.07, 0.07, 0.03), 'rk_branco_tecido'))
            out.append(_pp('raiz', 'RK_PegaBorda', 'Cubo', (x, y, 0), (0, 0, 0), (0.085, 0.085, 0.02), 'rk_azul_sel'))
    out.append(_pp('raiz', 'RK_HasteRodar', 'Cubo', (0, y1 + 0.07, 0), (0, 0, 0), (0.012, 0.14, 0.012), 'rk_azul_sel'))
    out.append(_pp('raiz', 'RK_PegaRodar', 'Esfera', (0, y1 + 0.16, 0), (0, 0, 0), (0.07, 0.07, 0.03), 'rk_branco_tecido'))
    return out


def _francesinha_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Palito', 'Cilindro', (0.22, 0.42, -0.08), (0, 0, -12), (0.022, 0.32, 0.022), 'rk_madeira'))
    out.append(_pp(C, 'RK_BandeiraV', 'CaixaRedonda', (0.27, 0.6, -0.08), (0, 0, -12), (0.06, 0.09, 0.012), 'rk_verde_bandeira', 0.2))
    out.append(_pp(C, 'RK_BandeiraR', 'CaixaRedonda', (0.345, 0.585, -0.08), (0, 0, -12), (0.09, 0.09, 0.012), 'rk_vermelho', 0.2))
    rnd = _rr.Random(16)
    for k in range(8):   # mais molho a escorrer
        a = k / 8.0 * 2 * _rm.pi
        x, z = _rm.cos(a) * 0.37, _rm.sin(a) * 0.28
        out.append(_pp(C, 'RK_Pingo%d' % k, 'Capsula', (x, 0.18 - rnd.uniform(0, 0.05), z), (0, 0, 0), (0.05, 0.08 + rnd.uniform(0, 0.05), 0.05), 'rk_molho'))
    for k in range(10):   # pimenta
        out.append(_pp(C, 'RK_Pimenta%d' % k, 'Esfera', (rnd.uniform(-0.3, 0.3), 0.31, rnd.uniform(-0.22, 0.22)), (0, 0, 0), (0.02, 0.01, 0.02), 'rk_xadrez_preto'))
    return out


def _joao_sujo_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Remendo1', 'CaixaRedonda', (-0.14, 0.05, 0.19), (0, 0, 8), (0.12, 0.11, 0.02), 'rk_remendo1', 0.3))
    out.append(_pp(T, 'RK_Remendo2', 'CaixaRedonda', (0.15, 0.27, 0.185), (0, 0, -10), (0.1, 0.09, 0.02), 'rk_remendo2', 0.3))
    for k in range(4):
        x, y = (-0.14, 0.05) if k < 2 else (0.15, 0.27)
        out.append(_pp(T, 'RK_Ponto%d' % k, 'Cubo', (x + (0.05 if k % 2 else -0.05), y, 0.2), (0, 0, 45), (0.03, 0.006, 0.006), 'rk_creme'))
    for k, (x, y) in enumerate(((0.05, -0.1), (-0.02, 0.3), (0.18, -0.02))):
        out.append(_pp(T, 'RK_Lama%d' % k, 'Esfera', (x, y, 0.185), (0, 0, 0), (0.09, 0.06, 0.02), 'rk_lama'))
    for s_ in (-1, 1):   # cheiro (verde) a subir dos ombros
        for k in range(3):
            out.append(_pp(T, 'RK_Fedor%d' % k, 'Capsula', (s_ * (0.2 + (k % 2) * 0.03), 0.42 + k * 0.07, -0.05), (0, 0, s_ * (20 if k % 2 else -20)), (0.025, 0.05, 0.025), 'rk_fedor'))
    out.append(_pp(T, 'RK_Espinha', 'Cilindro', (0.17, 0.0, 0.17), (0, 0, 30), (0.015, 0.14, 0.015), 'rk_creme'))
    for k in range(3):
        out.append(_pp(T, 'RK_EspinhaOsso%d' % k, 'Cilindro', (0.15 + k * 0.025, 0.0 + k * 0.035, 0.175), (0, 0, -60), (0.008, 0.06, 0.008), 'rk_creme'))
    return out


def _helder_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_GolaNeve', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.24, 0.07, 0.22), 'rk_auto_hd_ski_branco'))
    out += _fio(T, 'RK_FitaPasse', 'rk_patch_azul', 7, 0.05, 0.36, 0.1, 0.165, tam=0.018)
    out.append(_pp(T, 'RK_PasseSki', 'CaixaRedonda', (0, 0.24, 0.175), (0, 0, 0), (0.08, 0.06, 0.01), 'rk_branco_tecido', 0.3))
    out.append(_pp(T, 'RK_PasseFaixa', 'CaixaRedonda', (0, 0.255, 0.18), (0, 0, 0), (0.08, 0.016, 0.008), 'rk_patch_azul', 0.3))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_NeveOmbro', 'Esfera', (s_ * 0.2, 0.395, 0.0), (0, 0, 0), (0.1, 0.035, 0.12), 'rk_branco_tecido'))
    for lado in ('BracoE', 'BracoD', 'CanelaE', 'CanelaD'):
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_Refletor', 'Cilindro', (0, -0.08, 0), (0, 0, 0), (0.17 if 'Braco' in lado else 0.18, 0.025, 0.17 if 'Braco' in lado else 0.18), 'rk_refletor'))
    out += _estrela(T, 'RK_Floco', (-0.13, 0.3, 0.17), 0.06, 'rk_patch_azul', 0.01)
    return out


def _espectro_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for k in range(3):   # runas a brilhar no peitoral
        out.append(_pp(T, 'RK_Runa%d' % k, 'CaixaRedonda', (-0.1 + k * 0.1, 0.24 + (k % 2) * 0.04, 0.183), (0, 0, 45 * (k - 1)), (0.016, 0.1, 0.01), 'rk_runa', 0.2))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_FechoCapa', 'Esfera', (s_ * 0.2, 0.36, 0.1), (0, 0, 0), (0.07, 0.07, 0.05), 'rk_runa'))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if not g: continue
        out += _anel_corrente(g, 'RK_Grilheta', (0, -0.07, 0), 0.085, 10, 'rk_corrente_esc', tam=0.03)
        for k in range(4):   # corrente partida a pender
            out.append(_pp(g, 'RK_Elo%d' % k, 'Esfera', (0.07, -0.1 - k * 0.04, 0.03), (0, 0, 0), (0.03, 0.035, 0.02), 'rk_corrente_esc'))
    return out


def _mentelisa_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for sx in (-1, 1):
        for y in (0.62, -0.32):
            out.append(_pp(T, 'RK_Canto', 'Esfera', (sx * 0.41, y, -0.19), (0, 0, 0), (0.12, 0.12, 0.06), 'hd_ouro'))
            out.append(_pp(T, 'RK_Folha', 'Cone', (sx * 0.41, y + (0.08 if y > 0 else -0.08), -0.19), (0, 0, 0 if y > 0 else 180), (0.06, 0.08, 0.03), 'hd_ouro'))
    out.append(_pp(T, 'RK_Placa', 'CaixaRedonda', (0, -0.41, -0.19), (0, 0, 0), (0.22, 0.07, 0.02), 'hd_ouro', 0.3))
    out.append(_pp(T, 'RK_PlacaTexto', 'CaixaRedonda', (0, -0.41, -0.178), (0, 0, 0), (0.16, 0.012, 0.005), 'rk_xadrez_preto', 0.3))
    out.append(_pp(T, 'RK_PlacaSuporte', 'Cubo', (0, -0.365, -0.2), (0, 0, 0), (0.03, 0.04, 0.02), 'hd_ouro'))
    return out


def _dragao_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for s_ in (-1, 1):   # bigodes de dragão oriental
        for k in range(4):
            out.append(_pp(C, 'RK_Bigode%d' % k, 'Capsula', (s_ * (0.2 + k * 0.08), 0.26 - k * 0.045, 0.36 - k * 0.04), (0, 0, s_ * (70 - k * 12)), (0.022, 0.05, 0.022), 'rk_azul_dragao_claro'))
        out.append(_pp(C, 'RK_AnelChifre', 'Cilindro', (s_ * 0.2, 0.66, 0.0), (0, 0, s_ * -20), (0.13, 0.025, 0.13), 'hd_ouro'))
    for k in range(5):   # crista nas costas
        out.append(_pp(T, 'RK_Crista%d' % k, 'Cone', (0, 0.4 - k * 0.11, -0.2 - (k % 2) * 0.0), (-30, 0, 0), (0.05, 0.1, 0.1), 'rk_azul_dragao_claro'))
    return out


def _gaviao_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for s_ in (-1, 1):   # asas de piloto (crachá) no peito
        out.append(_pp(T, 'RK_Asa', 'CaixaRedonda', (-0.12 + s_ * 0.045, 0.3, 0.215), (0, 0, s_ * -12), (0.08, 0.022, 0.012), 'hd_ouro', 0.3))
        out.append(_pp(T, 'RK_Platina', 'CaixaRedonda', (s_ * 0.22, 0.385, 0.0), (0, 0, 0), (0.13, 0.025, 0.12), 'rk_auto_gv_blusao_esc', 0.4))
        out.append(_pp(T, 'RK_BotaoPlatina', 'Esfera', (s_ * 0.2, 0.4, 0.04), (0, 0, 0), (0.025, 0.02, 0.025), 'hd_ouro'))
    out.append(_pp(T, 'RK_AsaCentro', 'Esfera', (-0.12, 0.3, 0.22), (0, 0, 0), (0.035, 0.035, 0.015), 'hd_ouro'))
    out.append(_pp('raiz', 'RK_Cinto', 'CaixaRedonda', (0, 0.66, 0), (0, 0, 0), (0.46, 0.05, 0.34), 'rk_couro_retro', 0.4))
    out.append(_pp('raiz', 'RK_Fivela', 'CaixaRedonda', (0, 0.66, 0.17), (0, 0, 0), (0.07, 0.05, 0.02), 'hd_ouro', 0.3))
    for k in range(3):   # tufo de penas no topo
        out.append(_pp(C, 'RK_Tufo%d' % k, 'Cone', (-0.06 + k * 0.06, 0.66, -0.05 - k * 0.02), (-20, 0, (k - 1) * -20), (0.05, 0.14, 0.03), 'rk_auto_gv_castanho'))
    return out


def _coxinha_rk(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); T = m.get('T'); out = []
    rnd = _rr.Random(28)
    for k in range(34):   # pão ralado na crosta
        u = rnd.uniform(0, 2 * _rm.pi); y = rnd.uniform(-0.4, 0.2)
        r = 0.34 * (1 - max(0.0, (y + 0.05)) * 1.1) if y > -0.05 else 0.345 * _rm.sqrt(max(0.05, 1 - ((y + 0.16) / 0.37) ** 2))
        if _rm.sin(u) > 0.55 and -0.3 < y < 0.1: continue   # deixa a cara limpa
        out.append(_pp(C, 'RK_Ralado%d' % k, 'Esfera', (_rm.cos(u) * r, y, _rm.sin(u) * r), (0, 0, 0), (0.035, 0.03, 0.035), 'rk_crosta'))
    for k in range(6):   # riscas do guardanapo
        a = k / 6.0 * 2 * _rm.pi
        out.append(_pp(T, 'RK_RiscaGuard%d' % k, 'CaixaRedonda', (_rm.cos(a) * 0.3, -0.27, _rm.sin(a) * 0.27), (0, -_rm.degrees(a), 0), (0.02, 0.2, 0.03), 'rk_guardanapo_risca', 0.2))
    return out


def _mei_rk(sakura):
    def fn(gr, pa):
        m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
        led = 'rk_led_rosa' if sakura else 'rk_led_ciano'
        for s_ in (-1, 1):
            out.append(_pp(C, 'RK_AneisAusc', 'Cilindro', (s_ * 0.395, 0.36, 0), (0, 0, 90), (0.16, 0.015, 0.16), led))
            for k in range(3):   # anéis de luz nas tranças
                out.append(_pp(C, 'RK_AnelRabo%d' % k, 'CaixaRedonda', (s_ * 0.52, 0.32 - k * 0.15, -0.12), (0, 0, s_ * -8), (0.07, 0.018, 0.1), led, 0.3))
            if sakura:
                for k in range(5):
                    a = _rm.radians(k * 72)
                    out.append(_pp(C, 'RK_Petala%d' % k, 'Esfera', (s_ * 0.3 + _rm.sin(a) * 0.035, 0.6 + _rm.cos(a) * 0.035, 0.18), (0, 0, -k * 72), (0.04, 0.055, 0.015), 'rk_sakura'))
                out.append(_pp(C, 'RK_FlorCentro', 'Esfera', (s_ * 0.3, 0.6, 0.19), (0, 0, 0), (0.025, 0.025, 0.015), 'rk_sakura_centro'))
        if not sakura:   # gancho em forma de nota musical
            out.append(_pp(C, 'RK_NotaCabeca', 'Esfera', (0.28, 0.6, 0.2), (0, 0, -20), (0.06, 0.045, 0.02), led))
            out.append(_pp(C, 'RK_NotaHaste', 'Cubo', (0.305, 0.66, 0.2), (0, 0, 0), (0.012, 0.11, 0.012), led))
            out.append(_pp(C, 'RK_NotaBandeira', 'CaixaRedonda', (0.33, 0.7, 0.2), (0, 0, -30), (0.05, 0.02, 0.012), led, 0.3))
        out.append(_pp(T, 'RK_LedGola', 'CaixaRedonda', (0, 0.36, 0.11), (0, 0, 0), (0.25, 0.012, 0.03), led, 0.3))
        return out
    return fn


def _rui_rk(retro):
    def fn(gr, pa):
        m = _gt(gr); T = m.get('T'); out = []
        out.append(_pp(T, 'RK_Patch1', 'CaixaRedonda', (-0.12, 0.3, 0.165), (0, 0, 0), (0.1, 0.045, 0.01), 'rk_patch_amarelo', 0.3))
        out.append(_pp(T, 'RK_Patch2', 'CaixaRedonda', (0.12, 0.3, 0.165), (0, 0, 0), (0.1, 0.045, 0.01), 'rk_patch_azul', 0.3))
        out.append(_pp(T, 'RK_Patch3', 'CaixaRedonda', (0.12, 0.05, 0.165), (0, 0, 0), (0.12, 0.035, 0.01), 'rk_branco_tecido', 0.3))
        out.append(_pp(T, 'RK_GolaVelcro', 'Cilindro', (0, 0.39, 0), (0, 0, 0), (0.22, 0.05, 0.2), 'rk_auto_rt_fato_esc' if not retro else 'rk_couro_retro'))
        for lado in ('BracoE', 'BracoD'):
            g = m.get(lado)
            if not g: continue
            for k in range(6):   # xadrez da bandeira na manga
                ang = k * 60
                out.append(_pp(g, 'RK_Xadrez%d' % k, 'Cubo', (_rm.sin(_rm.radians(ang)) * 0.075, -0.06 + (k % 2) * 0.03, _rm.cos(_rm.radians(ang)) * 0.075), (0, ang, 0), (0.04, 0.03, 0.012), 'rk_xadrez_preto'))
        for lado in ('AntebracoE', 'AntebracoD'):
            g = m.get(lado)
            if g: out.append(_pp(g, 'RK_Nos', 'CaixaRedonda', (0, -0.17, 0.07), (0, 0, 0), (0.1, 0.035, 0.03), 'rk_xadrez_preto', 0.4))
        for lado in ('CanelaE', 'CanelaD'):
            g = m.get(lado)
            if g: out.append(_pp(g, 'RK_CorreiaBota', 'Cilindro', (0, -0.14, 0.01), (0, 0, 0), (0.2, 0.025, 0.2), 'rk_patch_amarelo' if not retro else 'rk_couro_retro'))
        return out
    return fn


def _mecha_paulo_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Propulsor', 'Cilindro', (s_ * 0.14, 0.22, -0.2), (-10, 0, 0), (0.12, 0.22, 0.12), 'rk_metal_escuro'))
        out.append(_pp(T, 'RK_Chama', 'Cone', (s_ * 0.14, 0.06, -0.225), (180, 0, 0), (0.08, 0.12, 0.08), 'rk_led_ciano'))
        for k in range(3):
            out.append(_pp(T, 'RK_Rebite%d' % k, 'Esfera', (s_ * 0.2, 0.05 + k * 0.12, 0.155), (0, 0, 0), (0.025, 0.025, 0.015), 'hd_prata'))
    return out


def _santos_gym_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_ToalhaVolta', 'Cilindro', (0, 0.39, -0.01), (8, 0, 0), (0.34, 0.07, 0.32), 'rk_toalha'))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_ToalhaPonta', 'CaixaRedonda', (s_ * 0.11, 0.24, 0.17), (6, 0, s_ * -6), (0.1, 0.28, 0.035), 'rk_toalha', 0.5))
        out.append(_pp(T, 'RK_ToalhaRisca', 'CaixaRedonda', (s_ * 0.118, 0.13, 0.172), (6, 0, s_ * -6), (0.104, 0.02, 0.037), 'hd_faixa_verm', 0.3))
    out.append(_pp('raiz', 'RK_Garrafa', 'Cilindro', (0.24, 0.6, 0.0), (0, 0, 0), (0.08, 0.1, 0.08), 'rk_garrafa'))
    out.append(_pp('raiz', 'RK_GarrafaTampa', 'Cilindro', (0.24, 0.72, 0.0), (0, 0, 0), (0.05, 0.03, 0.05), 'rk_xadrez_preto'))
    return out


def _guna_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for k in range(10):   # bolsa de cintura a tiracolo
        t = k / 9.0
        out.append(_pp(T, 'RK_Tiracolo%d' % k, 'Esfera', (-0.2 + t * 0.4, 0.36 - t * 0.38, 0.165 + _rm.sin(t * _rm.pi) * 0.02), (0, 0, 0), (0.035, 0.035, 0.015), 'rk_xadrez_preto'))
    out.append(_pp(T, 'RK_Pochete', 'CaixaRedonda', (0.04, 0.14, 0.2), (0, 0, -40), (0.2, 0.1, 0.07), 'rk_xadrez_preto', 0.5))
    out.append(_pp(T, 'RK_PocheteFecho', 'Cubo', (0.04, 0.155, 0.235), (0, 0, -40), (0.16, 0.008, 0.01), 'hd_prata'))
    return out


def _joao_limpo_rk(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Toalha', 'CaixaRedonda', (0.17, 0.36, 0.0), (0, 0, -20), (0.16, 0.06, 0.36), 'rk_toalha', 0.5))
    for k in range(4):   # brilhos de limpeza (encostados à túnica)
        out += _estrela(T, 'RK_Brilho%d_' % k, ((-0.15, 0.1, 0.15, -0.05)[k], (0.3, 0.05, 0.15, -0.05)[k], 0.17), 0.05, 'rk_refletor', 0.008)
    return out


def _rui_retro_extra(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    for s_ in (-1, 1):   # óculos de aviador antigos na testa
        out.append(_pp(C, 'RK_LenteRetro', 'Cilindro', (s_ * 0.12, 0.6, 0.27), (60, 0, 0), (0.13, 0.04, 0.13), 'rk_couro_retro'))
        out.append(_pp(C, 'RK_VidroRetro', 'Cilindro', (s_ * 0.12, 0.61, 0.29), (60, 0, 0), (0.1, 0.02, 0.1), 'rk_garrafa'))
    return out


RK_EXTRA.update({
    1: ('juntar', _kuma_rk),
    2: ('juntar', _mecha_paulo_rk),
    3: ('juntar', _animatronic_rk('rk_vermelho', 'rk_metal_escuro')),
    4: ('juntar', _animatronic_rk('rk_xadrez_preto', 'hd_ouro')),
    5: ('juntar', _dino_rk(False)),
    6: ('juntar', _dino_rk(True)),
    13: ('juntar', _magma_rk),
    14: ('juntar', _png_rk),
    16: ('juntar', _francesinha_rk),
    17: ('juntar', _joao_sujo_rk),
    19: ('juntar', _santos_gym_rk),
    20: ('juntar', _helder_rk),
    21: ('juntar', _espectro_rk),
    23: ('juntar', _guna_rk),
    24: ('juntar', _joao_limpo_rk),
    25: ('juntar', _mentelisa_rk),
    26: ('juntar', _dragao_rk),
    27: ('juntar', _gaviao_rk),
    28: ('juntar', _coxinha_rk),
    30: ('juntar', _mei_rk(False)),
    31: ('juntar', _rui_rk(False)),
    32: ('juntar', _mei_rk(True)),
    33: ('juntar', _rui_rk(True)),
})


# =================================================================== PERSONAGENS NOVAS (18/12): 5 base + 2 skins
# ids novos (o jogo só os usa quando entrarem nas listas do ITMElenco / ITMClasses / ITMPoderes)
novos['rk_te_capuz'] = _g('#4b2a7a', '#170a2c', 0.4)
novos['rk_te_escuro'] = _g('#24182f', '#0a060e', 0.4)
novos['rk_te_runa'] = _cor('#c77dff', 0.5, 0, '#b04bff', 2.0)
novos['rk_te_chifre'] = _g('#2b2233', '#050307', 0.85)
novos['rk_te_pele'] = _cor('#c9a48c', 0.4)
novos['rk_te_emblema'] = dict(cor='#ffffff', liso=0.4, metal=0, em=None, emi=0, tex='emblema_espectro', rec=True)
novos['rk_amarelo_pele'] = _cor('#f5c816', 0.35)
novos['rk_preto_liso'] = _g('#2b2b2f', '#08080a', 0.45)
novos['rk_lente_azul'] = _g('#3a7fd0', '#0a1e44', 0.95, 0.2)
novos['rk_tee_branca'] = _g('#ffffff', '#d8dbe2', 0.3)
novos['rk_calcao_preto'] = _g('#2a2a2e', '#0b0b0d', 0.3)
novos['rk_meia_branca'] = _cor('#f4f4f4', 0.3)
novos['rk_tenis_preto'] = _g('#34343a', '#0c0c0e', 0.5)
novos['rk_cabelo_castanho'] = _g('#7a4a2a', '#2e1709', 0.45)
novos['rk_perola'] = _cor('#f7f2e8', 0.9, 0.1)
novos['rk_pendente_verm'] = _cor('#c0123a', 0.7, 0.2)
novos['rk_au_pele'] = _cor('#c99472', 0.4)
novos['rk_au_cabelo'] = _g('#2d2a33', '#050507', 0.8)
novos['rk_au_camisa'] = _g('#ffffff', '#e8e1d4', 0.35)
novos['rk_au_calca'] = _g('#efe6d2', '#b9ab8e', 0.3)
novos['rk_au_sapato'] = _g('#6b3e1f', '#26130a', 0.75)
novos['rk_aura'] = _cor('#ffd75a', 0.6, 0, '#ffc21a', 2.4)
novos['rk_aura_branca'] = _cor('#fff6d8', 0.6, 0, '#fff0b0', 1.6)
novos['rk_fm_pele'] = _cor('#f0c6aa', 0.4)
novos['rk_fm_cabelo'] = _g('#6a4630', '#24150b', 0.45)
novos['rk_fm_camisola'] = _g('#2e2e34', '#0c0c0f', 0.25)
novos['rk_fm_calca'] = _g('#3a3d48', '#15161c', 0.3)
novos['rk_fm_aro'] = _cor('#1a1a1e', 0.6, 0.4)
novos['rk_moeda'] = _cor('#f3c84a', 0.85, 0.9)
novos['rk_yu_pele'] = _cor('#ffe1cf', 0.4)
novos['rk_yu_cabelo'] = _g('#ffe19a', '#d99a3e', 0.55)
novos['rk_yu_blazer'] = _g('#3b4a7a', '#151d3a', 0.35)
novos['rk_yu_camisa'] = _cor('#ffffff', 0.35)
novos['rk_yu_saia'] = _g('#2f6f78', '#123338', 0.35)
novos['rk_yu_xadrez'] = _cor('#d9e8ea', 0.3)
novos['rk_yu_laco'] = _g('#57b6ff', '#1d6fd1', 0.55)
novos['rk_yu_iris'] = _g('#7fd3ff', '#1b5fd6', 0.9)
novos['rk_yu_rubor'] = _cor('#ffb3b8', 0.2)
novos['rk_yu_sapato'] = _g('#7a4528', '#2e160a', 0.7)
novos['rk_gala_preto'] = _g('#2a2a30', '#060607', 0.55)
novos['rk_gala_cetim'] = _g('#3a3a42', '#0a0a0c', 0.9)
novos['rk_gala_camisa'] = _g('#ffffff', '#e3e6ec', 0.4)
novos['rk_gala_sapato'] = _g('#3a3a40', '#020203', 0.95)

RK_NOVOS.update({34: ('ODoutor', 'O Doutor'), 35: ('PrepucioLopez', 'Prepúcio Lopez'), 36: ('AurelioSupremo', 'Aurélio Supremo'),
                 37: ('FranciscoMoedas', 'Francisco Moedas'), 38: ('YumiHoshino', 'Yumi Hoshino'),
                 39: ('PauloGala', 'Paulo de Gala'), 40: ('TeamEspectroGuy', 'Team Espectro Guy')})
for _c in (34, 35, 36, 37, 38, 40): RK_BASE_DE[_c] = 18
RK_BASE_DE[39] = 0


def _humano(pele, tee, calca, sapato, sola='rk_preto_liso', cabelo='rk_preto_liso', mangas_longas=None):
    """trocas de cor no corpo do Vicente para fazer uma personagem nova"""
    braco = mangas_longas or pele
    return [(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', tee), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', braco), (r'.*', 'vi_pele', pele),
            (r'.*', 'vi_calca', calca), (r'^Sapato', 'branco', sapato), (r'^Sola', '.*', sola), (r'.*', 'vi_cinto', 'rk_preto_liso'),
            (r'.*', 'vi_cabelo', cabelo), (r'^Fivela', '.*', 'hd_prata')]


def _oculos_redondos(C, lente, aro, y=0.38, z=0.33, r=0.17):
    o = []
    for s_ in (-1, 1):
        o.append(_pp(C, 'RK_AroOculos', 'Cilindro', (s_ * 0.13, y, z - 0.005), (90, 0, 0), (r + 0.03, 0.02, r + 0.03), aro))
        o.append(_pp(C, 'RK_LenteOculos', 'Cilindro', (s_ * 0.13, y, z + 0.004), (90, 0, 0), (r, 0.02, r), lente))
        o.append(_pp(C, 'RK_HasteOculos', 'CaixaRedonda', (s_ * 0.3, y + 0.01, z - 0.17), (0, s_ * 70, 0), (0.3, 0.02, 0.02), aro, 0.3))
    o.append(_pp(C, 'RK_PonteOculos', 'CaixaRedonda', (0, y + 0.01, z + 0.005), (0, 0, 0), (0.06, 0.02, 0.02), aro, 0.3))
    return o


def _pernas_calcao(m, pele, meia, out):
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Meia', 'Cilindro', (0, -0.125, 0), (0, 0, 0), (0.165, 0.07, 0.165), meia))


# ---- 34 O DOUTOR (personagem que o Augusto criou): pele amarela, nariz comprido, óculos redondos azuis, cabelo raso em bloco
RK_RECOR[34] = [(r'^Canela[ED]$', 'vi_calca', 'rk_amarelo_pele')] + _humano('rk_amarelo_pele', 'rk_tee_branca', 'rk_calcao_preto', 'rk_tenis_preto')
RK_REMOVER[34] = r'^(Buzz\w*|Sorriso|Dentes|Cinto|Fivela|Sobrancelha[ED])$'
RK_AJUSTAR[34] = [(r'^TroncoRoupa$', dict(esc=(1.12, 1.06, 1.15), pos=(0, -0.02, 0))), (r'^Manga[ED]$', dict(esc=(1.2, 1.3, 1.2)))]


def _doutor_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Bloco', 'CaixaRedonda', (0, 0.6, -0.05), (0, 0, 0), (0.7, 0.24, 0.62), 'rk_preto_liso', 0.25))
    out.append(_pp(C, 'RK_Nuca', 'Esfera', (0, 0.44, -0.1), (0, 0, 0), (0.76, 0.6, 0.62), 'rk_preto_liso'))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_Patilha', 'CaixaRedonda', (s_ * 0.355, 0.42, -0.02), (0, 0, 0), (0.05, 0.2, 0.14), 'rk_preto_liso', 0.4))
    out.append(_pp(C, 'RK_Nariz', 'Cone', (0, 0.31, 0.41), (82, 0, 0), (0.15, 0.24, 0.13), 'rk_amarelo_pele'))
    out.append(_pp(C, 'RK_Papo', 'Esfera', (0, 0.12, 0.05), (0, 0, 0), (0.62, 0.28, 0.52), 'rk_amarelo_pele'))
    out.append(_pp(C, 'RK_Boca', 'CaixaRedonda', (0, 0.2, 0.322), (0, 0, 0), (0.12, 0.012, 0.02), 'boca', 0.3))
    out += _oculos_redondos(C, 'rk_lente_azul', 'rk_preto_liso')
    out += _fio(T, 'RK_Corrente', 'hd_prata', 15, 0.17, 0.39, 0.1, 0.165, tam=0.03)
    out.append(_pp(T, 'RK_Pendente', 'CaixaRedonda', (0, 0.22, 0.19), (0, 0, 0), (0.05, 0.07, 0.012), 'rk_preto_liso', 0.2))
    out.append(_pp(T, 'RK_PendenteRisca', 'CaixaRedonda', (0, 0.22, 0.197), (0, 0, 0), (0.05, 0.012, 0.006), 'rk_pendente_verm', 0.2))
    _pernas_calcao(m, 'rk_amarelo_pele', 'rk_meia_branca', out)
    out += _risca_tenis(m)
    return out


def _risca_tenis(m, mat='rk_meia_branca'):
    out = []
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        for s_ in (-1, 1):   # risca lateral (genérica, sem logótipo)
            out.append(_pp(g, 'RK_RiscaTenis', 'CaixaRedonda', (s_ * 0.102, -0.2, 0.06), (0, 0, s_ * 12), (0.012, 0.035, 0.16), mat, 0.4))
    return out


# ---- 35 PREPÚCIO LOPEZ (meme): cabelo comprido castanho com franja direita, colar de pérolas com pendente vermelho
RK_RECOR[35] = list(RK_RECOR[34])
RK_REMOVER[35] = r'^(Buzz\w*|Dentes|Cinto|Fivela)$'


def _prepucio_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Cabelo', 'Esfera', (0, 0.46, -0.06), (0, 0, 0), (0.8, 0.66, 0.74), 'rk_cabelo_castanho'))
    out.append(_pp(C, 'RK_TopoPlano', 'CaixaRedonda', (0, 0.7, -0.04), (0, 0, 0), (0.62, 0.12, 0.58), 'rk_cabelo_castanho', 0.3))
    for k in range(7):   # franja direita até às sobrancelhas
        x = -0.27 + k * 0.09
        out.append(_pp(C, 'RK_Franja%d' % k, 'CaixaRedonda', (x, 0.56, 0.27 - abs(x) * 0.35), (8, x * 50, 0), (0.1, 0.16, 0.07), 'rk_cabelo_castanho', 0.4))
    for s_ in (-1, 1):   # lados compridos até ao queixo
        out.append(_pp(C, 'RK_Lado', 'CaixaRedonda', (s_ * 0.37, 0.28, -0.04), (0, 0, s_ * 4), (0.1, 0.4, 0.42), 'rk_cabelo_castanho', 0.45))
    out.append(_pp(C, 'RK_Nuca', 'CaixaRedonda', (0, 0.22, -0.28), (12, 0, 0), (0.6, 0.36, 0.14), 'rk_cabelo_castanho', 0.45))
    out += _fio(T, 'RK_Perola', 'rk_perola', 17, 0.15, 0.39, 0.13, 0.165, tam=0.028, achatar=1)
    out.append(_pp(T, 'RK_PendenteV', 'CaixaRedonda', (0.0, 0.2, 0.19), (0, 0, 0), (0.022, 0.08, 0.014), 'rk_pendente_verm', 0.3))
    out.append(_pp(T, 'RK_PendenteH', 'CaixaRedonda', (0.0, 0.215, 0.19), (0, 0, 0), (0.06, 0.02, 0.014), 'rk_pendente_verm', 0.3))
    out.append(_pp(T, 'RK_Tatuagem', 'CaixaRedonda', (-0.05, 0.39, 0.06), (0, -20, 70), (0.05, 0.008, 0.01), 'rk_preto_liso', 0.3))
    _pernas_calcao(m, 'rk_amarelo_pele', 'rk_meia_branca', out)
    out += _risca_tenis(m)
    return out


# ---- 36 AURÉLIO SUPREMO (o farmador de aura): camisa branca aberta, calças largas creme, mocassins, cabelo penteado e aura dourada
RK_RECOR[36] = _humano('rk_au_pele', 'rk_au_camisa', 'rk_au_calca', 'rk_au_sapato', 'rk_preto_liso', 'rk_au_cabelo', mangas_longas='rk_au_camisa') + [(r'^Mao', 'vi_pele', 'rk_au_pele')]
RK_REMOVER[36] = r'^(Buzz\w*|Dentes)$'
RK_AJUSTAR[36] = [(r'^Perna[ED]$', dict(esc=(1.3, 1, 1.3))), (r'^Canela[ED]$', dict(esc=(1.4, 1, 1.4)))]


def _aurelio_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Cabelo', 'Esfera', (0, 0.45, -0.07), (0, 0, 0), (0.78, 0.62, 0.7), 'rk_au_cabelo'))
    for k in range(5):   # onda penteada para trás
        out.append(_pp(C, 'RK_Onda%d' % k, 'CaixaRedonda', (-0.16 + k * 0.08, 0.66 - abs(k - 2) * 0.015, 0.14 - abs(k - 2) * 0.02), (-35, 0, (k - 2) * -6), (0.11, 0.07, 0.24), 'rk_au_cabelo', 0.55))
    out.append(_pp(C, 'RK_Madeixa', 'Capsula', (0.12, 0.52, 0.29), (0, 0, 30), (0.03, 0.07, 0.03), 'rk_au_cabelo'))
    for s_ in (-1, 1):   # olhar "confiante": pálpebras a meio
        out.append(_pp(C, 'RK_Palpebra', 'Esfera', (s_ * 0.125, 0.395, 0.31), (0, s_ * 19, 0), (0.115, 0.085, 0.065), 'rk_au_pele'))
    out.append(_pp(C, 'RK_Sorrisinho', 'CaixaRedonda', (0.03, 0.21, 0.31), (0, 0, 8), (0.09, 0.012, 0.02), 'boca', 0.3))
    for s_ in (-1, 1):   # gola aberta e decote
        out.append(_pp(T, 'RK_Gola', 'CaixaRedonda', (s_ * 0.09, 0.36, 0.13), (-25, 0, s_ * -35), (0.12, 0.1, 0.03), 'rk_au_camisa', 0.4))
    out.append(_pp(T, 'RK_Decote', 'Esfera', (0, 0.33, 0.135), (0, 0, 0), (0.14, 0.12, 0.04), 'rk_au_pele'))
    out += _fio(T, 'RK_FioOuro', 'hd_ouro', 11, 0.075, 0.385, 0.08, 0.15, tam=0.02)
    out.append(_pp('raiz', 'RK_CintoAu', 'CaixaRedonda', (0, 0.645, 0), (0, 0, 0), (0.45, 0.045, 0.31), 'rk_au_sapato', 0.4))
    out.append(_pp('raiz', 'RK_FivelaAu', 'CaixaRedonda', (0, 0.645, 0.158), (0, 0, 0), (0.07, 0.04, 0.015), 'hd_ouro', 0.3))
    # AURA: chamas douradas arredondadas atrás das costas e dos ombros
    for k, (x, y, rz, sy) in enumerate(((0, 0.5, 0, 0.42), (-0.17, 0.42, 22, 0.36), (0.17, 0.42, -22, 0.36), (-0.27, 0.22, 38, 0.3), (0.27, 0.22, -38, 0.3),
                                         (-0.1, 0.62, 10, 0.3), (0.1, 0.62, -10, 0.3))):
        out.append(_pp(T, 'RK_Aura%d' % k, 'Capsula', (x, y, -0.19), (0, 0, rz), (0.13, sy, 0.06), 'rk_aura'))
    for lado in ('CanelaE', 'CanelaD'):   # anel de aura nos pés
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_AuraPe', 'Cilindro', (0, -0.25, 0.03), (0, 0, 0), (0.36, 0.012, 0.42), 'rk_aura'))
    return out


# ---- 37 FRANCISCO MOEDAS (da foto): cabelo castanho despenteado, óculos retangulares finos, camisola preta, relógio, moeda de ouro
RK_RECOR[37] = _humano('rk_fm_pele', 'rk_fm_camisola', 'rk_fm_calca', 'rk_tee_branca', 'rk_preto_liso', 'rk_fm_cabelo', mangas_longas='rk_fm_camisola') + [(r'^Mao', 'vi_pele', 'rk_fm_pele')]
RK_REMOVER[37] = r'^(Buzz\w*|Cinto|Fivela)$'


def _francisco_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Cabelo', 'Esfera', (0, 0.45, -0.06), (0, 0, 0), (0.78, 0.62, 0.72), 'rk_fm_cabelo'))
    rnd = _rr.Random(37)
    for k in range(26):   # cabelo ondulado e despenteado por cima
        u = rnd.uniform(0, 2 * _rm.pi); dy = rnd.uniform(0.45, 0.95); rr_ = _rm.sqrt(1 - dy * dy)
        dx, dz = rr_ * _rm.cos(u), rr_ * _rm.sin(u)
        if dz > 0.75: continue
        out.append(_pp(C, 'RK_Mecha%d' % k, 'CaixaRedonda', (dx * 0.37, 0.45 + dy * 0.29, -0.06 + dz * 0.34), (rnd.uniform(-40, 40), rnd.uniform(0, 180), rnd.uniform(-40, 40)), (0.15, 0.07, 0.11), 'rk_fm_cabelo', 0.7))
    for k in range(4):   # franja a cair para a testa
        out.append(_pp(C, 'RK_Franja%d' % k, 'CaixaRedonda', (-0.15 + k * 0.1, 0.6 - (k % 2) * 0.03, 0.24), (50, 0, (k - 1.5) * 15), (0.12, 0.05, 0.15), 'rk_fm_cabelo', 0.6))
    for s_ in (-1, 1):   # óculos retangulares de aro fino
        for nome, pos, esc in (('Cima', (s_ * 0.125, 0.43, 0.31), (0.19, 0.016, 0.018)), ('Baixo', (s_ * 0.125, 0.3, 0.31), (0.19, 0.016, 0.018)),
                               ('Fora', (s_ * 0.22, 0.365, 0.29), (0.016, 0.14, 0.018)), ('Dentro', (s_ * 0.03, 0.365, 0.33), (0.016, 0.14, 0.018))):
            out.append(_pp(C, 'RK_Aro' + nome, 'CaixaRedonda', pos, (0, s_ * 18, 0), esc, 'rk_fm_aro', 0.2))
        out.append(_pp(C, 'RK_Haste', 'CaixaRedonda', (s_ * 0.27, 0.4, 0.12), (0, s_ * 75, 0), (0.3, 0.016, 0.016), 'rk_fm_aro', 0.2))
    out.append(_pp(C, 'RK_Bigodinho', 'CaixaRedonda', (0, 0.27, 0.318), (14, 0, 0), (0.12, 0.014, 0.01), 'rk_fm_cabelo', 0.3))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_Punho', 'Cilindro', (0, -0.085, 0), (0, 0, 0), (0.145, 0.03, 0.145), 'rk_fm_camisola'))
    g = m.get('AntebracoD')
    if g:
        out.append(_pp(g, 'RK_Relogio', 'Cilindro', (0, -0.06, 0), (0, 0, 0), (0.15, 0.03, 0.15), 'hd_prata'))
        out.append(_pp(g, 'RK_Mostrador', 'Cilindro', (0, -0.06, 0.075), (90, 0, 0), (0.06, 0.01, 0.06), 'rk_preto_liso'))
    out.append(_pp(T, 'RK_GolaRedonda', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.22, 0.03, 0.2), 'rk_fm_camisola'))
    # porta-chaves com uma moeda de ouro (o "Moedas")
    for k in range(3):
        out.append(_pp('raiz', 'RK_ChaveiroElo%d' % k, 'Esfera', (0.17, 0.62 - k * 0.025, 0.16), (0, 0, 0), (0.018, 0.018, 0.012), 'hd_prata'))
    out.append(_pp('raiz', 'RK_Moeda', 'Cilindro', (0.17, 0.53, 0.165), (90, 0, 0), (0.08, 0.015, 0.08), 'rk_moeda'))
    out.append(_pp('raiz', 'RK_MoedaCentro', 'Cilindro', (0.17, 0.53, 0.174), (90, 0, 0), (0.05, 0.006, 0.05), 'hd_ouro'))
    return out


# ---- 38 YUMI HOSHINO (anime, estilo visual novel): farda escolar, laço grande, olhos grandes
RK_RECOR[38] = _humano('rk_yu_pele', 'rk_yu_camisa', 'rk_yu_pele', 'rk_yu_sapato', 'rk_yu_sapato', 'rk_yu_cabelo', mangas_longas='rk_yu_blazer') + [(r'^Mao', 'vi_pele', 'rk_yu_pele')]
RK_REMOVER[38] = r'^(Buzz\w*|Dentes|Cinto|Fivela)$'
RK_AJUSTAR[38] = [(r'^Olho[ED]$', dict(esc=(1.15, 1.25, 1))), (r'^TroncoRoupa$', dict(esc=(0.94, 1, 0.95))), (r'^Sorriso$', dict(esc=(0.6, 0.6, 1)))]


def _yumi_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # cabelo comprido loiro-mel com franja e rabo de cavalo de lado
    out.append(_pp(C, 'RK_Cabelo', 'Esfera', (0, 0.46, -0.06), (0, 0, 0), (0.8, 0.68, 0.74), 'rk_yu_cabelo'))
    out.append(_pp(C, 'RK_Costas', 'CaixaRedonda', (0, 0.05, -0.24), (8, 0, 0), (0.66, 0.75, 0.2), 'rk_yu_cabelo', 0.5))
    for k in range(7):
        x = -0.27 + k * 0.09
        out.append(_pp(C, 'RK_Franja%d' % k, 'Cone', (x, 0.53, 0.27 - abs(x) * 0.35), (165, x * 40, x * -40), (0.11, 0.18, 0.06), 'rk_yu_cabelo'))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_Madeixa', 'CaixaRedonda', (s_ * 0.33, 0.18, 0.14), (0, 0, s_ * 4), (0.08, 0.42, 0.1), 'rk_yu_cabelo', 0.5))
        out.append(_pp(C, 'RK_Iris', 'Esfera', (s_ * 0.125, 0.345, 0.326), (-4, s_ * 19, 0), (0.09, 0.13, 0.03), 'rk_yu_iris'))
        out.append(_pp(C, 'RK_Brilho2', 'Esfera', (s_ * 0.105, 0.31, 0.338), (0, 0, 0), (0.025, 0.025, 0.01), 'brilho'))
        out.append(_pp(C, 'RK_Rubor', 'Esfera', (s_ * 0.2, 0.25, 0.27), (0, s_ * 30, 0), (0.08, 0.035, 0.02), 'rk_yu_rubor'))
    # rabo de cavalo do lado direito com laço grande
    out.append(_pp(C, 'RK_RaboBase', 'Esfera', (0.34, 0.52, -0.1), (0, 0, 0), (0.15, 0.15, 0.15), 'rk_yu_cabelo'))
    out.append(_pp(C, 'RK_Rabo', 'CaixaRedonda', (0.42, 0.22, -0.12), (0, 0, 12), (0.14, 0.55, 0.14), 'rk_yu_cabelo', 0.6))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_LacoCabelo', 'Esfera', (0.34 + s_ * 0.09, 0.6, -0.06), (0, 0, s_ * -25), (0.16, 0.1, 0.07), 'rk_yu_laco'))
        out.append(_pp(C, 'RK_LacoFitaCabelo', 'CaixaRedonda', (0.34 + s_ * 0.05, 0.5, -0.05), (0, 0, s_ * 15), (0.04, 0.12, 0.02), 'rk_yu_laco', 0.3))
    out.append(_pp(C, 'RK_LacoNo', 'Esfera', (0.34, 0.6, -0.04), (0, 0, 0), (0.07, 0.07, 0.06), 'rk_yu_laco'))
    # farda: blazer aberto, gola da camisa, laço ao peito, saia plissada, meias
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Blazer', 'CaixaRedonda', (s_ * 0.165, 0.17, 0.01), (0, 0, 0), (0.2, 0.46, 0.31), 'rk_yu_blazer', 0.4))
        out.append(_pp(T, 'RK_GolaCamisa', 'CaixaRedonda', (s_ * 0.06, 0.37, 0.13), (-20, 0, s_ * -30), (0.09, 0.07, 0.025), 'rk_yu_camisa', 0.3))
        out.append(_pp(T, 'RK_LacoPeito', 'Cone', (s_ * 0.05, 0.3, 0.16), (0, 0, s_ * 90), (0.07, 0.08, 0.03), 'rk_yu_laco'))
        out.append(_pp(T, 'RK_LacoFita', 'CaixaRedonda', (s_ * 0.025, 0.24, 0.162), (0, 0, s_ * 10), (0.035, 0.09, 0.01), 'rk_yu_laco', 0.3))
    out.append(_pp(T, 'RK_BlazerCostas', 'CaixaRedonda', (0, 0.17, -0.03), (0, 0, 0), (0.5, 0.46, 0.27), 'rk_yu_blazer', 0.4))
    out.append(_pp(T, 'RK_LacoPeitoNo', 'Esfera', (0, 0.3, 0.165), (0, 0, 0), (0.04, 0.04, 0.03), 'rk_yu_laco'))
    out.append(_pp('raiz', 'RK_Saia', 'Cone', (0, 0.33, 0), (0, 0, 0), (0.62, 0.32, 0.5), 'rk_yu_saia'))
    out.append(_pp('raiz', 'RK_Cos', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.42, 0.08, 0.3), 'rk_yu_saia', 0.4))
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_MeiaAlta', 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.175, 0.13, 0.175), 'rk_meia_branca'))
    return out


# ---- 39 PAULO DE GALA (skin do Paulo): smoking, laço, sapatos de verniz (o cabelo e a cara do Paulo novo)
RK_RECOR[39] = [(r'.*', 'paulo_tshirt', 'rk_gala_camisa'), (r'.*', 'manga_preta', 'rk_gala_preto'), (r'^Sobrancelha', 'paulo_cabelo', 'rk_barba'),
                (r'.*', 'calca_ganga', 'rk_gala_preto'), (r'^Sapato', 'branco', 'rk_gala_sapato'), (r'^Sola', 'sola_escura', 'rk_gala_sapato')]
RK_REMOVER[39] = r'^(Cabelo|Onda(_\d+)?|Estampa|Manga(_\d+)?)$'


def _paulo_gala_rk(gr, pa):
    tirar = ('RK_Elo', 'RK_Costura', 'RK_Lingua', 'RK_Calcanhar', 'RK_FaixaSola', 'RK_Bainha')
    out = [e for e in _paulo_rk(gr, pa) if not e['nome'].startswith(tirar)]
    m = _gt(gr); T = m.get('T')
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Smoking', 'CaixaRedonda', (s_ * 0.165, 0.17, 0.01), (0, 0, 0), (0.21, 0.47, 0.32), 'rk_gala_preto', 0.4))
        out.append(_pp(T, 'RK_LapelaCetim', 'CaixaRedonda', (s_ * 0.085, 0.27, 0.165), (-10, s_ * 8, s_ * -22), (0.07, 0.22, 0.02), 'rk_gala_cetim', 0.4))
        out.append(_pp(T, 'RK_Laco', 'Cone', (s_ * 0.05, 0.37, 0.15), (0, 0, s_ * 90), (0.07, 0.08, 0.035), 'rk_gala_cetim'))
    out.append(_pp(T, 'RK_SmokingCostas', 'CaixaRedonda', (0, 0.17, -0.03), (0, 0, 0), (0.5, 0.47, 0.28), 'rk_gala_preto', 0.4))
    out.append(_pp(T, 'RK_LacoNo', 'Esfera', (0, 0.37, 0.16), (0, 0, 0), (0.04, 0.04, 0.03), 'rk_gala_cetim'))
    out.append(_pp(T, 'RK_LencoBolso', 'CaixaRedonda', (-0.17, 0.26, 0.17), (0, 0, 10), (0.06, 0.035, 0.015), 'rk_teal', 0.3))
    for k in range(3):
        out.append(_pp(T, 'RK_BotaoCamisa%d' % k, 'Esfera', (0, 0.28 - k * 0.08, 0.155), (0, 0, 0), (0.02, 0.02, 0.01), 'rk_gala_preto'))
    out.append(_pp(T, 'RK_BotaoSmoking', 'Esfera', (-0.07, 0.05, 0.168), (0, 0, 0), (0.035, 0.035, 0.015), 'rk_gala_cetim'))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if g:
            out.append(_pp(g, 'RK_PunhoCamisa', 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.135, 0.03, 0.135), 'rk_gala_camisa'))
            out.append(_pp(g, 'RK_BotaoPunho', 'Esfera', (0.065, -0.09, 0.02), (0, 0, 0), (0.02, 0.02, 0.02), 'hd_ouro'))
    return out


# ---- 40 TEAM ESPECTRO GUY (skin do Team Dino Guy)
RK_RECOR[40] = [(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', 'rk_te_capuz'), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', 'rk_te_capuz'), (r'^Mao', 'vi_pele', 'rk_td_luva'),
                (r'.*', 'vi_pele', 'rk_te_pele'), (r'.*', 'vi_calca', 'rk_te_escuro'), (r'^Sapato', 'branco', 'rk_td_bota'), (r'^Sola', '.*', 'rk_td_luva'),
                (r'.*', 'vi_cinto', 'rk_td_luva'), (r'.*', 'vi_cabelo', 'rk_td_luva')]
RK_REMOVER[40] = r'^(Buzz\w*|Sorriso|Dentes|Fivela)$'

RK_EXTRA.update({
    34: ('trocar', _doutor_rk), 35: ('trocar', _prepucio_rk), 36: ('trocar', _aurelio_rk), 37: ('trocar', _francisco_rk),
    38: ('trocar', juntar(_pestanas, _yumi_rk)), 39: ('trocar', juntar(_relogio('D'), _paulo_gala_rk)), 40: ('trocar', _team_rk('espectro')),
})
