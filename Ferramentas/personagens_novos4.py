# 24/12/2026: MAKENE (91), VAZ. (92), TIAGO (93) e DYAZE PRESO (94). Executado no fim do personagens_remake.py (usa as mesmas ajudas).
# Colegas do Augusto, feitos à mão a partir das fotos dele (as fotos NÃO estão no repositório). Equipamentos sem marcas nem patrocínios.
RK_NOVOS.update({91: ('Makene', 'Makene'), 92: ('Vaz', 'Vaz.'), 93: ('Tiago', 'Tiago'), 94: ('DyazePreso', 'Dyaze Preso')})
for _c in (91, 92, 93, 94): RK_BASE_DE[_c] = 18
M('rk_mk_pele', '#7c4c33', None, 0.4); M('rk_mk_cabelo', '#2a211d', '#0b0807', 0.3); M('rk_mk_fade', '#4a3024', None, 0.3); M('rk_mk_polo', '#2b3a5c', '#141d36', 0.25); M('rk_mk_gola', '#1c2744', None, 0.25)
M('rk_mk_calca', '#d3c4a4', '#9c8c6c', 0.25); M('rk_mk_tenis', '#22304a', '#0f1728', 0.4); M('rk_mk_labio', '#a8605a', None, 0.5); M('rk_mk_tele', '#1f7a3e', None, 0.7)
M('rk_vz_pele', '#e6b592', None, 0.4); M('rk_vz_cabelo', '#7a5232', '#33200f', 0.45); M('rk_vz_branco', '#fbfbfd', '#d4d9e4', 0.35); M('rk_vz_verde', '#12a35a', '#0a6a3a', 0.35); M('rk_vz_bota', '#1c1c22', '#050507', 0.7)
M('rk_tg_pele', '#d6a17e', None, 0.4); M('rk_tg_cabelo', '#2c2321', '#0c0908', 0.35); M('rk_tg_amarelo', '#ffe326', '#d9b400', 0.35); M('rk_tg_preto', '#1c1c20', '#08080a', 0.35); M('rk_tg_tenis', '#eceaf0', '#b9b6c2', 0.45)
M('rk_bola_branca', '#f4f4f0', None, 0.6); M('rk_bola_cor', '#e8386a', None, 0.6); M('rk_bola_am', '#ffb41e', None, 0.6)
M('rk_dy_pele', '#b98d78', None, 0.4); M('rk_dy_cabelo', '#4a3020', '#1a0e07', 0.55); M('rk_dy_fato', '#2c2628', '#0c0a0b', 0.2); M('rk_dy_cinza', '#5c5450', '#2e2927', 0.15); M('rk_dy_ferro', '#6a6660', '#34302c', 0.55, 0.85)
M('rk_dy_brasa', '#ff7a1e', None, 0.6, 0, '#ff5a10', 2.6); M('rk_dy_brasa2', '#ffc23a', None, 0.6, 0, '#ffb020', 2.8); M('rk_dy_ferrugem', '#7a4326', '#3a1c0e', 0.35, 0.5)


def _caracois(C, mat, sem, n, raio, cy, topo, tam, frente=0.8, baixo=0.42):
    """cabelo encaracolado: bolinhas espalhadas em cúpula"""
    o = []; rnd = _rr.Random(sem); k = 0; t = 0
    while k < n and t < n * 6:
        t += 1; u = rnd.uniform(0, 2 * _rm.pi); dy = rnd.uniform(baixo, 0.98); rr_ = _rm.sqrt(1 - dy * dy); dx, dz = rr_ * _rm.cos(u), rr_ * _rm.sin(u)
        if dz > frente: continue
        e = tam * rnd.uniform(0.85, 1.2); o.append(_pp(C, 'RK_Caracol%d' % k, 'Esfera', (dx * raio, cy + dy * topo, -0.04 + dz * raio), (rnd.uniform(-30, 30), 0, rnd.uniform(-30, 30)), (e, e * 0.85, e), mat)); k += 1
    return o


def _equipado(cid, pele, camisola, calcao, sapato, sola, cabelo):
    RK_RECOR[cid] = [(r'^Canela[ED]$', 'vi_calca', pele)] + _humano(pele, camisola, calcao, sapato, sola, cabelo)
    RK_REMOVER[cid] = r'^(Buzz\w*|Dentes|Cinto|Fivela)$'
    RK_AJUSTAR[cid] = [(r'^Manga[ED]$', dict(esc=(1.15, 1.2, 1.15)))]


# ---- 91 MAKENE: afro curto com os lados rapados, camisola azul de gola com as mangas arregaçadas, cargo bege, telemóvel na mão
RK_RECOR[91] = [(r'^Braco[ED]$', 'vi_pele', 'rk_mk_polo')] + _humano('rk_mk_pele', 'rk_mk_polo', 'rk_mk_calca', 'rk_mk_tenis', 'rk_tee_branca', 'rk_mk_cabelo')
RK_REMOVER[91] = r'^(Buzz\w*|Dentes|Cinto|Fivela)$'


def _makene_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Rapado', 'Esfera', (0, 0.425, -0.06), (0, 0, 0), (0.742, 0.60, 0.66), 'rk_mk_fade'))
    out.append(_pp(C, 'RK_CabeloTopo', 'Esfera', (0, 0.62, -0.03), (0, 0, 0), (0.70, 0.36, 0.66), 'rk_mk_cabelo'))
    out += _caracois(C, 'rk_mk_cabelo', 91, 46, 0.32, 0.56, 0.24, 0.125, 0.86, 0.25)
    for k in range(5): out.append(_pp(C, 'RK_CaracolF%d' % k, 'Esfera', (-0.2 + k * 0.1, 0.625 + (k % 2) * 0.02, 0.255 - abs(k - 2) * 0.03), (0, 0, 0), (0.125, 0.11, 0.115), 'rk_mk_cabelo'))
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_GolaPolo', 'CaixaRedonda', (s_ * 0.075, 0.385, 0.125), (-30, 0, s_ * -28), (0.14, 0.085, 0.035), 'rk_mk_gola', 0.4))
        g = m.get('Perna' + ('E' if s_ < 0 else 'D'))
        if g: out.append(_pp(g, 'RK_BolsoCargo', 'CaixaRedonda', (s_ * 0.115, -0.1, 0.0), (0, 0, 0), (0.04, 0.13, 0.13), 'rk_mk_calca', 0.35)); out.append(_pp(g, 'RK_PalaCargo', 'CaixaRedonda', (s_ * 0.122, -0.05, 0.0), (0, 0, 0), (0.042, 0.035, 0.138), 'rk_mk_calca', 0.35))
    out.append(_pp(T, 'RK_Carcela', 'CaixaRedonda', (0, 0.29, 0.172), (0, 0, 0), (0.035, 0.18, 0.012), 'rk_mk_calca', 0.2))
    out.append(_pp(T, 'RK_Escudo', 'CaixaRedonda', (-0.12, 0.28, 0.17), (0, 0, 0), (0.055, 0.065, 0.012), 'rk_tee_branca', 0.5))
    out += _na_mao(m, 'D', [('RK_Telemovel', 'CaixaRedonda', (0, -0.2, 0.09), (-20, 0, 0), (0.1, 0.19, 0.022), 'rk_mk_tele', 0.4), ('RK_EcraTele', 'CaixaRedonda', (0, -0.199, 0.079), (-20, 0, 0), (0.086, 0.17, 0.006), 'rk_aura_branca', 0.3)])
    out += _na_mao(m, 'E', [('RK_RelogioOuro', 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.15, 0.03, 0.15), 'hd_ouro')])
    return out


# ---- 92 VAZ.: jogador de futebol, cabelo castanho ondulado com franja, camisola às riscas verdes e brancas
_equipado(92, 'rk_vz_pele', 'rk_vz_branco', 'rk_vz_verde', 'rk_vz_bota', 'rk_vz_bota', 'rk_vz_cabelo')


def _vaz_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []; rnd = _rr.Random(92)
    out.append(_pp(C, 'RK_Cabelo', 'Esfera', (0, 0.455, -0.06), (0, 0, 0), (0.79, 0.65, 0.73), 'rk_vz_cabelo'))
    out += _caracois(C, 'rk_vz_cabelo', 92, 40, 0.345, 0.47, 0.29, 0.165, 0.7, 0.3)
    for k in range(7):    # franja pesada, de lado
        out.append(_pp(C, 'RK_Franja%d' % k, 'CaixaRedonda', (-0.25 + k * 0.08, 0.565 - (k % 3) * 0.022, 0.275 - abs(k - 3) * 0.022), (18, (k - 3) * 9, 16 - k * 6), (0.095, 0.17, 0.065), 'rk_vz_cabelo', 0.65))
    for x in (-0.19, 0.0, 0.19):   # riscas verdes à frente e atrás
        for z in (0.172, -0.172): out.append(_pp(T, 'RK_RiscaCam', 'CaixaRedonda', (x, 0.16, z), (0, 0, 0), (0.085, 0.42, 0.012), 'rk_vz_verde', 0.15))
    out.append(_pp(T, 'RK_GolaRedonda', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.23, 0.028, 0.21), 'rk_vz_branco'))
    out.append(_pp(T, 'RK_Emblema', 'Esfera', (0.095, 0.3, 0.182), (0, 0, 0), (0.05, 0.055, 0.012), 'rk_bola_am'))
    return out


# ---- 93 TIAGO: jogador de futsal, caracóis pretos, equipamento amarelo e preto com o número 3
_equipado(93, 'rk_tg_pele', 'rk_tg_amarelo', 'rk_tg_preto', 'rk_tg_tenis', 'rk_tg_tenis', 'rk_tg_cabelo')


def _tiago_rk(gr, pa):
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'RK_Rapado', 'Esfera', (0, 0.43, -0.06), (0, 0, 0), (0.75, 0.6, 0.67), 'rk_tg_cabelo'))
    out.append(_pp(C, 'RK_CabeloTopo', 'Esfera', (0, 0.60, -0.03), (0, 0, 0), (0.76, 0.40, 0.72), 'rk_tg_cabelo'))
    out += _caracois(C, 'rk_tg_cabelo', 93, 54, 0.355, 0.53, 0.28, 0.115, 0.82, 0.2)
    for k in range(6): out.append(_pp(C, 'RK_CaracolF%d' % k, 'Esfera', (-0.23 + k * 0.092, 0.585 + (k % 2) * 0.025, 0.275 - abs(k - 2.5) * 0.026), (0, 0, 0), (0.12, 0.115, 0.105), 'rk_tg_cabelo'))
    out.append(_pp(T, 'RK_GolaRedonda', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.24, 0.034, 0.22), 'rk_tg_preto'))
    for (x, y, w, h) in ((0, 0.24, 0.075, 0.018), (0.0, 0.18, 0.06, 0.018), (0, 0.12, 0.075, 0.018), (-0.035, 0.21, 0.018, 0.06), (-0.035, 0.15, 0.018, 0.06)):   # o 3
        out.append(_pp(T, 'RK_N3', 'CaixaRedonda', (x, y, 0.174), (0, 0, 0), (w, h, 0.012), 'rk_tg_preto', 0.2)); out.append(_pp(T, 'RK_N3c', 'CaixaRedonda', (-x * 1.7, 0.16 + (y - 0.18) * 1.7, -0.174), (0, 0, 0), (w * 1.7, h * 1.7, 0.012), 'rk_tg_preto', 0.2))
    out.append(_pp(T, 'RK_Emblema', 'Esfera', (0.11, 0.3, 0.182), (0, 0, 0), (0.05, 0.055, 0.012), 'rk_bola_cor'))
    for s_ in (-1, 1): out.append(_pp(T, 'RK_LadoPreto', 'CaixaRedonda', (s_ * 0.2, 0.12, 0.165), (0, 0, s_ * -10), (0.03, 0.34, 0.012), 'rk_tg_preto', 0.2))
    return out


# ---- 94 DYAZE PRESO (Celestial) · 95 VÍRUS · 96 DYAZE ORIGINAL · 97 DYAZE DEUS DA MORTE
# Aqui fica só o corpo; cabelo por madeixas, auréolas, correntes, lava, fato e pixels são esculpidos em remake/personagens_56/deuses56.py
RK_NOVOS.update({94: ('DyazePreso', 'Dyaze Preso'), 95: ('Virus', 'Vírus'), 96: ('DyazeOriginal', 'Dyaze Original'), 97: ('DyazeDeusDaMorte', 'Dyaze Deus da Morte')})
for _c in (95, 96, 97): RK_BASE_DE[_c] = 18
M('rk_dp_pele', '#a58a7c', None, 0.35); M('rk_dp_pedra', '#3a3230', '#1c1614', 0.2); M('rk_dp_trapo', '#2b2422', '#120d0c', 0.1); M('rk_dp_bota', '#1d1715', '#0a0706', 0.3)
M('rk_vr_corpo', '#1a1e26', '#0a0c10', 0.7); M('rk_vr_bota', '#2a3038', '#12161c', 0.6); M('rk_vr_luz', '#39ff6a', None, 0.6, 0, '#39ff6a', 1.6)
M('rk_do_pele', '#e3b797', None, 0.4); M('rk_do_fato', '#2a2d35', '#15171c', 0.3); M('rk_do_sapato', '#15110f', None, 0.85)
M('rk_dm_corpo', '#1f1715', '#090605', 0.55); M('rk_dm_olho', '#fff2c0', None, 0.6, 0, '#ffd060', 2.6)
_FORA = r'^(Buzz\w*|Dentes|Cinto|Fivela|Sorriso%s)$'
RK_RECOR[94] = [(r'^Antebraco[ED]$', 'vi_pele', 'rk_dp_pedra'), (r'^(Mao|HD_Dedo|HD_Polegar)', 'vi_pele', 'rk_dp_pedra')] + _humano('rk_dp_pele', 'rk_dp_trapo', 'rk_dp_trapo', 'rk_dp_bota', 'rk_dp_bota', 'rk_dy_cabelo', mangas_longas='rk_dp_trapo'); RK_REMOVER[94] = _FORA % '|Sobrancelha[ED]|Brilho|HD_Brilho\\w*'
RK_RECOR[95] = _humano('rk_vr_corpo', 'rk_vr_corpo', 'rk_vr_corpo', 'rk_vr_bota', 'rk_vr_luz', 'rk_vr_corpo', mangas_longas='rk_vr_corpo'); RK_REMOVER[95] = _FORA % ''
RK_RECOR[96] = _humano('rk_do_pele', 'rk_do_fato', 'rk_do_fato', 'rk_do_sapato', 'rk_do_sapato', 'rk_dy_cabelo', mangas_longas='rk_do_fato'); RK_REMOVER[96] = r'^(Buzz\w*|Cinto|Fivela)$'
RK_RECOR[97] = _humano('rk_dm_corpo', 'rk_dm_corpo', 'rk_dm_corpo', 'rk_dm_corpo', 'rk_dm_corpo', 'rk_dy_cabelo', mangas_longas='rk_dm_corpo'); RK_REMOVER[97] = _FORA % '|Sobrancelha[ED]|Orelha[ED]?|Brilho|HD_Brilho\\w*'


def _nada_rk(gr, pa): return []


_dyaze_rk = _virus_rk = _dorig_rk = _dmorte_rk = _nada_rk


for _c, _f in ((91, _makene_rk), (92, _vaz_rk), (93, _tiago_rk)): RK_EXTRA[_c] = ('+', _f)
