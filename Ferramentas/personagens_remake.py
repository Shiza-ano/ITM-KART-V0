# REMAKE (18/12/2026): mudanças por personagem pedidas pelo Augusto.
# Este ficheiro é executado DENTRO do personagens_hd.py (usa _pp, _gt, _g, _m, novos, chars...).
# Preenche: RK_BASE_DE (corpo base copiado de outra personagem), RK_RECOR, RK_REMOVER, RK_AJUSTAR, RK_AJUSTAR_G (grupos), RK_EXTRA.
import math as _rm
import random as _rr

def _cor(cor, liso=0.4, metal=0.0, em=None, emi=0.0): return dict(cor=cor, liso=liso, metal=metal, em=em, emi=emi, tex=None, rec=False)


RK_BASE_DE, RK_RECOR, RK_REMOVER, RK_AJUSTAR, RK_AJUSTAR_G, RK_EXTRA, RK_NOVOS = {}, {}, {}, {}, {}, {}, {}
RK_SKINS, RK_SKIN_EXTRA, RK_TROCA, RK_TIRAR = {}, {}, {}, {}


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
    # anéis (21/12: sem brinco)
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
    out.append(_pp(T, 'RK_BlusaoCostas', 'CaixaRedonda', (0, 0.165, -0.035), (0, 0, 0), (0.5, 0.44, 0.28), 'rk_vi_monograma', 0.4))   # 21/12: mais pequena que as frentes (as faces coincidiam e piscavam)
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
RK_AJUSTAR[22] = [(r'^Chinelo[ED]$', dict(esc=(0.95, 0.6, 1.03), pos=(0, -0.007, 0.005)))]   # 21/12: sola fina por baixo do pé
RK_REMOVER[22] = r'^(Meia[ED]|Tira[ED])$'


def _cria_rk(gr, pa):
    m = _gt(gr); out = []
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Tornozelo', 'Esfera', (0, -0.175, 0.0), (0, 0, 0), (0.13, 0.1, 0.13), 'cr_pele'))
        # 21/12: a sola vermelha ficava DENTRO do pé e as tiras escondidas; agora: sola preta + face vermelha por baixo
        # do pé (a pele assenta em cima), dedos à frente, tiras em "V" por cima do peito do pé
        out.append(_pp(g, 'RK_SolaCima', 'CaixaRedonda', (0, -0.2495, 0.055), (0, 0, 0), (0.19, 0.01, 0.33), 'rk_cr_chinelo_cima', 0.35))
        sx = 1 if lado == 'CanelaD' else -1
        for k in range(5):   # dedos
            x = sx * (-0.055 + k * 0.027)
            r = 0.04 if k == 0 or k == 4 else 0.034
            out.append(_pp(g, 'RK_Dedo%d' % k, 'Esfera', (x, -0.228, 0.183 - abs(k - 1.2) * 0.008), (0, 0, 0), (r, r * 0.75, r), 'cr_pele'))
        px = sx * -0.0415
        out.append(_pp(g, 'RK_Poste', 'Cilindro', (px, -0.222, 0.165), (0, 0, 0), (0.016, 0.03, 0.016), 'rk_cr_chinelo_cima'))
        for s_ in (-1, 1):
            for k in range(6):
                t = (k + 1) / 6.0
                x = px + (s_ * 0.08 - px) * t
                out.append(_pp(g, 'RK_Tira', 'Esfera', (x, -0.172 - 0.05 * t * t, 0.16 - 0.11 * t), (0, 0, 0), (0.03, 0.02, 0.03), 'rk_cr_chinelo_cima'))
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
    m = _gt(gr); T = m.get('T'); out = []   # 21/12: sem a toalha (atravessava o peito)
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
novos['rk_live'] = _cor('#ff2a3a', 0.6, 0, '#ff1a2a', 2.2)
novos['rk_fm_pele'] = _cor('#f0c6aa', 0.4)
novos['rk_fm_cabelo'] = _g('#6a4630', '#24150b', 0.45)
novos['rk_fm_camisola'] = _g('#2e2e34', '#0c0c0f', 0.25)
novos['rk_fm_calca'] = _g('#3a3d48', '#15161c', 0.3)
novos['rk_fm_aro'] = _cor('#1a1a1e', 0.6, 0.4)
novos['rk_moeda'] = _cor('#f3c84a', 0.85, 0.9)
novos['rk_yu_pele'] = _cor('#ffe1cf', 0.4)
novos['rk_yu_cabelo'] = _g('#ffe19a', '#d99a3e', 0.55)
novos['rk_yu_blazer'] = _g('#93806b', '#4d4033', 0.35)
novos['rk_yu_meia'] = _g('#2a2a33', '#0d0d12', 0.35)
novos['rk_yu_fita'] = _g('#ff3b4e', '#a3101f', 0.55)
novos['rk_yu_colete'] = _g('#e9e3d6', '#b7ad9a', 0.3)
novos['rk_yu_camisa'] = _cor('#ffffff', 0.35)
novos['rk_yu_saia'] = _g('#2e3a5e', '#10152b', 0.35)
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
    out.append(_pp(C, 'RK_Nariz', 'Cone', (0, 0.31, 0.3), (82, 0, 0), (0.15, 0.26, 0.13), 'rk_amarelo_pele'))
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
    # 21/12: AURÉLIO = farma aura com trends (influencer / mogger). Saem as chamas das costas (entravam na cabeça);
    # entra o telemóvel em selfie na mão direita (ecrã aceso com o "REC") e o anel de aura dourado continua nos pés.
    out += _na_mao(m, 'D', [('RK_Telemovel', 'CaixaRedonda', (0.0, -0.2, 0.09), (-15, 0, 0), (0.09, 0.17, 0.018), 'rk_preto_liso', 0.5),
                            ('RK_Ecra', 'CaixaRedonda', (0.0, -0.2, 0.08), (-15, 0, 0), (0.078, 0.155, 0.006), 'rk_aura_branca', 0.5),
                            ('RK_Rec', 'Esfera', (0.025, -0.14, 0.076), (0, 0, 0), (0.016, 0.016, 0.006), 'rk_live')])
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
RK_RECOR[38] = [(r'^Manga[ED]$', 'vi_tshirt', 'rk_yu_blazer'), (r'^Anca$', 'vi_calca', 'rk_yu_saia'), (r'^Mao', 'vi_pele', 'rk_yu_pele')] + _humano('rk_yu_pele', 'rk_yu_camisa', 'rk_yu_meia', 'rk_yu_sapato', 'rk_yu_sapato', 'rk_yu_cabelo', mangas_longas='rk_yu_blazer')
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
        out.append(_pp(C, 'RK_LacoCabelo', 'Esfera', (0.34 + s_ * 0.09, 0.6, -0.06), (0, 0, s_ * -25), (0.16, 0.1, 0.07), 'rk_yu_fita'))
        out.append(_pp(C, 'RK_LacoFitaCabelo', 'CaixaRedonda', (0.34 + s_ * 0.05, 0.5, -0.05), (0, 0, s_ * 15), (0.04, 0.12, 0.02), 'rk_yu_fita', 0.3))
    out.append(_pp(C, 'RK_LacoNo', 'Esfera', (0.34, 0.6, -0.04), (0, 0, 0), (0.07, 0.07, 0.06), 'rk_yu_fita'))
    # farda: blazer aberto, gola da camisa, laço ao peito, saia plissada, meias
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Blazer', 'CaixaRedonda', (s_ * 0.165, 0.16, 0.012), (0, 0, 0), (0.21, 0.5, 0.33), 'rk_yu_blazer', 0.4))
        out.append(_pp(T, 'RK_BotaoBlazer', 'Esfera', (s_ * 0.07, 0.02, 0.177), (0, 0, 0), (0.03, 0.03, 0.012), 'hd_ouro'))
        out.append(_pp(T, 'RK_GolaCamisa', 'CaixaRedonda', (s_ * 0.06, 0.37, 0.13), (-20, 0, s_ * -30), (0.09, 0.07, 0.025), 'rk_yu_camisa', 0.3))
        out.append(_pp(T, 'RK_LacoPeito', 'Cone', (s_ * 0.012, 0.31, 0.16), (0, 0, s_ * 90), (0.08, 0.1, 0.03), 'rk_yu_fita'))
        out.append(_pp(T, 'RK_LacoFita', 'CaixaRedonda', (s_ * 0.025, 0.25, 0.165), (0, 0, s_ * 10), (0.035, 0.09, 0.01), 'rk_yu_fita', 0.3))
    out.append(_pp(T, 'RK_BlazerCostas', 'CaixaRedonda', (0, 0.16, -0.03), (0, 0, 0), (0.52, 0.5, 0.28), 'rk_yu_blazer', 0.4))
    out.append(_pp(T, 'RK_Colete', 'CaixaRedonda', (0, 0.1, 0.11), (0, 0, 0), (0.2, 0.3, 0.1), 'rk_yu_colete', 0.4))
    out.append(_pp(T, 'RK_LacoPeitoNo', 'Esfera', (0, 0.31, 0.168), (0, 0, 0), (0.045, 0.045, 0.03), 'rk_yu_fita'))
    out.append(_pp('raiz', 'RK_Saia', 'Cone', (0, 0.27, 0), (0, 0, 0), (0.64, 0.38, 0.52), 'rk_yu_saia'))
    out.append(_pp('raiz', 'RK_Cos', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.42, 0.08, 0.3), 'rk_yu_saia', 0.4))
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

# 21/12: o Team Espectro Guy usava o capuz de dinossauro das outras equipas (parecia um dino roxo). Agora é um
# soldado do ESPECTRO: capuz pontiagudo com debrum de runas a brilhar, chifres, máscara, tabardo com o emblema,
# capa às costas, ombreiras de obsidiana com espigões, correntes, botas com runas e fogos-fátuos a flutuar.
novos['rk_te_metal'] = _g('#3d3447', '#0d0a12', 0.85, 0.4)


def _espectro_guy_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    cap, esc, runa, chif, met = 'rk_te_capuz', 'rk_te_escuro', 'rk_te_runa', 'rk_te_chifre', 'rk_te_metal'
    out.append(_pp(C, 'RK_Capuz', 'Esfera', (0, 0.43, -0.08), (0, 0, 0), (0.86, 0.82, 0.78), cap))
    out.append(_pp(C, 'RK_CapuzBico', 'Cone', (0, 0.8, -0.26), (-48, 0, 0), (0.26, 0.34, 0.24), cap))
    out.append(_pp(C, 'RK_CapuzTopo', 'CaixaRedonda', (0, 0.73, 0.22), (-22, 0, 0), (0.56, 0.06, 0.1), cap, 0.5))
    out.append(_pp(C, 'RK_DebrumTopo', 'CaixaRedonda', (0, 0.715, 0.27), (-22, 0, 0), (0.48, 0.02, 0.03), runa, 0.4))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_CapuzLado', 'CaixaRedonda', (s_ * 0.33, 0.4, 0.17), (0, s_ * 25, s_ * 6), (0.07, 0.5, 0.14), cap, 0.5))
        out.append(_pp(C, 'RK_DebrumLado', 'CaixaRedonda', (s_ * 0.3, 0.42, 0.235), (0, s_ * 25, s_ * 6), (0.02, 0.44, 0.03), runa, 0.4))
        out.append(_pp(C, 'RK_Chifre', 'Cone', (s_ * 0.3, 0.8, 0.02), (-10, 0, s_ * -38), (0.1, 0.24, 0.1), chif))
        out.append(_pp(C, 'RK_ChifrePonta', 'Cone', (s_ * 0.365, 0.885, 0.02), (-14, 0, s_ * -14), (0.055, 0.15, 0.055), chif))
    out.append(_pp(C, 'RK_Mascara', 'Esfera', (0, 0.17, 0.09), (0, 0, 0), (0.7, 0.3, 0.53), esc))
    out.append(_pp(C, 'RK_MascaraPonta', 'Cone', (0, 0.05, 0.3), (180, 0, 0), (0.12, 0.08, 0.04), esc))
    for k in range(3):   # grelha de runas na máscara
        out.append(_pp(C, 'RK_MascaraRuna%d' % k, 'CaixaRedonda', (-0.08 + k * 0.08, 0.17, 0.355 - abs(k - 1) * 0.02), (0, 0, 0), (0.025, 0.06, 0.01), runa, 0.3))
    out.append(_pp(C, 'RK_RunaTesta', 'Esfera', (0, 0.6, 0.33), (0, 0, 0), (0.05, 0.05, 0.02), runa))
    # tabardo e capa
    out.append(_pp(T, 'RK_Tabardo', 'CaixaRedonda', (0, 0.02, 0.172), (0, 0, 0), (0.32, 0.66, 0.03), esc, 0.3))
    out.append(_pp(T, 'RK_Emblema', 'Quad', (0, 0.22, 0.19), (0, 0, 0), (0.17, 0.17, 1), 'rk_te_emblema'))
    for k in range(3):
        out.append(_pp(T, 'RK_RunaTabardo%d' % k, 'CaixaRedonda', (0, 0.04 - k * 0.1, 0.189), (0, 0, 45), (0.035, 0.035, 0.008), runa, 0.3))
    out.append(_pp(T, 'RK_Capa', 'CaixaRedonda', (0, -0.06, -0.2), (8, 0, 0), (0.6, 0.9, 0.04), cap, 0.3))
    out.append(_pp(T, 'RK_CapaDebrum', 'CaixaRedonda', (0, -0.5, -0.265), (8, 0, 0), (0.6, 0.03, 0.045), runa, 0.3))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Ombreira', 'Esfera', (s_ * 0.26, 0.36, 0), (0, 0, s_ * -15), (0.22, 0.14, 0.27), met))
        for k in range(2):
            out.append(_pp(T, 'RK_EspigaoOmbro%d' % k, 'Cone', (s_ * (0.27 + k * 0.03), 0.44, -0.05 + k * 0.1), (0, 0, s_ * -25), (0.045, 0.1, 0.045), chif))
        out.append(_pp(T, 'RK_FogoFatuo', 'Esfera', (s_ * 0.38, 0.05 + (s_ + 1) * 0.06, -0.14), (0, 0, 0), (0.06, 0.08, 0.06), runa))
    # corrente à cintura
    for k in range(12):
        a = _rm.radians(-75 + k * 13.6)
        out.append(_pp('raiz', 'RK_Corrente%d' % k, 'Esfera', (_rm.sin(a) * 0.235, 0.63 - abs(k - 5.5) * 0.004, _rm.cos(a) * 0.165), (0, 0, 0), (0.035, 0.03, 0.025), met))
    out.append(_pp('raiz', 'RK_Fivela', 'CaixaRedonda', (0, 0.632, 0.17), (0, 0, 45), (0.06, 0.06, 0.02), runa, 0.3))
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_CanoBota', 'Cilindro', (0, -0.12, 0), (0, 0, 0), (0.19, 0.09, 0.19), met))
        out.append(_pp(g, 'RK_RunaBota', 'CaixaRedonda', (0, -0.1, 0.095), (0, 0, 45), (0.035, 0.035, 0.01), runa, 0.3))
        out.append(_pp(g, 'RK_Biqueira', 'CaixaRedonda', (0, -0.215, 0.15), (0, 0, 0), (0.2, 0.08, 0.1), met, 0.45))
    for lado in ('AntebracoE', 'AntebracoD'):
        g = m.get(lado)
        if not g: continue
        out.append(_pp(g, 'RK_Bracal', 'Cilindro', (0, -0.06, 0), (0, 0, 0), (0.16, 0.08, 0.16), met))
        out.append(_pp(g, 'RK_BracalRuna', 'Cilindro', (0, -0.06, 0), (0, 0, 0), (0.165, 0.012, 0.165), runa))
    return out


RK_EXTRA.update({
    34: ('trocar', _doutor_rk), 35: ('trocar', _prepucio_rk), 36: ('trocar', _aurelio_rk), 37: ('trocar', _francisco_rk),
    38: ('trocar', juntar(_pestanas, _yumi_rk)), 39: ('trocar', juntar(_relogio('D'), _paulo_gala_rk)), 40: ('trocar', _espectro_guy_rk),
})


# =================================================================== SKINS DO REMAKE (50) — ids 41 a 90
def _skin(cid, base, fn, nome, recor=None, remover=None, ajustar=None, extra=None, troca=None, tirar=None):
    RK_NOVOS[cid] = (fn, nome); RK_SKINS[cid] = base; RK_BASE_DE[cid] = RK_BASE_DE.get(base, base)
    if recor: RK_RECOR[cid] = recor
    if remover: RK_REMOVER[cid] = remover
    if ajustar: RK_AJUSTAR[cid] = ajustar
    if extra: RK_SKIN_EXTRA[cid] = extra
    if troca: RK_TROCA[cid] = troca
    if tirar: RK_TIRAR[cid] = tirar


def M(nome, cima, baixo=None, liso=0.4, metal=0.0, em=None, emi=0.0):
    novos[nome] = _g(cima, baixo, liso, metal) if baixo else _cor(cima, liso, metal, em, emi)
    if em: novos[nome]['em'], novos[nome]['emi'] = em, emi
    return nome


def _gorro(C, mat, punho, pompom, y=0.5):
    return [_pp(C, 'RK_Gorro', 'Esfera', (0, y, -0.03), (0, 0, 0), (0.8, 0.56, 0.76), mat),
            _pp(C, 'RK_GorroPunho', 'Cilindro', (0, y - 0.07, -0.02), (-6, 0, 0), (0.8, 0.1, 0.76), punho),
            _pp(C, 'RK_Pompom', 'Esfera', (0, y + 0.28, -0.04), (0, 0, 0), (0.18, 0.18, 0.18), pompom)]


def _na_mao(m, lado, itens):
    g = m.get('Antebraco' + lado)
    return [_pp(g, *it) for it in itens] if g else []


# ---- skins que faltavam do plano
M('rk_copa_amarelo', '#ffe14a', '#e0a80c', 0.35); M('rk_copa_verde', '#1fa34a', '#0c5c27', 0.35); M('rk_copa_azul', '#2a4fd6', '#12266e', 0.35)
_skin(41, 22, 'CriaCopa', 'Cria Copa',
      recor=[(r'^(Camisola|Manga[ED])$', 'cr_vermelho', 'rk_copa_amarelo'), (r'^(Risca\d|Gola|MangaRisca[ED])$', 'cr_preto', 'rk_copa_verde'),
             (r'^(Calcao[ED]|Anca)$', 'cr_preto', 'rk_copa_azul'), (r'^Bone', '.*', 'rk_copa_verde'), (r'^Pala$', '.*', 'rk_copa_verde')],
      extra=lambda gr, pa: _estrela(_gt(gr)['T'], 'RK_EstrelaCopa', (-0.12, 0.3, 0.165), 0.06, 'rk_copa_verde') +
      [_pp(_gt(gr)['Cabeca'], 'RK_Pintura%d' % k, 'CaixaRedonda', (s_ * 0.19, 0.27 + k * 0.032, 0.293), (0, s_ * 34, 0), (0.08, 0.02, 0.014), ('rk_copa_verde', 'rk_copa_amarelo')[k], 0.3) for s_ in (-1, 1) for k in range(2)])   # z=0.295 (21/12): estavam dentro da cabeça

M('rk_martelo_am', '#ffd400', '#e09a00', 0.6); M('rk_martelo_verm', '#ff2a3a', '#a00d1c', 0.6); M('rk_vaso', '#c4622d', '#7a3514', 0.3); M('rk_manjerico', '#3fae3a', '#1c6a1e', 0.3)


def _sao_joao(gr, pa):
    m = _gt(gr); out = []
    out += _na_mao(m, 'D', [('RK_MarteloCabo', 'Cilindro', (0, -0.2, 0.07), (60, 0, 0), (0.035, 0.12, 0.035), 'rk_martelo_am'),
                            ('RK_MarteloCabeca', 'Cilindro', (0, -0.1, 0.22), (0, 0, 90), (0.1, 0.11, 0.1), 'rk_martelo_verm'),
                            ('RK_MarteloFole', 'Cilindro', (0, -0.1, 0.22), (0, 0, 90), (0.115, 0.03, 0.115), 'rk_martelo_am')])
    out += _na_mao(m, 'E', [('RK_Vaso', 'Cilindro', (0, -0.21, 0.07), (0, 0, 0), (0.12, 0.08, 0.12), 'rk_vaso'),
                            ('RK_Manjerico', 'Esfera', (0, -0.13, 0.07), (0, 0, 0), (0.16, 0.12, 0.16), 'rk_manjerico'),
                            ('RK_Cravo', 'Esfera', (0.03, -0.07, 0.08), (0, 0, 0), (0.04, 0.04, 0.04), 'rk_martelo_verm'),
                            ('RK_Bandeirinha', 'CaixaRedonda', (-0.05, -0.04, 0.07), (0, 0, 10), (0.05, 0.035, 0.005), 'rk_branco_tecido', 0.2)])
    return out


_skin(42, 23, 'GunaSaoJoao', 'Guna São João', extra=_sao_joao)
M('rk_puffer', '#2c2f38', '#08090c', 0.75); M('rk_gorro_gu', '#c7282f', '#6e0d12', 0.2); M('rk_gorro_branco', '#f4f4f4', None, 0.2)


def _guna_inverno(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for k in range(4):
        out.append(_pp(T, 'RK_Gomo%d' % k, 'CaixaRedonda', (0, 0.0 + k * 0.11, 0), (0, 0, 0), (0.53, 0.08, 0.35), 'rk_puffer', 0.6))
    out.append(_pp(T, 'RK_GolaPuffer', 'Cilindro', (0, 0.39, -0.01), (0, 0, 0), (0.3, 0.08, 0.28), 'rk_puffer'))
    out += [_pp(C, 'RK_Gorro', 'Esfera', (0, 0.53, -0.03), (0, 0, 0), (0.82, 0.62, 0.8), 'rk_gorro_gu'),   # 21/12: cobre a cabeça toda
            _pp(C, 'RK_GorroPunho', 'Cilindro', (0, 0.46, -0.025), (-6, 0, 0), (0.84, 0.11, 0.82), 'rk_gorro_gu'),
            _pp(C, 'RK_Pompom', 'Esfera', (0, 0.86, -0.04), (0, 0, 0), (0.2, 0.2, 0.2), 'rk_gorro_branco')]
    return out


_skin(43, 23, 'GunaInverno', 'Guna Inverno', recor=[(r'.*', 'gu_fato', 'rk_puffer')], remover=r'^(Bone|Pala|PalaRisca|Cabelo)$', extra=_guna_inverno)

# ---- KUMA
M('rk_sumo_mawashi', '#2f3d8a', '#151c45', 0.4); M('rk_panda_branco', '#f7f7f7', '#d9d9de', 0.3); M('rk_panda_preto', '#2a2a2e', '#0b0b0d', 0.3)


def _sumo(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp('raiz', 'RK_Mawashi', 'CaixaRedonda', (0, 0.58, 0), (0, 0, 0), (0.56, 0.18, 0.4), 'rk_sumo_mawashi', 0.4))
    for k in range(5):
        out.append(_pp('raiz', 'RK_Sagari%d' % k, 'Cilindro', (-0.12 + k * 0.06, 0.46, 0.19), (0, 0, 0), (0.025, 0.12, 0.025), 'rk_sumo_mawashi'))
    out.append(_pp(C, 'RK_Chonmage', 'Esfera', (0, 0.82, -0.05), (0, 0, 0), (0.14, 0.12, 0.2), 'rk_panda_preto'))
    return out


_skin(44, 1, 'KumaSumo', 'Kuma Sumo', recor=[(r'^(Gi|Ombro(_D)?|Lapela(_2)?)$', 'kuma_gi', 'kuma_pelo'), (r'.*', 'kuma_gi_sombra', 'kuma_pelo'), (r'^Saia$', '.*', 'rk_sumo_mawashi')],
      remover=r'^(Faixa|No|Ponta(_2)?)$', extra=_sumo, tirar=r'^RK_(Dan|CosturaGi|EmblemaCostas|Hachimaki)')
_skin(45, 1, 'KumaPanda', 'Kuma Panda',
      recor=[(r'.*', 'kuma_castanho', 'rk_panda_preto'), (r'.*', 'kuma_pelo', 'rk_panda_branco'), (r'.*', 'kuma_creme', 'rk_panda_branco')],
      extra=lambda gr, pa: [_pp(_gt(gr)['Cabeca'], 'RK_Bambu', 'Cilindro', (0.22, 0.24, 0.32), (0, 0, 70), (0.035, 0.12, 0.035), 'rk_manjerico')])

# ---- PAULO ANIMATRONIC: Natal
M('rk_natal_verm', '#e3242b', '#8c0c12', 0.4); M('rk_natal_branco', '#ffffff', '#dfe4ea', 0.2); M('rk_natal_verde', '#1d9a45', '#0b5225', 0.4)
M('rk_luz_am', '#ffd84a', None, 0.6, 0, '#ffc21a', 2.0); M('rk_luz_az', '#4ab8ff', None, 0.6, 0, '#2aa0ff', 2.0)


def _gorro_natal(C, y=0.55):
    return [_pp(C, 'RK_GorroNatal', 'Cone', (0, y - 0.05, -0.04), (-25, 0, 0), (0.74, 0.5, 0.7), 'rk_natal_verm'),
            _pp(C, 'RK_GorroPelo', 'Cilindro', (0, y - 0.06, -0.03), (-6, 0, 0), (0.8, 0.1, 0.76), 'rk_natal_branco'),
            _pp(C, 'RK_GorroPompom', 'Esfera', (0, y + 0.37, -0.25), (0, 0, 0), (0.14, 0.14, 0.14), 'rk_natal_branco')]


# 21/12: o Paulo de Natal não pegou — passa a PAULO NIGHTMARE: o animatrónico em versão pesadelo (pele suja e rachada,
# camisola rasgada, olhos vermelhos a brilhar, dentadura dupla de dentes afiados, garras compridas, espigões nos
# ombros, endoesqueleto à mostra com cabos e ferrugem). Ficheiro mantém-se "AnimatronicNatal".
M('rk_nm_pele', '#7a7466', '#3c3a30', 0.35); M('rk_nm_trapo', '#2a2a30', '#0c0c0f', 0.25); M('rk_nm_calca', '#3a2c26', '#160f0c', 0.25)
M('rk_nm_olho', '#ff2030', None, 0.6, 0, '#ff1020', 3.0); M('rk_nm_dente', '#e8e2c8', '#9b9070', 0.5); M('rk_nm_fenda', '#140808', None, 0.2)


def _nightmare(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for s_ in (-1, 1):   # olhos em brasa
        out.append(_pp(C, 'RK_OlhoNM', 'Esfera', (s_ * 0.13, 0.36, 0.322), (0, 0, 0), (0.055, 0.055, 0.03), 'rk_nm_olho'))
        out.append(_pp(C, 'RK_Sobrolho', 'CaixaRedonda', (s_ * 0.13, 0.47, 0.31), (0, 0, s_ * 22), (0.15, 0.03, 0.03), 'rk_nm_fenda', 0.3))
    for k in range(9):   # dentadura de cima e de baixo afiada
        a = -1 + k * 0.25
        out.append(_pp(C, 'RK_PresaCima%d' % k, 'Cone', (a * 0.12, 0.225, 0.33 - a * a * 0.03), (194, 0, 0), (0.028, 0.05, 0.028), 'rk_nm_dente'))
        out.append(_pp(C, 'RK_PresaBaixo%d' % k, 'Cone', (a * 0.11, 0.168, 0.305 - a * a * 0.03), (18, 0, 0), (0.026, 0.045, 0.026), 'rk_nm_dente'))
    for k, (x, y, rz) in enumerate(((0.18, 0.55, 30), (-0.22, 0.48, -50), (0.05, 0.62, 80))):   # rachas na cabeça
        out.append(_pp(C, 'RK_Racha%d' % k, 'CaixaRedonda', (x, y, _rm.sqrt(max(0.0, 0.11 - x * x)) * 0.9), (0, 0, rz), (0.12, 0.012, 0.02), 'rk_nm_fenda', 0.3))
    for s_ in (-1, 1):   # espigões nos ombros e tiras rasgadas
        for k in range(3):
            out.append(_pp(T, 'RK_EspigaoNM%d' % k, 'Cone', (s_ * (0.2 + k * 0.04), 0.4, -0.06 + k * 0.05), (0, 0, s_ * -30), (0.04, 0.1, 0.04), 'metal'))
        out.append(_pp(T, 'RK_Trapo', 'CaixaRedonda', (s_ * 0.16, -0.08, 0.15), (0, 0, s_ * 12), (0.08, 0.14, 0.02), 'rk_nm_trapo', 0.3))
    for k in range(4):   # costelas metálicas a espreitar no rasgão grande
        out.append(_pp(T, 'RK_CostelaNM%d' % k, 'CaixaRedonda', (0.05, 0.3 - k * 0.06, 0.168), (0, 0, 0), (0.14, 0.018, 0.01), 'metal', 0.3))
    out.append(_pp(T, 'RK_RasgaoNM', 'CaixaRedonda', (0.05, 0.21, 0.163), (0, 0, 8), (0.18, 0.26, 0.012), 'buraco', 0.4))
    for lado in ('AntebracoE', 'AntebracoD'):   # garras compridas
        g = m.get(lado)
        if not g: continue
        for k in range(3):
            out.append(_pp(g, 'RK_GarraNM%d' % k, 'Cone', (-0.04 + k * 0.04, -0.25, 0.03), (165, 0, (k - 1) * 12), (0.025, 0.08, 0.025), 'metal'))
    return out


_skin(46, 3, 'AnimatronicNatal', 'Paulo Nightmare',
      recor=[(r'.*', 'anim_pele', 'rk_nm_pele'), (r'.*', 'anim_tshirt', 'rk_nm_trapo'), (r'.*', 'anim_manga', 'rk_nm_trapo'), (r'.*', 'anim_calca', 'rk_nm_calca'), (r'.*', 'anim_cabelo', 'rk_nm_trapo')],
      remover=r'^(Dente(_\d+)?|Pupila(_\d+)?)$', troca=[(r'^(HD_|RK_)', 'hd_anim_(tshirt|calca)_esc|rk_auto_hd_anim_(tshirt|calca)_esc', 'rk_nm_trapo'), (r'^RK_Laco', '.*', 'rk_nm_fenda')],
      extra=_nightmare)

# ---- DINO: Fóssil
M('rk_osso', '#f1e8d0', '#b9a77d', 0.35); M('rk_osso_esc', '#6e5f45', None, 0.3)
_skin(47, 5, 'DinoFossil', 'Dino Fóssil',
      recor=[(r'.*', 'dino_azul', 'rk_osso'), (r'.*', 'dino_barriga', 'rk_osso_esc'), (r'.*', 'dino_mancha', 'rk_osso_esc'), (r'.*', 'dino_amarelo', 'rk_osso'), (r'.*', 'dino_rosa', 'rk_osso_esc')],
      troca=[(r'^RK_RiscaBarriga', '.*', 'rk_osso'), (r'^RK_FioOuro', '.*', 'rk_osso_esc'), (r'^RK_Munhequeira', '.*', 'rk_osso_esc')], tirar=r'^RK_(EmblemaBone|DentePendente)')

# ---- MOURÃO: Pasteleiro e Pai Natal
M('rk_avental', '#ffffff', '#e2e6ec', 0.3); M('rk_nata_massa', '#f0b35a', '#b8701e', 0.5); M('rk_nata_creme', '#ffd75a', '#e0950c', 0.6); M('rk_nata_queimado', '#3a1d0a', None, 0.3)


def _pasteleiro(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_Avental', 'CaixaRedonda', (0, 0.05, 0.13), (0, 0, 0), (0.42, 0.55, 0.14), 'rk_avental', 0.4))
    out.append(_pp(C, 'RK_Touca', 'Cilindro', (0, 0.72, -0.03), (0, 0, 0), (0.6, 0.22, 0.58), 'rk_avental'))
    out.append(_pp(C, 'RK_ToucaTopo', 'Esfera', (0, 0.86, -0.03), (0, 0, 0), (0.72, 0.2, 0.7), 'rk_avental'))
    out += _na_mao(m, 'D', [('RK_Nata', 'Cilindro', (0, -0.17, 0.12), (0, 0, 0), (0.2, 0.07, 0.2), 'rk_nata_massa'),
                            ('RK_NataCreme', 'Cilindro', (0, -0.13, 0.12), (0, 0, 0), (0.16, 0.02, 0.16), 'rk_nata_creme'),
                            ('RK_NataQueimado', 'Esfera', (0.02, -0.118, 0.13), (0, 0, 0), (0.05, 0.01, 0.04), 'rk_nata_queimado')])
    return out


_skin(48, 10, 'MouraoPasteleiro', 'Mourão Pasteleiro', recor=[(r'.*', 'mourao_casaco', 'rk_avental'), (r'.*', 'tshirt_preta', 'rk_avental')], extra=_pasteleiro, tirar=r'^RK_Barriga')
M('rk_barba_natal', '#ffffff', '#e6e9ef', 0.15); M('rk_cinto_natal', '#1b1b1f', None, 0.6)


def _pai_natal(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = _gorro_natal(C, 0.66)
    out.append(_pp(C, 'RK_Barba', 'Esfera', (0, 0.12, 0.17), (0, 0, 0), (0.56, 0.42, 0.36), 'rk_barba_natal'))
    out.append(_pp(C, 'RK_BigodeNatal', 'CaixaRedonda', (0, 0.25, 0.32), (10, 0, 0), (0.24, 0.06, 0.06), 'rk_barba_natal', 0.6))
    out.append(_pp(T, 'RK_PeloCasaco', 'CaixaRedonda', (0, 0.15, 0.175), (0, 0, 0), (0.07, 0.48, 0.03), 'rk_natal_branco', 0.4))
    out.append(_pp('raiz', 'RK_CintoNatal', 'CaixaRedonda', (0, 0.64, 0.0), (0, 0, 0), (0.52, 0.07, 0.38), 'rk_cinto_natal', 0.4))
    out.append(_pp('raiz', 'RK_FivelaNatal', 'CaixaRedonda', (0, 0.64, 0.19), (0, 0, 0), (0.1, 0.08, 0.02), 'hd_ouro', 0.3))
    return out


_skin(49, 10, 'MouraoPaiNatal', 'Mourão Pai Natal',
      recor=[(r'.*', 'mourao_casaco', 'rk_natal_verm'), (r'.*', 'tshirt_preta', 'rk_natal_verm'), (r'.*', 'ganga_clara', 'rk_natal_verm'), (r'.*', 'mourao_bolso', 'rk_natal_branco'),
             (r'^Sapato', '.*', 'rk_cinto_natal')], extra=_pai_natal, troca=[(r'^RK_Barriga', '.*', 'rk_natal_verm')])

# ---- JHONNY B.: Finalista (traje académico) e Rockstar
M('rk_traje', '#1f1f24', '#060607', 0.3); M('rk_capa_traje', '#141418', '#000000', 0.2)


def _finalista(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Capa', 'CaixaRedonda', (0, 0.0, -0.2), (6, 0, 0), (0.62, 0.86, 0.05), 'rk_capa_traje', 0.3))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_CapaOmbro', 'Esfera', (s_ * 0.2, 0.38, -0.04), (0, 0, 0), (0.28, 0.12, 0.36), 'rk_capa_traje'))
    out.append(_pp(T, 'RK_Camisa', 'CaixaRedonda', (0, 0.3, 0.16), (0, 0, 0), (0.1, 0.16, 0.02), 'rk_branco_tecido', 0.3))
    out.append(_pp(T, 'RK_Gravata', 'CaixaRedonda', (0, 0.22, 0.175), (0, 0, 0), (0.05, 0.2, 0.012), 'rk_traje', 0.3))
    for k in range(4):   # emblemas cosidos na capa
        out.append(_pp(T, 'RK_Emblema%d' % k, 'Cilindro', (-0.18 + (k % 2) * 0.12, 0.2 - (k // 2) * 0.14, -0.228), (90, 0, 0), (0.07, 0.01, 0.07), ('rk_uni_bordo', 'rk_uni_ouro', 'rk_copa_azul', 'rk_copa_verde')[k]))
    return out


_skin(50, 11, 'JhonnyFinalista', 'Jhonny Finalista', troca=[(r'^RK_(Sobretudo|SobretudoCostas|Aba|AbaCostas|Ombro)', '.*', 'rk_traje'), (r'^RK_(Lapela)', '.*', 'rk_capa_traje'),
      (r'^(Braco|Braco_\d+)(_B)?$', '.*', 'rk_traje'), (r'^RK_(GolaAlta|Canelado)', '.*', 'rk_traje')],
      recor=[(r'^Tronco', 'hoodie_cinza', 'rk_traje'), (r'^(Anca|Punho(_\d+)?)$', '.*', 'rk_traje')], tirar=r'^RK_(Cachecol|Franja|Brasao|Botao|Costura)', extra=_finalista)
M('rk_rock_couro', '#2c2c32', '#050506', 0.85); M('rk_guitarra', '#e2252f', '#7d0a10', 0.85); M('rk_guitarra_braco', '#3a2414', None, 0.5)


def _rockstar(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Guitarra', 'CaixaRedonda', (0.0, 0.0, 0.25), (0, 0, -35), (0.32, 0.22, 0.06), 'rk_guitarra', 0.5))
    out.append(_pp(T, 'RK_GuitarraBraco', 'CaixaRedonda', (-0.22, 0.24, 0.25), (0, 0, -35), (0.05, 0.4, 0.03), 'rk_guitarra_braco', 0.3))
    out.append(_pp(T, 'RK_GuitarraBoca', 'Cilindro', (0.02, 0.0, 0.282), (90, 0, 0), (0.08, 0.005, 0.08), 'rk_preto_liso'))
    for k in range(12):
        t = k / 11.0
        out.append(_pp(T, 'RK_Correia%d' % k, 'Esfera', (0.16 - t * 0.36, -0.02 + t * 0.4, 0.2 - _rm.sin(t * _rm.pi) * 0.02), (0, 0, 0), (0.025, 0.025, 0.015), 'rk_rock_couro'))
    return out


_skin(51, 11, 'JhonnyRockstar', 'Jhonny Rockstar', troca=[(r'^RK_(Sobretudo|SobretudoCostas|Aba|AbaCostas|Ombro|Lapela)', '.*', 'rk_rock_couro'), (r'^(Braco|Braco_\d+)(_B)?$', '.*', 'rk_rock_couro'),
      (r'^RK_(GolaAlta|Canelado)', '.*', 'rk_preto_liso')], recor=[(r'^Tronco', 'hoodie_cinza', 'rk_preto_liso'), (r'^Sapato', '.*', 'rk_rock_couro'), (r'^(Anca|Punho(_\d+)?)$', '.*', 'rk_rock_couro')],
      tirar=r'^RK_(Cachecol|Franja|Brasao|Botao|Costura)', extra=_rockstar)

# ---- SANTOS: After Hours (fato vermelho, néon)
M('rk_ah_fato', '#d41a2c', '#6e0812', 0.55); M('rk_neon_rosa', '#ff4fd8', None, 0.6, 0, '#ff2bc8', 2.4)
# 21/12: After Hours refeito — blazer preto, colete bordô, camisa branca, gravata, calça de alfaiataria com vinco, botas de verniz
M('rk_ah_blazer', '#26262e', '#0a0a0d', 0.6); M('rk_ah_colete', '#7a1424', '#3a0610', 0.55); M('rk_ah_calca', '#2c2d35', '#121218', 0.4)
M('rk_ah_camisa', '#ffffff', '#e4e7ee', 0.45); M('rk_ah_gravata', '#141418', None, 0.8); M('rk_ah_vinco', '#3f414c', None, 0.4)


def _after_hours(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Colete', 'CaixaRedonda', (0, 0.07, 0.172), (0, 0, 0), (0.21, 0.28, 0.02), 'rk_ah_colete', 0.4))
    for s_ in (-1, 1):   # decote em "V" do colete
        out.append(_pp(T, 'RK_ColeteV', 'CaixaRedonda', (s_ * 0.062, 0.215, 0.174), (0, 0, s_ * 28), (0.07, 0.16, 0.02), 'rk_ah_colete', 0.4))
        out.append(_pp(T, 'RK_Colarinho', 'CaixaRedonda', (s_ * 0.04, 0.37, 0.168), (10, 0, s_ * -32), (0.065, 0.035, 0.012), 'rk_ah_camisa', 0.3))
    for k in range(3):
        out.append(_pp(T, 'RK_BotaoColete', 'Esfera', (0, 0.15 - k * 0.065, 0.184), (0, 0, 0), (0.022, 0.022, 0.01), 'hd_ouro'))
    out.append(_pp(T, 'RK_GravataNo', 'CaixaRedonda', (0, 0.35, 0.18), (0, 0, 0), (0.045, 0.04, 0.02), 'rk_ah_gravata', 0.4))
    out.append(_pp(T, 'RK_Gravata', 'CaixaRedonda', (0, 0.27, 0.186), (0, 0, 0), (0.042, 0.15, 0.01), 'rk_ah_gravata', 0.3))
    out.append(_pp(T, 'RK_Lenco', 'CaixaRedonda', (-0.17, 0.25, 0.178), (0, 0, 0), (0.06, 0.03, 0.012), 'rk_ah_camisa', 0.3))
    for lado in ('PernaE', 'PernaD', 'CanelaE', 'CanelaD'):   # vinco da calça
        g = m.get(lado)
        if g: out.append(_pp(g, 'RK_Vinco', 'Cubo', (0, -0.06 if lado.startswith('Perna') else 0.02, 0.09), (0, 0, 0), (0.008, 0.16, 0.01), 'rk_ah_vinco'))
    return out


_skin(52, 12, 'SantosAfterHours', 'Santini Elegantini', recor=[(r'.*', 'rk_st_couro', 'rk_ah_blazer'), (r'.*', 'rk_st_calca', 'rk_ah_calca'), (r'^Blusa$', '.*', 'rk_ah_camisa'), (r'.*', 'rk_st_bota', 'rk_gala_sapato')],
      troca=[(r'^RK_Forro', '.*', 'rk_ah_blazer'), (r'^RK_Cinto$', '.*', 'rk_preto_liso'), (r'^(HD_|RK_)', 'rk_auto_hd_rk_st_(couro|calca)_esc|hd_rk_st_(couro|calca)_esc', 'rk_ah_blazer')],
      tirar=r'^RK_(TachaOmbro|Joelho|Fio\d|CorrenteCarteira|TachaCinto|EstrelaTee|FioCurto|FioLongo|Pendente|Cruz|BolsoFecho|FechoBota|Salto)',
      extra=_after_hours)

# ---- MAGMA: Gelo e Diamante
M('rk_gelo', '#a8e4ff', '#3b8fd9', 0.9, 0.1); M('rk_gelo_esc', '#4f9ad6', '#173f7a', 0.9); M('rk_gelo_luz', '#e8fbff', None, 0.7, 0, '#9fe8ff', 1.8)
M('rk_diam', '#ffffff', '#d9ecff', 0.98, 0.5); M('rk_diam_esc', '#f2e6ff', '#b8a6e6', 0.98, 0.5); M('rk_diam_luz', '#ffffff', None, 0.9, 0, '#d8f4ff', 1.6)
for _c, _fn, _n, (a, b, c) in ((53, 'MagmaGelo', 'Magma Gelo', ('rk_gelo', 'rk_gelo_esc', 'rk_gelo_luz')), (54, 'MagmaDiamante', 'Magma Diamante', ('rk_diam', 'rk_diam_esc', 'rk_diam_luz'))):
    _skin(_c, 13, _fn, _n, recor=[(r'.*', 'mg_rocha', a), (r'.*', 'mg_rocha_luz', a), (r'.*', 'mg_rocha_esc', b), (r'.*', 'mg_espinho', c), (r'.*', 'mg_lava', c), (r'.*', 'mg_ponto', b)],
          troca=[(r'^RK_', 'rk_lava', c), (r'^RK_', 'rk_obsidiana', b)])

# ---- .PNG GUY: .JPG e .GIF
novos['rk_jpg_guy'] = dict(cor='#ffffff', liso=0.1, metal=0, em=None, emi=0, tex='jpg_guy', rec=False)
novos['rk_gif_guy'] = dict(cor='#ffffff', liso=0.1, metal=0, em=None, emi=0, tex='gif_guy', rec=False)
M('rk_sel_laranja', '#ff8a1e', None, 0.4, 0, '#ff8a1e', 0.6)
_skin(55, 14, 'JpgGuy', '.JPG Guy', recor=[(r'.*', 'png_guy', 'rk_jpg_guy')])
_skin(56, 14, 'GifGuy', '.GIF Guy', recor=[(r'.*', 'png_guy', 'rk_gif_guy')], troca=[(r'^RK_(Traco|PegaBorda|HasteRodar)', '.*', 'rk_sel_laranja')],
      extra=lambda gr, pa: [_pp('raiz', 'RK_SeloGif', 'CaixaRedonda', (0.33, 0.16, 0.012), (0, 0, 0), (0.18, 0.09, 0.03), 'rk_sel_laranja', 0.4)])

# ---- MJC: Diretora e Bruxa
M('rk_blazer_dir', '#3a3f4f', '#15171f', 0.35); M('rk_pasta', '#6b3e1f', '#2e170a', 0.6); M('rk_bruxa', '#3b1f5c', '#140821', 0.3); M('rk_abobora', '#ff8a1e', '#c4520a', 0.4)


def _diretora(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_BlazerDir', 'CaixaRedonda', (s_ * 0.165, 0.15, 0.012), (0, 0, 0), (0.21, 0.5, 0.33), 'rk_blazer_dir', 0.4))
        out.append(_pp(T, 'RK_LapelaDir', 'CaixaRedonda', (s_ * 0.085, 0.28, 0.17), (-10, s_ * 8, s_ * -22), (0.07, 0.2, 0.02), 'rk_blazer_dir', 0.4))
    out.append(_pp(T, 'RK_BlazerCostas', 'CaixaRedonda', (0, 0.15, -0.03), (0, 0, 0), (0.52, 0.5, 0.28), 'rk_blazer_dir', 0.4))
    out += _na_mao(m, 'E', [('RK_Pasta', 'CaixaRedonda', (0, -0.27, 0.02), (0, 0, 0), (0.06, 0.2, 0.28), 'rk_pasta', 0.3),
                            ('RK_PastaPega', 'CaixaRedonda', (0, -0.165, 0.02), (0, 0, 0), (0.03, 0.03, 0.1), 'hd_ouro', 0.3)])
    return out


_skin(57, 15, 'MJCDiretora', 'MJC Diretora', recor=[(r'.*', 'dt_camisola', 'rk_branco_tecido'), (r'.*', 'dt_camisola_escura', 'rk_blazer_dir')], remover=r'^(Estampa|Capuz|Cordao[ED]|Bolso)$',
      troca=[(r'^(Manga|Ombro|Antebraco)', '.*', 'rk_blazer_dir')], tirar=r'^RK_(Fita|Cartao)', extra=_diretora)


def _bruxa(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_AbaChapeu', 'Cilindro', (0, 0.66, -0.03), (-6, 0, 0), (1.1, 0.03, 1.05), 'rk_bruxa'))
    out.append(_pp(C, 'RK_Chapeu', 'Cone', (0, 0.66, -0.05), (-12, 0, 8), (0.62, 0.62, 0.6), 'rk_bruxa'))
    out.append(_pp(C, 'RK_FitaChapeu', 'Cilindro', (0, 0.71, -0.04), (-6, 0, 0), (0.58, 0.06, 0.56), 'rk_abobora'))
    out += _na_mao(m, 'D', [('RK_Vassoura', 'Cilindro', (0, -0.16, 0.0), (0, 0, 0), (0.04, 0.5, 0.04), 'rk_guitarra_braco'),
                            ('RK_VassouraPalha', 'Cone', (0, -0.62, 0.0), (0, 0, 0), (0.2, 0.22, 0.2), 'rk_nata_creme')])
    return out


_skin(58, 15, 'MJCBruxa', 'MJC Bruxa', recor=[(r'.*', 'dt_camisola', 'rk_bruxa'), (r'.*', 'dt_camisola_escura', 'rk_bruxa'), (r'^Sapato', '.*', 'rk_bruxa')], remover=r'^(Estampa)$',
      tirar=r'^RK_(Fita|Cartao)', extra=_bruxa)

# ---- FRANCESINHA: Vegetariana e No Prato
M('rk_alface', '#6bd35a', '#2e8a2a', 0.4); M('rk_tomate', '#ff4a3a', '#b0180f', 0.6); M('rk_cogumelo', '#d9c3a0', '#8a6d48', 0.4)
M('rk_prato', '#ffffff', '#d7dbe2', 0.7); M('rk_batata', '#ffd25a', '#e09a1e', 0.45)
_skin(59, 16, 'FrancesinhaVeg', 'Francesinha Vegetariana',
      recor=[(r'.*', 'fr_fiambre', 'rk_alface'), (r'.*', 'fr_bife', 'rk_cogumelo'), (r'.*', 'fr_linguica', 'rk_tomate'), (r'.*', 'fr_linguica_gordura', 'rk_tomate')],
      troca=[(r'^RK_Bandeira', '.*', 'rk_alface')])


def _prato(gr, pa):
    out = [_pp('raiz', 'RK_Prato', 'Cilindro', (0, 0.02, 0), (0, 0, 0), (1.0, 0.03, 0.9), 'rk_prato'),
           _pp('raiz', 'RK_PratoBorda', 'Cilindro', (0, 0.04, 0), (0, 0, 0), (1.04, 0.015, 0.94), 'rk_prato')]
    rnd = _rr.Random(60)
    for k in range(14):   # batatas fritas à volta
        a = k / 14.0 * 2 * _rm.pi
        out.append(_pp('raiz', 'RK_Batata%d' % k, 'CaixaRedonda', (_rm.cos(a) * 0.4, 0.06, _rm.sin(a) * 0.36), (0, rnd.uniform(0, 180), rnd.uniform(-20, 20)), (0.035, 0.035, 0.18), 'rk_batata', 0.3))
    return out


_skin(60, 16, 'FrancesinhaPrato', 'Francesinha no Prato', extra=_prato)

# ---- JOÃO O SUJO: Pirata
M('rk_pirata_casaco', '#7a1622', '#3a070e', 0.35); M('rk_pirata_chapeu', '#1c1c20', '#050506', 0.3)


def _pirata(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_ChapeuPirata', 'CaixaRedonda', (0, 0.72, -0.02), (0, 0, 0), (0.9, 0.12, 0.5), 'rk_pirata_chapeu', 0.3))
    out.append(_pp(C, 'RK_ChapeuCopa', 'Esfera', (0, 0.74, -0.04), (0, 0, 0), (0.6, 0.3, 0.56), 'rk_pirata_chapeu'))
    out.append(_pp(C, 'RK_Caveira', 'Esfera', (0, 0.76, 0.24), (0, 0, 0), (0.08, 0.08, 0.03), 'rk_branco_tecido'))
    out.append(_pp(C, 'RK_Pala', 'Cilindro', (0.125, 0.37, 0.32), (90, 0, 0), (0.15, 0.02, 0.15), 'rk_pirata_chapeu'))
    out.append(_pp(C, 'RK_PalaFita', 'Cilindro', (0, 0.42, 0), (0, 0, -18), (0.78, 0.02, 0.72), 'rk_pirata_chapeu'))
    out += _na_mao(m, 'D', [('RK_Gancho', 'Cone', (0, -0.18, 0.06), (150, 0, 0), (0.05, 0.12, 0.05), 'hd_prata')])
    return out


_skin(61, 17, 'JoaoPirata', 'João Pirata', recor=[(r'.*', 'js_saco', 'rk_pirata_casaco'), (r'.*', 'js_saco_vinco', 'rk_pirata_casaco')],
      tirar=r'^(RK_Fedor|HD_Tampa|HD_TampaPega)', extra=_pirata)

# ---- VICENTE: Golfista e Iate
M('rk_golf_polo', '#9ad7a0', '#4f9c5a', 0.3); M('rk_golf_calca', '#f1ead6', '#c3b693', 0.3); M('rk_xadrez_golf', '#2f5d3a', None, 0.3)


def _golfista(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Viseira', 'Cilindro', (0, 0.58, -0.02), (-6, 0, 0), (0.78, 0.07, 0.74), 'rk_branco_tecido'))
    out.append(_pp(C, 'RK_PalaGolf', 'CaixaRedonda', (0, 0.57, 0.36), (8, 0, 0), (0.42, 0.03, 0.22), 'rk_branco_tecido', 0.3))
    out += _na_mao(m, 'D', [('RK_Taco', 'Cilindro', (0, -0.15, 0.0), (0, 0, 0), (0.025, 0.5, 0.025), 'hd_prata'),
                            ('RK_TacoCabeca', 'CaixaRedonda', (0, -0.65, 0.04), (0, 0, 0), (0.06, 0.06, 0.13), 'rk_preto_liso', 0.4)])
    out.append(_pp('raiz', 'RK_Luva', 'Esfera', (0.0, 0.0, 0.0), (0, 0, 0), (0.0, 0.0, 0.0), 'rk_branco_tecido'))
    return out[:-1]


_skin(62, 18, 'VicenteGolfista', 'Vicente Golfista', recor=[(r'^(TroncoRoupa|Gola)$', '.*', 'rk_golf_polo'), (r'.*', 'vi_calca', 'rk_golf_calca'), (r'^(Braco|Antebraco)', '.*', 'vi_pele'), (r'^Manga', '.*', 'rk_golf_polo')],
      tirar=r'^RK_(Blusao|BlusaoCostas|BainhaBlusao|GolaBlusao|PunhoBlusao|Fecho|Mala|MalaFecho|Alca|Lente|Haste|PonteOculos)', extra=_golfista)
M('rk_iate_azul', '#1c2c5e', '#0a1230', 0.35); M('rk_iate_risca', '#ffffff', None, 0.35)


def _iate(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_BlazerIate', 'CaixaRedonda', (s_ * 0.165, 0.16, 0.012), (0, 0, 0), (0.21, 0.48, 0.33), 'rk_iate_azul', 0.4))
        for k in range(2):
            out.append(_pp(T, 'RK_BotaoIate', 'Esfera', (s_ * 0.075, 0.18 - k * 0.12, 0.178), (0, 0, 0), (0.035, 0.035, 0.015), 'hd_ouro'))
    out.append(_pp(T, 'RK_BlazerIateCostas', 'CaixaRedonda', (0, 0.16, -0.03), (0, 0, 0), (0.52, 0.48, 0.28), 'rk_iate_azul', 0.4))
    # 21/12: o boné entrava na cabeça — agora a faixa envolve o crânio (raio 0,41) e o topo é largo e chato
    out.append(_pp(C, 'RK_BoneCapitao', 'Cilindro', (0, 0.6, -0.02), (-6, 0, 0), (0.82, 0.14, 0.8), 'rk_preto_liso'))
    out.append(_pp(C, 'RK_BoneCapitaoTopo', 'Cilindro', (0, 0.72, -0.03), (-6, 0, 0), (0.92, 0.12, 0.9), 'rk_iate_risca'))
    out.append(_pp(C, 'RK_BoneCapitaoPala', 'CaixaRedonda', (0, 0.545, 0.38), (14, 0, 0), (0.44, 0.03, 0.2), 'rk_preto_liso', 0.3))
    out.append(_pp(C, 'RK_BoneCapitaoAncora', 'CaixaRedonda', (0, 0.62, 0.405), (-6, 0, 0), (0.08, 0.07, 0.012), 'hd_ouro', 0.3))
    return out


_skin(63, 18, 'VicenteIate', 'Vicente do Iate', recor=[(r'^(TroncoRoupa|Gola)$', '.*', 'rk_iate_risca'), (r'.*', 'vi_calca', 'rk_iate_risca'), (r'^(Braco|Antebraco|Manga)', '.*', 'rk_iate_azul')],
      remover=r'^BuzzFrente$', tirar=r'^RK_(Blusao|BlusaoCostas|BainhaBlusao|GolaBlusao|Fecho|Mala|MalaFecho|Alca|Lente|Haste|PonteOculos|Topete)', extra=_iate)

# ---- HÉLDER: Surfista da Nazaré e Alpinista
M('rk_neopreno', '#1d1f26', '#050608', 0.6); M('rk_neopreno_risca', '#1fd6c4', None, 0.5); M('rk_prancha', '#ffffff', '#e2e9f0', 0.8); M('rk_prancha_risca', '#ff5a2a', None, 0.6)


def _surfista(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    # 21/12: a prancha atravessava a cabeça — agora vai na diagonal (35°) e a ponta passa ao lado do ombro
    out.append(_pp(T, 'RK_Prancha', 'CaixaRedonda', (0.04, 0.0, -0.25), (0, 0, 38), (0.3, 1.05, 0.06), 'rk_prancha', 0.6))
    out.append(_pp(T, 'RK_PranchaRisca', 'CaixaRedonda', (0.04, 0.0, -0.284), (0, 0, 38), (0.04, 1.0, 0.01), 'rk_prancha_risca', 0.3))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_RiscaNeo', 'Cubo', (s_ * 0.24, 0.15, 0), (0, 0, 0), (0.012, 0.42, 0.06), 'rk_neopreno_risca'))
    return out


_skin(64, 20, 'HelderSurfista', 'Hélder Surfista', recor=[(r'.*', 'he_polo', 'rk_neopreno'), (r'.*', 'he_polo_gola', 'rk_neopreno'), (r'.*', 'he_calca', 'rk_neopreno'), (r'^(Braco|Antebraco)', 'he_pele', 'rk_neopreno'), (r'^Sapato', '.*', 'rk_neopreno')],
      troca=[(r'^(HD_|RK_)', 'hd_ski(_branco|_calca|_gomo)?', 'rk_neopreno'), (r'^(HD_|RK_)', 'hd_hd_ski(_calca)?_esc', 'rk_neopreno')],
      tirar=r'^(HD_(Ski|SkiFixacao|SkiPonta|OculosSki|LenteSki|Gomo|MangaPufo|AntebracoPufo|LuvaPunho|Luva)|RK_(NeveOmbro|FitaPasse|PasseSki|PasseFaixa|Floco))', extra=_surfista)
M('rk_alp_laranja', '#ff7a1e', '#b8420a', 0.45); M('rk_corda', '#e8d24a', None, 0.3)


def _alpinista(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Capacete', 'Esfera', (0, 0.52, -0.02), (0, 0, 0), (0.8, 0.52, 0.76), 'rk_alp_laranja'))
    out.append(_pp(C, 'RK_Lanterna', 'Cilindro', (0, 0.58, 0.34), (70, 0, 0), (0.1, 0.06, 0.1), 'rk_luz_am'))
    out.append(_pp(T, 'RK_Mochila', 'CaixaRedonda', (0, 0.15, -0.25), (0, 0, 0), (0.4, 0.5, 0.2), 'rk_alp_laranja', 0.4))
    for k in range(10):   # corda enrolada ao ombro
        t = k / 9.0
        out.append(_pp(T, 'RK_Corda%d' % k, 'Esfera', (0.2 - t * 0.4, 0.36 - t * 0.4, 0.18 - _rm.sin(t * _rm.pi) * -0.01), (0, 0, 0), (0.04, 0.04, 0.04), 'rk_corda'))
    return out


_skin(65, 20, 'HelderAlpinista', 'Hélder Alpinista', recor=[(r'.*', 'he_polo', 'rk_alp_laranja'), (r'.*', 'he_polo_gola', 'rk_alp_laranja'), (r'.*', 'he_calca', 'rk_neopreno'), (r'^(Braco|Antebraco)', 'he_pele', 'rk_alp_laranja')],
      troca=[(r'^(HD_|RK_)', 'hd_ski(_branco|_gomo)?', 'rk_alp_laranja'), (r'^(HD_|RK_)', 'hd_hd_ski_esc', 'rk_alp_laranja'), (r'^(HD_|RK_)', 'hd_ski_calca|hd_hd_ski_calca_esc', 'rk_neopreno')],
      tirar=r'^(HD_(Ski|SkiFixacao|SkiPonta|OculosSki|LenteSki)|RK_(FitaPasse|PasseSki|PasseFaixa))', extra=_alpinista)

# ---- ESPECTRO: Luz e Rubro
M('rk_luz_armadura', '#fff6dc', '#d6b25a', 0.85, 0.6); M('rk_luz_runa', '#fff0a0', None, 0.6, 0, '#ffe066', 2.2); M('rk_luz_capa', '#ffffff', '#e8dcc0', 0.3)
M('rk_rubro_armadura', '#3a0f14', '#0d0204', 0.85, 0.5); M('rk_rubro_runa', '#ff3a3a', None, 0.6, 0, '#ff1a1a', 2.4); M('rk_rubro_capa', '#8a0f18', '#2a0306', 0.3)
for _c, _fn, _n, (a, r, cp, pr) in ((66, 'EspectroLuz', 'Espectro de Luz', ('rk_luz_armadura', 'rk_luz_runa', 'rk_luz_capa', 'rk_luz_capa')),
                                    (67, 'EspectroRubro', 'Espectro Rubro', ('rk_rubro_armadura', 'rk_rubro_runa', 'rk_rubro_capa', 'rk_rubro_armadura'))):
    _skin(_c, 21, _fn, _n, recor=[(r'.*', 'es_armadura', a), (r'.*', 'es_runa', r), (r'.*', 'es_capa', cp), (r'.*', 'es_preto', pr), (r'.*', 'es_olho', r)],
          troca=[(r'^(RK_|HD_)', 'rk_runa', r), (r'^(RK_|HD_)', 'es_runa', r), (r'^(RK_|HD_)', 'rk_corrente_esc', a), (r'^HD_', 'hd_es_armadura_esc', a)])

# ---- CRIA DO RIO: Carnaval
M('rk_lantejoula', '#ffcf2a', '#ff6a00', 0.95, 0.6); M('rk_pena_carnaval', '#ff3fa8', '#8a1aff', 0.4); M('rk_pena_verde', '#1fe07a', '#0a8a6a', 0.4)


def _carnaval(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); T = m.get('T'); out = []
    for k in range(9):   # cocar de penas
        a = -60 + k * 15
        out.append(_pp(C, 'RK_Pena%d' % k, 'CaixaRedonda', (_rm.sin(_rm.radians(a)) * 0.3, 0.72 + _rm.cos(_rm.radians(a)) * 0.08, -0.12), (0, 0, -a), (0.07, 0.42, 0.02), ('rk_pena_carnaval', 'rk_pena_verde', 'rk_lantejoula')[k % 3], 0.5))
    out.append(_pp(C, 'RK_Tiara', 'Cilindro', (0, 0.57, -0.02), (-8, 0, 0), (0.8, 0.06, 0.76), 'rk_lantejoula'))
    out += _fio(T, 'RK_Colar', 'rk_pena_carnaval', 13, 0.17, 0.39, 0.12, 0.165, tam=0.04)
    return out


_skin(68, 22, 'CriaCarnaval', 'Cria Carnaval', recor=[(r'^(Camisola|Manga[ED])$', 'cr_vermelho', 'rk_lantejoula'), (r'^(Risca\d|Gola|MangaRisca[ED])$', 'cr_preto', 'rk_pena_carnaval'),
      (r'^(Calcao[ED]|Anca)$', 'cr_preto', 'rk_pena_verde')], remover=r'^(Bone|BoneFrente|Pala|BoneBotao)$', extra=_carnaval)

# ---- MENTELISA: Grito e Pop Art
M('rk_grito_ceu', '#ff8a2a', '#2a3f8a', 0.2); M('rk_grito_pele', '#e8d9a0', None, 0.3); M('rk_grito_roupa', '#2a2620', '#0a0806', 0.3)
M('rk_pop_amarelo', '#ffe600', None, 0.3); M('rk_pop_azul', '#1aa3ff', None, 0.3); M('rk_pop_verm', '#ff2a3a', None, 0.3); M('rk_pop_ponto', '#ff7fa8', None, 0.3)


def _grito(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_BocaGrito', 'Esfera', (0, 0.2, 0.3), (0, 0, 0), (0.1, 0.16, 0.06), 'boca'))
    for s_ in (-1, 1):
        out += _na_mao(m, 'E' if s_ < 0 else 'D', [])
    return out


_skin(69, 25, 'MentelisaGrito', 'Mentelisa Grito', recor=[(r'.*', 'ml_tela', 'rk_grito_ceu'), (r'.*', 'ml_pele', 'rk_grito_pele'), (r'.*', 'ml_vestido', 'rk_grito_roupa'), (r'.*', 'ml_cabelo', 'rk_grito_pele'),
      (r'.*', 'ml_manga', 'rk_grito_roupa'), (r'.*', 'ml_veu', 'rk_grito_roupa')], remover=r'^(Sorriso|Boca)$', extra=_grito)


def _pop(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for i in range(5):
        for j in range(5):
            out.append(_pp(T, 'RK_PontoPop', 'Cilindro', (-0.3 + i * 0.15, -0.2 + j * 0.18, -0.225), (90, 0, 0), (0.06, 0.005, 0.06), 'rk_pop_ponto'))
    return out


_skin(70, 25, 'MentelisaPop', 'Mentelisa Pop Art', recor=[(r'.*', 'ml_tela', 'rk_pop_amarelo'), (r'.*', 'ml_vestido', 'rk_pop_azul'), (r'.*', 'ml_cabelo', 'rk_pop_verm'), (r'.*', 'ml_moldura', 'rk_preto_liso'),
      (r'.*', 'ml_moldura_esc', 'rk_preto_liso'), (r'.*', 'ml_manga', 'rk_pop_azul'), (r'.*', 'ml_veu', 'rk_pop_verm')], troca=[(r'^RK_(Canto|Folha|Placa)', 'hd_ouro', 'rk_preto_liso')], extra=_pop)

# ---- DRAGÃO AZUL: Vermelho e Esqueleto
M('rk_dr_verm', '#e3242b', '#7a0a10', 0.55); M('rk_dr_verm_barriga', '#ffc04a', '#d97a12', 0.5); M('rk_dr_membrana_v', '#ff6a3a', None, 0.4)
_skin(71, 26, 'DragaoVermelho', 'Dragão Vermelho', recor=[(r'.*', 'dr_azul', 'rk_dr_verm'), (r'.*', 'dr_azul_esc', 'rk_dr_verm'), (r'.*', 'dr_barriga', 'rk_dr_verm_barriga'), (r'.*', 'hd_dr_membrana', 'rk_dr_membrana_v')],
      troca=[(r'.*', 'hd_dr_membrana', 'rk_dr_membrana_v'), (r'^RK_(Bigode|Crista)', '.*', 'rk_dr_verm_barriga')])
_skin(72, 26, 'DragaoEsqueleto', 'Dragão Esqueleto', recor=[(r'.*', 'dr_azul', 'rk_osso'), (r'.*', 'dr_azul_esc', 'rk_osso_esc'), (r'.*', 'dr_barriga', 'rk_osso_esc'), (r'.*', 'hd_dr_membrana', 'rk_grito_roupa'),
      (r'.*', 'dr_olho', 'rk_rubro_runa')], troca=[(r'.*', 'hd_dr_membrana', 'rk_grito_roupa'), (r'^RK_(Bigode|Crista)', '.*', 'rk_osso'), (r'^RK_AnelChifre', '.*', 'rk_osso_esc')])

# ---- GAVIÃO: Polícia e Ninja
M('rk_policia', '#1d2a5c', '#0a1130', 0.4); M('rk_ninja', '#1f1f24', '#050506', 0.3)


def _policia(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_BonePolicia', 'Cilindro', (0, 0.68, -0.03), (-8, 0, 0), (0.7, 0.16, 0.68), 'rk_policia'))
    out.append(_pp(C, 'RK_BonePoliciaPala', 'CaixaRedonda', (0, 0.62, 0.32), (12, 0, 0), (0.4, 0.03, 0.2), 'rk_preto_liso', 0.3))
    out += _estrela(C, 'RK_Insignia', (0, 0.7, 0.34), 0.06, 'hd_ouro')
    out += _estrela(T, 'RK_Crachá', (-0.15, 0.27, 0.225), 0.07, 'hd_ouro')
    return out


_skin(73, 27, 'GaviaoPolicia', 'Gavião Polícia', recor=[(r'.*', 'gv_blusao', 'rk_policia'), (r'.*', 'gv_blusao_esc', 'rk_policia'), (r'.*', 'gv_cachecol', 'rk_policia')],
      remover=r'^(OculosFita|Oculos\w*|Lente\w*)$', tirar=r'^RK_(Asa|AsaCentro)', extra=_policia)


def _ninja(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_FaixaNinja', 'Cilindro', (0, 0.5, 0), (-6, 0, 0), (0.72, 0.08, 0.7), 'rk_natal_verm'))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_FaixaPonta', 'CaixaRedonda', (s_ * 0.06, 0.42, -0.36), (20, 0, s_ * 20), (0.06, 0.22, 0.02), 'rk_natal_verm', 0.4))
    out.append(_pp(m.get('T'), 'RK_Katana', 'CaixaRedonda', (0, 0.15, -0.25), (0, 0, 35), (0.04, 0.8, 0.03), 'hd_prata', 0.3))
    return out


_skin(74, 27, 'GaviaoNinja', 'Gavião Ninja', recor=[(r'.*', 'gv_blusao', 'rk_ninja'), (r'.*', 'gv_blusao_esc', 'rk_ninja'), (r'.*', 'gv_cachecol', 'rk_ninja'), (r'.*', 'gv_castanho', 'rk_ninja')],
      remover=r'^(OculosFita|Oculos\w*|Lente\w*)$', tirar=r'^RK_(Asa|AsaCentro|Platina|BotaoPlatina|Cinto|Fivela)', extra=_ninja)

# ---- COXINHA: Pastel de Bacalhau e Dourada
M('rk_bacalhau', '#d99a4a', '#7a4a1a', 0.3); M('rk_coxinha_ouro', '#ffe68a', '#e0a020', 0.9, 0.55)
_skin(75, 28, 'PastelBacalhau', 'Pastel de Bacalhau', recor=[(r'.*', 'cx_massa', 'rk_bacalhau'), (r'.*', 'cx_massa_esc', 'rk_bacalhau')],
      remover=r'^(Gota([2-9]|10)|DentadaFrango|Bico|Grao\d+|Fiapo\d+|Rebordo\d+|Catupiry|Escorre\d|Pingo\d)$', tirar=r'^(RK_Ralado|HD_|Gota([2-9]|10)$|Bico|Grao\d+|Fiapo\d+|Rebordo\d+|DentadaFrango)',
      extra=lambda gr, pa: [_pp(_gt(gr)['Cabeca'], 'RK_Pastel', 'Esfera', (0, -0.08, -0.02), (0, 0, 0), (0.86, 0.6, 0.66), 'rk_bacalhau')] +
      [_pp(_gt(gr)['Cabeca'], 'RK_Crosta%d' % k, 'Esfera', (_rm.cos(k * 0.9) * 0.38, -0.08 + _rm.sin(k * 1.7) * 0.2, -0.15 - abs(_rm.sin(k * 0.9)) * 0.1), (0, 0, 0), (0.08, 0.05, 0.08), 'rk_nata_queimado') for k in range(10)])
# 21/12: a "Coxinha Dourada" repetia a variante dourada — passa a COXINHA BRIGADEIRO (casca de chocolate, granulado colorido,
# recheio de brigadeiro). O ficheiro continua "CoxinhaDourada" para não estragar saves/cartas.
M('rk_brig_choco', '#5a321c', '#2a140a', 0.55); M('rk_brig_choco_esc', '#3e2010', '#1a0b04', 0.5); M('rk_brig_recheio', '#7a4426', '#4a2412', 0.7)
M('rk_gran_rosa', '#ff6fb1', None, 0.5); M('rk_gran_amarelo', '#ffe14a', None, 0.5); M('rk_gran_azul', '#4fb6ff', None, 0.5); M('rk_gran_verde', '#5fe07a', None, 0.5)
_skin(76, 28, 'CoxinhaDourada', 'Coxinha Brigadeiro',
      recor=[(r'.*', 'cx_massa', 'rk_brig_choco'), (r'.*', 'cx_massa_esc', 'rk_brig_choco_esc'), (r'.*', 'cx_frango', 'rk_brig_recheio'), (r'.*', 'cx_crosta', 'rk_brig_choco_esc'), (r'.*', 'cx_pao_claro', 'rk_brig_recheio')],
      troca=[(r'^RK_Ralado\d*[0369]$', '.*', 'rk_gran_rosa'), (r'^RK_Ralado\d*[147]$', '.*', 'rk_gran_amarelo'), (r'^RK_Ralado\d*[25]$', '.*', 'rk_gran_azul'), (r'^RK_Ralado\d*[8]$', '.*', 'rk_gran_verde'),
             (r'.*', 'cx_massa_esc|hd_cx_massa_esc', 'rk_brig_choco_esc'), (r'.*', 'cx_massa', 'rk_brig_choco'), (r'.*', 'cx_frango|cx_catupiry|hd_cx_pao_claro|cx_pao_claro', 'rk_brig_recheio'),
             (r'.*', 'hd_cx_crosta|cx_crosta', 'rk_brig_choco_esc')])

# ---- PAULA: Graffiti e Basquetebolista
M('rk_graf_casaco', '#ff3fa8', '#8a1aff', 0.35); M('rk_spray', '#30e0ff', '#0a7aa8', 0.8, 0.6)
M('rk_basket', '#ff7a1e', '#b8420a', 0.35); M('rk_basket_risca', '#ffffff', None, 0.35); M('rk_bola', '#e8641a', '#9c3a0a', 0.3)


def _graffiti(gr, pa):
    m = _gt(gr); out = []
    out += _na_mao(m, 'D', [('RK_Spray', 'Cilindro', (0, -0.2, 0.06), (0, 0, 0), (0.07, 0.13, 0.07), 'rk_spray'), ('RK_SprayTampa', 'Cilindro', (0, -0.12, 0.06), (0, 0, 0), (0.04, 0.03, 0.04), 'rk_preto_liso')])
    for k, (x, y, c) in enumerate(((-0.12, 0.25, 'rk_spray'), (0.1, 0.05, 'rk_neon_rosa'), (-0.05, -0.02, 'rk_lantejoula'))):
        out.append(_pp(m['T'], 'RK_Tinta%d' % k, 'Esfera', (x, y, 0.17), (0, 0, 0), (0.08, 0.05, 0.02), c))
    return out


_skin(77, 29, 'PaulaGraffiti', 'Paula Graffiti', recor=[(r'.*', 'paulo_tshirt', 'rk_graf_casaco')], remover=r'^Estampa$', extra=_graffiti)


def _basket(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    out.append(_pp(T, 'RK_Numero', 'CaixaRedonda', (0, 0.15, 0.17), (0, 0, 0), (0.12, 0.16, 0.01), 'rk_basket_risca', 0.3))
    out += _na_mao(m, 'E', [('RK_Bola', 'Esfera', (0, -0.22, 0.12), (0, 0, 0), (0.24, 0.24, 0.24), 'rk_bola'),
                            ('RK_BolaRisca', 'Cilindro', (0, -0.22, 0.12), (0, 0, 0), (0.245, 0.01, 0.245), 'rk_preto_liso')])
    return out


_skin(78, 29, 'PaulaBasket', 'Paula Basquetebolista', recor=[(r'.*', 'paulo_tshirt', 'rk_basket')], remover=r'^Estampa$', extra=_basket)

# ---- MEI VOX: Halloween;  RUI TURBO: Rali
M('rk_mv_hallo', '#ff8a1e', '#a8400a', 0.4); M('rk_mv_roxo', '#5a2a8a', '#1a0a2e', 0.4)


def _mei_hallo(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_OrelhaGato', 'Cone', (s_ * 0.24, 0.66, -0.02), (0, 0, s_ * -20), (0.16, 0.2, 0.08), 'rk_mv_roxo'))
    out.append(_pp(m['T'], 'RK_Abobora', 'Esfera', (0.15, 0.05, 0.17), (0, 0, 0), (0.1, 0.08, 0.04), 'rk_mv_hallo'))
    return out


_skin(79, 30, 'MeiHalloween', 'Mei Halloween', recor=[(r'.*', 'mv_cabelo', 'rk_mv_hallo'), (r'.*', 'mv_top', 'rk_mv_roxo'), (r'.*', 'mv_saia', 'rk_mv_roxo')],
      troca=[(r'^RK_', 'rk_led_ciano', 'rk_mv_hallo')], tirar=r'^RK_Nota', extra=_mei_hallo)
M('rk_lama_rali', '#7a5a32', None, 0.15)


M('rk_rali_branco', '#f6f7fa', '#cdd3de', 0.45); M('rk_rali_azul', '#1f4fd8', '#0c2470', 0.45); M('rk_rali_ceu', '#57b8ff', '#1f7fd8', 0.45)
M('rk_rali_cinza', '#3a3f4a', '#14171c', 0.5)


def _rali(gr, pa):
    # 21/12: o Rali era igual ao Rui Turbo (fato vermelho). Agora: fato BRANCO de rali com riscas azul/azul-céu,
    # luvas e botas cinzentas, capacete branco aberto com risca azul e lama espalhada (lama a mais nas pernas).
    m = _gt(gr); T = m.get('T'); out = []
    rnd = _rr.Random(80)
    for k in range(14):
        em_t = k < 7
        out.append(_pp(T if em_t else 'raiz', 'RK_Lama%d' % k, 'Esfera', (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.05, 0.3) if em_t else rnd.uniform(0.5, 0.62), 0.165 if em_t else 0.16), (0, 0, 0), (rnd.uniform(0.05, 0.09), 0.045, 0.02), 'rk_lama_rali'))
    for s_ in (-1, 1):   # riscas largas na diagonal do peito
        out.append(_pp(T, 'RK_RiscaRali', 'CaixaRedonda', (s_ * 0.05, 0.17, 0.168), (0, 0, s_ * -18), (0.06, 0.5, 0.01), 'rk_rali_azul', 0.3))
        out.append(_pp(T, 'RK_RiscaRaliCeu', 'CaixaRedonda', (s_ * 0.11, 0.15, 0.168), (0, 0, s_ * -18), (0.03, 0.46, 0.01), 'rk_rali_ceu', 0.3))
    out.append(_pp(m['Cabeca'], 'RK_CapaceteRali', 'Esfera', (0, 0.46, -0.1), (0, 0, 0), (0.84, 0.74, 0.72), 'rk_rali_branco'))
    out.append(_pp(m['Cabeca'], 'RK_CapaceteRisca', 'Esfera', (0, 0.465, -0.1), (0, 0, 0), (0.16, 0.755, 0.735), 'rk_rali_azul'))
    out.append(_pp(m['Cabeca'], 'RK_ViseiraRali', 'CaixaRedonda', (0, 0.66, 0.2), (-40, 0, 0), (0.5, 0.14, 0.05), 'rk_rali_ceu', 0.4))
    return out


_skin(80, 31, 'RuiRali', 'Rui Rali', remover=r'^(Bone|Pala|BoneLogo|BoneBotao)$',
      recor=[(r'.*', 'rt_fato', 'rk_rali_branco'), (r'.*', 'rt_fato_esc', 'rk_rali_azul'), (r'.*', 'rt_risca', 'rk_rali_azul'), (r'.*', 'rt_luva', 'rk_rali_cinza'), (r'.*', 'rt_bota', 'rk_rali_cinza')],
      troca=[(r'^(HD_|RK_)', 'hd_rt_fato_esc|hd_hd_rt_fato_esc', 'rk_rali_azul'), (r'^(HD_|RK_)', 'hd_rt_bota_esc|hd_hd_rt_bota_esc', 'rk_rali_cinza')],
      tirar=r'^RK_(Xadrez|Nos)', extra=_rali)

# ---- skins dos 5 novos
M('rk_bata', '#ffffff', '#dfe6ee', 0.3); M('rk_estetoscopio', '#2a2a30', None, 0.5); M('rk_havaiana', '#ff5a8a', '#e0306a', 0.35); M('rk_boia', '#ffe14a', None, 0.6)


def _doutor_bata(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Bata', 'CaixaRedonda', (s_ * 0.17, 0.1, 0.012), (0, 0, 0), (0.22, 0.62, 0.36), 'rk_bata', 0.4))
    out.append(_pp(T, 'RK_BataCostas', 'CaixaRedonda', (0, 0.1, -0.03), (0, 0, 0), (0.56, 0.62, 0.3), 'rk_bata', 0.4))
    out += _fio(T, 'RK_Estetoscopio', 'rk_estetoscopio', 13, 0.12, 0.39, 0.22, 0.175, tam=0.025)
    out.append(_pp(T, 'RK_EstetoscopioDisco', 'Cilindro', (0, 0.15, 0.2), (90, 0, 0), (0.06, 0.02, 0.06), 'hd_prata'))
    return out


_skin(81, 34, 'DoutorBata', 'Doutor de Bata', recor=[(r'.*', 'vi_calca', 'rk_policia')], tirar=r'^RK_(Corrente|Pendente)', extra=_doutor_bata)
_skin(82, 34, 'DoutorPraia', 'Doutor Praia', recor=[(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', 'rk_havaiana'), (r'^Perna[ED]$', 'vi_calca', 'rk_copa_azul')],
      troca=[(r'^RK_Meia', '.*', 'rk_amarelo_pele')],
      extra=lambda gr, pa: [_pp('raiz', 'RK_Boia', 'Cilindro', (0, 0.6, 0), (0, 0, 0), (0.62, 0.1, 0.48), 'rk_boia')] +
      [_pp(_gt(gr)['T'], 'RK_Flor%d' % k, 'Esfera', ((-0.15, 0.1, -0.05)[k], (0.25, 0.05, 0.12)[k], 0.17), (0, 0, 0), (0.06, 0.06, 0.02), 'rk_boia') for k in range(3)])
M('rk_skate', '#3a2a1e', None, 0.4); M('rk_skate_baixo', '#ff7a1e', '#e0305a', 0.5); M('rk_skate_roda', '#ffe14a', None, 0.6); M('rk_capuz_sk', '#5a6a7a', '#2a3440', 0.3); M('rk_sombrero', '#e8c46a', '#a87a2a', 0.3); M('rk_mariachi', '#1a1a1e', '#050506', 0.4)


def _skater(gr, pa):
    # 21/12: skate novo nas costas — tábua de baixo colorida, lixa preta virada para as costas, 2 eixos prateados e 4 rodas
    m = _gt(gr); T = m.get('T'); out = []
    rz = 14; a = _rm.radians(rz)
    ux, uy = -_rm.sin(a), _rm.cos(a)          # direção do comprimento da tábua
    cx, cy, cz = 0.02, 0.06, -0.255
    out.append(_pp(T, 'RK_Skate', 'CaixaRedonda', (cx, cy, cz), (0, 0, rz), (0.22, 0.72, 0.03), 'rk_skate_baixo', 0.9))
    out.append(_pp(T, 'RK_SkateLixa', 'CaixaRedonda', (cx, cy, cz + 0.017), (0, 0, rz), (0.205, 0.7, 0.008), 'rk_preto_liso', 0.9))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_SkateBico', 'CaixaRedonda', (cx + ux * s_ * 0.39, cy + uy * s_ * 0.39, cz - 0.02), (s_ * 22, 0, rz), (0.2, 0.1, 0.028), 'rk_skate_baixo', 0.9))
        ex, ey = cx + ux * s_ * 0.24, cy + uy * s_ * 0.24
        out.append(_pp(T, 'RK_SkateEixo', 'CaixaRedonda', (ex, ey, cz - 0.04), (0, 0, rz), (0.2, 0.04, 0.04), 'hd_prata', 0.5))
        for r_ in (-1, 1):
            out.append(_pp(T, 'RK_SkateRoda', 'Cilindro', (ex + _rm.cos(a) * r_ * 0.11, ey + _rm.sin(a) * r_ * 0.11, cz - 0.06), (0, 0, rz + 90), (0.07, 0.025, 0.07), 'rk_skate_roda'))
    out.append(_pp(T, 'RK_Capuz', 'CaixaRedonda', (0, 0.39, -0.14), (0, 0, 0), (0.42, 0.16, 0.2), 'rk_capuz_sk', 0.5))
    return out


_skin(83, 35, 'PrepucioSkater', 'Prepúcio Skater', recor=[(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', 'rk_capuz_sk'), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', 'rk_capuz_sk')], extra=_skater)


def _mariachi(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_SombreroAba', 'Cilindro', (0, 0.74, -0.03), (-4, 0, 0), (1.3, 0.04, 1.25), 'rk_sombrero'))
    out.append(_pp(C, 'RK_SombreroCopa', 'Cone', (0, 0.74, -0.03), (0, 0, 0), (0.56, 0.38, 0.54), 'rk_sombrero'))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Bordado', 'CaixaRedonda', (s_ * 0.17, 0.2, 0.17), (0, 0, 0), (0.05, 0.36, 0.01), 'hd_ouro', 0.3))
    out.append(_pp(T, 'RK_LacoMariachi', 'Esfera', (0, 0.37, 0.16), (0, 0, 0), (0.12, 0.05, 0.04), 'rk_natal_verm'))
    return out


_skin(84, 35, 'PrepucioMariachi', 'Prepúcio Mariachi', recor=[(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', 'rk_mariachi'), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', 'rk_mariachi'), (r'.*', 'vi_calca', 'rk_mariachi')],
      remover=r'^RK_TopoPlano$', tirar=r'^RK_(TopoPlano|Meia)', extra=_mariachi)
M('rk_toga', '#ffffff', '#e2dccb', 0.3); M('rk_capa_imp', '#7a1a8a', '#300838', 0.4); M('rk_louros', '#f3c84a', '#b8861a', 0.85, 0.8); M('rk_sombrio', '#1d1a22', '#050407', 0.5)


def _imperador(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_CapaImp', 'CaixaRedonda', (0, 0.0, -0.2), (6, 0, 0), (0.6, 0.86, 0.05), 'rk_capa_imp', 0.3))
    for s_ in (-1, 1):
        for k in range(5):   # coroa de louros
            a = 30 + k * 25
            out.append(_pp(C, 'RK_Louro', 'Esfera', (s_ * _rm.sin(_rm.radians(a)) * 0.38, 0.6, _rm.cos(_rm.radians(a)) * 0.35), (0, s_ * a, 30), (0.06, 0.03, 0.1), 'rk_louros'))
    out.append(_pp(T, 'RK_Faixa', 'CaixaRedonda', (0, 0.15, 0.165), (0, 0, 35), (0.12, 0.6, 0.02), 'rk_capa_imp', 0.3))
    return out


_skin(85, 36, 'AurelioImperador', 'Aurélio Imperador', recor=[(r'^(TroncoRoupa|Gola|Manga[ED])$', 'vi_tshirt', 'rk_toga'), (r'.*', 'vi_calca', 'rk_toga')], extra=_imperador)
_skin(86, 36, 'AurelioSombrio', 'Aurélio Sombrio', recor=[(r'^(TroncoRoupa|Gola|Manga[ED]|Braco[ED]|Antebraco[ED])$', 'vi_(tshirt|pele)', 'rk_sombrio'), (r'.*', 'vi_calca', 'rk_sombrio'), (r'^Sapato', '.*', 'rk_sombrio')],
      troca=[(r'^RK_(Aura|AuraPe)', '.*', 'rk_runa'), (r'^RK_FioOuro', '.*', 'hd_prata'), (r'^RK_Gola$', '.*', 'rk_sombrio')])
M('rk_cripto_casaco', '#2b3a55', '#101827', 0.3); M('rk_cripto_moeda', '#ffb21a', '#d97a00', 0.85, 0.9); M('rk_ecra_verde', '#2aff7a', None, 0.6, 0, '#12e85a', 1.8)


# 21/12: Francisco Cripto melhorado — hoodie laranja com capuz, colete puffer preto brilhante por cima, moeda de ouro grande
# ao peito, telemóvel com velas verdes a subir e relógio de ouro
M('rk_cripto_laranja', '#ff8a1e', '#c2500a', 0.3); M('rk_cripto_colete', '#22232a', '#050507', 0.85); M('rk_vela_verde', '#2bff7a', None, 0.6, 0, '#1aff6a', 1.6)


def _cripto(gr, pa):
    m = _gt(gr); T = m.get('T'); out = []
    for k in range(4):
        out.append(_pp(T, 'RK_GomoCripto%d' % k, 'CaixaRedonda', (0, 0.0 + k * 0.105, 0), (0, 0, 0), (0.56, 0.125, 0.37), 'rk_cripto_colete', 0.6))
    out.append(_pp(T, 'RK_FechoMeio', 'CaixaRedonda', (0, 0.17, 0.19), (0, 0, 0), (0.016, 0.38, 0.01), 'hd_ouro', 0.2))
    out.append(_pp(T, 'RK_Capuz', 'Esfera', (0, 0.38, -0.16), (0, 0, 0), (0.34, 0.2, 0.18), 'rk_cripto_laranja'))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_Cordao', 'Cilindro', (s_ * 0.05, 0.3, 0.182), (0, 0, 0), (0.012, 0.07, 0.012), 'rk_branco_tecido'))
    out += _fio(T, 'RK_FioCripto', 'hd_ouro', 11, 0.09, 0.39, 0.15, 0.2, tam=0.022)
    out.append(_pp(T, 'RK_MoedaCripto', 'Cilindro', (0, 0.21, 0.205), (90, 0, 0), (0.13, 0.025, 0.13), 'hd_ouro'))
    for k in range(2):   # símbolo inventado: "C" com duas barras
        out.append(_pp(T, 'RK_MoedaBarra%d' % k, 'CaixaRedonda', (-0.012 + k * 0.024, 0.21, 0.222), (0, 0, 0), (0.01, 0.09, 0.006), 'rk_cripto_casaco', 0.2))
    out += _na_mao(m, 'D', [('RK_Telemovel', 'CaixaRedonda', (0, -0.2, 0.09), (-20, 0, 0), (0.1, 0.18, 0.02), 'rk_preto_liso', 0.3)] +
                          [('RK_Vela%d' % k, 'CaixaRedonda', (-0.025 + k * 0.025, -0.24 + k * 0.03, 0.102 - k * 0.011), (-20, 0, 0), (0.014, 0.04 + k * 0.015, 0.005), 'rk_vela_verde', 0.2) for k in range(3)])
    out += _na_mao(m, 'E', [('RK_RelogioOuro', 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.15, 0.035, 0.15), 'hd_ouro')])
    return out


_skin(87, 37, 'FranciscoCripto', 'Francisco Cripto', recor=[(r'.*', 'vi_tshirt', 'rk_cripto_laranja'), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', 'rk_cripto_laranja')], tirar=r'^RK_(GolaRedonda|Relogio\w*)', extra=_cripto)
M('rk_camisola_natal', '#c8202a', '#7a0a10', 0.25)


def _francisco_natal(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = _gorro_natal(C, 0.68)
    for k in range(7):   # faixa de flocos na camisola
        out += _estrela(T, 'RK_FlocoNatal%d_' % k, (-0.21 + k * 0.07, 0.12, 0.165), 0.035, 'rk_natal_branco', 0.006)
    out.append(_pp(T, 'RK_FaixaNatal', 'CaixaRedonda', (0, 0.12, 0.155), (0, 0, 0), (0.5, 0.07, 0.01), 'rk_natal_verde', 0.2))
    return out


_skin(88, 37, 'FranciscoNatal', 'Francisco Natal', recor=[(r'.*', 'vi_tshirt', 'rk_camisola_natal'), (r'^(Braco|Antebraco)[ED]$', 'vi_pele', 'rk_camisola_natal')],
      troca=[(r'^RK_(Punho|GolaRedonda)$', '.*', 'rk_natal_branco')], tirar=r'^RK_(Mecha\d|Franja)', extra=_francisco_natal)
M('rk_yu_casaco', '#e8e1d4', '#b3a68f', 0.3); M('rk_yu_cachecol', '#ff6a8a', '#c23a5a', 0.25); M('rk_cardigan', '#b48ac9', '#6a4a7e', 0.25); M('rk_livro', '#2a5f8a', None, 0.4)


def _yumi_inverno(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'RK_CachecolYu', 'Cilindro', (0, 0.38, 0.01), (6, 0, 0), (0.32, 0.08, 0.3), 'rk_yu_cachecol'))
    out.append(_pp(T, 'RK_CachecolPontaYu', 'CaixaRedonda', (0.08, 0.2, 0.18), (4, 0, -4), (0.1, 0.3, 0.035), 'rk_yu_cachecol', 0.35))
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_ProtetorOrelha', 'Esfera', (s_ * 0.37, 0.32, -0.01), (0, 0, 0), (0.14, 0.16, 0.16), 'rk_branco_tecido'))
    out.append(_pp(C, 'RK_ArcoOrelhas', 'Cilindro', (0, 0.36, -0.01), (0, 0, 90), (0.08, 0.38, 0.08), 'rk_yu_cachecol'))
    return out


_skin(89, 38, 'YumiInverno', 'Yumi Inverno', troca=[(r'^RK_(Blazer|BlazerCostas)$', '.*', 'rk_yu_casaco')],
      recor=[(r'^(Manga[ED]|Braco[ED]|Antebraco[ED])$', '.*', 'rk_yu_casaco')], extra=_yumi_inverno)


def _yumi_leitura(gr, pa):
    m = _gt(gr); C = m.get('Cabeca'); out = []
    out += _oculos_redondos(C, 'rk_lente_vidro', 'hd_ouro', y=0.36, z=0.33, r=0.14)
    out += _na_mao(m, 'E', [('RK_Livro', 'CaixaRedonda', (0, -0.2, 0.1), (0, 0, 0), (0.05, 0.22, 0.17), 'rk_livro', 0.2),
                            ('RK_LivroPaginas', 'CaixaRedonda', (0.004, -0.2, 0.1), (0, 0, 0), (0.054, 0.2, 0.15), 'rk_creme', 0.2)])
    return out


novos['rk_lente_vidro'] = dict(cor='#cfe8ff', liso=0.95, metal=0.1, em=None, emi=0, tex=None, rec=False)
_skin(90, 38, 'YumiLeitura', 'Yumi Clube de Leitura', troca=[(r'^RK_', 'rk_yu_cabelo', 'rk_fm_cabelo'), (r'^RK_(Blazer|BlazerCostas)$', '.*', 'rk_cardigan'), (r'^RK_(LacoPeito|LacoFita|LacoPeitoNo)', '.*', 'rk_livro')],
      recor=[(r'^(Manga[ED]|Braco[ED]|Antebraco[ED])$', '.*', 'rk_cardigan'), (r'.*', 'vi_cabelo', 'rk_au_cabelo')],
      extra=_yumi_leitura)
