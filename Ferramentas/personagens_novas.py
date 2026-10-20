# Personagens 18-24 (folha de ideias do grupo): João o Sujo, Vicente, Santos Gym, Hélder, Espectro, Cria do Rio, Guna do Porto.
# Todas usam o esqueleto do Paulo (tronco, braços+antebraços, pernas+canelas, cabeça) para os emotes funcionarem.
import json, os
from personagens_extra import Ch, MATS, esqueleto, olhos

MATS.update({
    # João o Sujo
    'js_pele': ('#e6b996', 0.4, 0), 'js_saco': ('#16171b', 0.85, 0.15), 'js_saco_vinco': ('#2a2c33', 0.85, 0.15),
    'js_atilho': ('#f2c230', 0.5, 0), 'js_cabelo': ('#5a3d22', 0.3, 0), 'js_calca': ('#5b5a4b', 0.15, 0),
    'js_nodoa': ('#6b4a24', 0.2, 0), 'js_sapato': ('#3d3127', 0.25, 0), 'js_banana': ('#f4d03f', 0.5, 0), 'js_banana_escura': ('#8a6a1c', 0.4, 0),
    'js_remendo': ('#7b8a3a', 0.2, 0),
    # Vicente
    'vi_pele': ('#f0c9a8', 0.45, 0), 'vi_cabelo': ('#e8c86a', 0.25, 0), 'vi_tshirt': ('#f4f4f2', 0.3, 0), 'vi_calca': ('#3c5a8f', 0.25, 0),
    'vi_cinto': ('#5a3a22', 0.4, 0),
    # Santos Gym
    'sg_regata': ('#1f2128', 0.35, 0), 'sg_abs': ('#d9a07a', 0.5, 0), 'sg_linha': ('#b98060', 0.4, 0), 'sg_fato': ('#4a4d57', 0.2, 0), 'sg_faixa': ('#e63946', 0.3, 0), 'sg_tenis': ('#ffd23f', 0.4, 0),
    # Hélder
    'he_pele': ('#94603f', 0.55, 0), 'he_cabelo': ('#1d1410', 0.2, 0), 'he_brilho': ('#c08a66', 0.9, 0), 'he_polo': ('#2f6bea', 0.3, 0), 'he_polo_gola': ('#1f4bb0', 0.3, 0),
    'he_calca': ('#2a2c33', 0.25, 0), 'he_emblema': ('#ffd23f', 0.6, 0.3),
    # Espectro
    'es_preto': ('#08060c', 0.7, 0.1), 'es_capa': ('#120a1c', 0.5, 0.1), 'es_olho': ('#d9a6ff', 0.9, 0, None, '#b14dff', 4.0),
    'es_runa': ('#9b4dff', 0.9, 0, None, '#9a3cff', 3.0), 'es_armadura': ('#1c1626', 0.85, 0.6),
    # Cria do Rio
    'cr_pele': ('#8a5534', 0.5, 0), 'cr_vermelho': ('#d7192a', 0.35, 0), 'cr_preto': ('#141416', 0.35, 0), 'cr_ouro': ('#f2c230', 0.85, 0.9),
    'cr_meia': ('#f4f4f2', 0.3, 0), 'cr_nevado': ('#f5ecd2', 0.3, 0),
    # Guna do Porto
    'gu_pele': ('#efc4a0', 0.45, 0), 'gu_fato': ('#1b2340', 0.55, 0.1), 'gu_risca': ('#f4f4f2', 0.5, 0), 'gu_bone': ('#141416', 0.4, 0),
    'gu_ouro': ('#f2c230', 0.85, 0.9), 'gu_cabelo': ('#2a1c14', 0.3, 0), 'gu_tenis': ('#f7f7f7', 0.5, 0),
    # João o Limpo (skin rara)
    'jl_pele': ('#f2cfb0', 0.55, 0), 'jl_tunica': ('#fbfaf5', 0.55, 0, None, '#fff4d6', 0.25), 'jl_dobra': ('#e8e4d8', 0.5, 0),
    'jl_ouro': ('#f6c945', 0.9, 0.95, None, '#ffcf40', 0.6), 'jl_cabelo': ('#8a6238', 0.65, 0), 'jl_asa': ('#ffffff', 0.6, 0, None, '#fff3d0', 0.5),
    'jl_asa_sombra': ('#eef0fa', 0.5, 0), 'jl_aureola': ('#ffe27a', 0.9, 0.6, None, '#ffd84a', 3.5), 'jl_brilho': ('#ffffff', 1.0, 0, None, '#ffffff', 2.5),
    'jl_sandalia': ('#c8964a', 0.5, 0), 'jl_bochecha': ('#f5a3a3', 0.4, 0),
})

AQUI = os.path.dirname(os.path.abspath(__file__))

def corpo_base(c, pele, top, calca, sapato, sola='sola_escura', braco=None, larg=0.47, alt=0.45, prof=0.3, manga_curta=True):
    """Pernas, anca, tronco e braços ao estilo do Paulo."""
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), calca)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), calca)
        if sapato:
            c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.2, 0.13, 0.31), sapato, 0.35)
            c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.206, 0.045, 0.316), sola, 0.3)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.42, 0.22, 0.29), calca, 0.4)
    if top:
        c.p('tronco', 'TroncoRoupa', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (larg, alt, prof), top, 0.4)
    braco = braco or top
    for lado in 'ED':
        if manga_curta:
            c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.13, 0.1313, 0.13), pele)
            c.p('braco' + lado, 'Manga' + lado, 'CaixaRedonda', (0, -0.045, 0), (0, 0, 0), (0.18, 0.17, 0.18), braco, 0.5)
            c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.13, 0.0687, 0.13), pele)
        else:
            c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.15, 0.1313, 0.15), braco)
            c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.15, 0.0687, 0.15), braco)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), pele)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), pele)

def cabeca_base(c, pele, sob, boca='sorriso', olhos_y=0.36):
    c.p('cabeca', 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.74, 0.68, 0.68), pele)
    c.sim('cabeca', 'cabeca', 'Orelha', 'Esfera', (-0.355, 0.31, -0.01), (0, 0, 0), (0.08, 0.12, 0.09), pele)
    olhos(c, olhos_y, 0.3046, mat_sob=sob)
    if boca == 'sorriso':
        c.p('cabeca', 'Sorriso', 'MeioDisco', (0, 0.235, 0.3025), (14, 0, 0), (0.2, 0.13, 0.07), 'boca')
        c.p('cabeca', 'Dentes', 'CaixaRedonda', (0, 0.223, 0.3167), (14, 0, 0), (0.172, 0.032, 0.04), 'dente', 0.5)
    elif boca == 'pequena':
        c.p('cabeca', 'Sorriso', 'MeioDisco', (0, 0.235, 0.3115), (14, 0, 0), (0.08, 0.05, 0.04), 'boca')
    elif boca == 'malandro':
        c.p('cabeca', 'Sorriso', 'MeioDisco', (0.04, 0.235, 0.309), (14, 0, -12), (0.14, 0.07, 0.05), 'boca')

def cabeca_de(c, cid):
    """Copia as peças da cabeça de uma personagem que já existe (ITMElenco.cs)."""
    d = json.load(open('/home/claude/prev/elenco.json'))['chars'][str(cid)]
    gk = [k for k, n in d['nodes'].items() if n['nome'] == 'Cabeca'][0]
    for p in d['parts']:
        if p['pai'] == gk and not p['nome'].startswith('Mullet'):
            c.p('cabeca', p['nome'], p['forma'], p['pos'], p['rot'], p['esc'], p['mat'], p['param'])

# ------------------------------------------------------------------ 18. João "O Sujo"
def joao():
    c = Ch(17, 'C17_JoaoSujo', 'João o Sujo'); esqueleto(c)
    corpo_base(c, 'js_pele', None, 'js_calca', 'js_sapato', braco='js_saco')
    # saco do lixo: corpo inteiro amarrotado até às coxas
    c.p('tronco', 'Saco', 'CaixaRedonda', (0, 0.12, 0), (0, 0, 0), (0.54, 0.6, 0.38), 'js_saco', 0.55)
    c.p('raiz', 'SacoBaixo', 'CaixaRedonda', (0, 0.5, 0), (0, 0, 0), (0.56, 0.3, 0.38), 'js_saco', 0.6)
    for i, (x, y, z, rz) in enumerate(((-0.15, 0.2, 0.18, 20), (0.12, 0.05, 0.19, -15), (0.02, 0.3, 0.185, 5), (-0.2, -0.05, 0.17, -30), (0.2, 0.25, 0.16, 35))):
        c.p('tronco', 'Vinco%d' % i, 'CaixaRedonda', (x, y, z), (0, 0, rz), (0.16, 0.025, 0.03), 'js_saco_vinco', 0.5)
    for i, x in enumerate((-0.22, -0.11, 0.0, 0.11, 0.22)):
        c.p('raiz', 'Franja%d' % i, 'Cone', (x, 0.37, 0.12), (180, 0, (i - 2) * 8), (0.12, 0.08, 0.06), 'js_saco')
        c.p('raiz', 'FranjaT%d' % i, 'Cone', (x, 0.37, -0.12), (180, 0, (i - 2) * 8), (0.12, 0.08, 0.06), 'js_saco')
    c.p('tronco', 'Gola', 'CaixaRedonda', (0, 0.4, 0), (0, 0, 0), (0.3, 0.06, 0.24), 'js_saco', 0.6)
    c.p('tronco', 'No', 'Esfera', (-0.2, 0.42, 0.06), (0, 0, 30), (0.1, 0.08, 0.08), 'js_saco')
    c.p('tronco', 'Atilho', 'CaixaRedonda', (-0.22, 0.45, 0.1), (0, 0, 50), (0.12, 0.02, 0.02), 'js_atilho', 0.4)
    c.p('tronco', 'Atilho2', 'CaixaRedonda', (-0.17, 0.46, 0.11), (0, 0, -40), (0.1, 0.02, 0.02), 'js_atilho', 0.4)
    c.p('tronco', 'Remendo', 'CaixaRedonda', (0.12, -0.05, 0.19), (0, 0, 12), (0.1, 0.09, 0.02), 'js_remendo', 0.3)
    for lado in 'ED':
        c.p('perna' + lado, 'Rasgao' + lado, 'Esfera', (0, -0.2, 0.08), (0, 0, 0), (0.08, 0.05, 0.02), 'js_pele')
        c.p('antebraco' + lado, 'Sujo' + lado, 'Esfera', (0.03, -0.06, 0.06), (0, 0, 0), (0.05, 0.04, 0.02), 'js_nodoa')
    # cabeça: olhos com sono, nódoas, cabelo despenteado e uma casca de banana
    cabeca_base(c, 'js_pele', 'js_cabelo', boca='malandro')
    c.sim('cabeca', 'cabeca', 'Palpebra', 'Esfera', (-0.125, 0.395, 0.302), (-4, -19.28, 0), (0.115, 0.085, 0.07), 'js_pele')
    for i, (x, y) in enumerate(((-0.22, 0.24), (0.18, 0.17), (0.06, 0.13), (0.25, 0.42))):
        z = (0.34 ** 2 - x * x - (y - 0.33) ** 2) ** 0.5 if (0.34 ** 2 - x * x - (y - 0.33) ** 2) > 0 else 0.1
        c.p('cabeca', 'Nodoa%d' % i, 'Esfera', (x, y, z - 0.005), (0, 0, 0), (0.05, 0.035, 0.02), 'js_nodoa')
    c.p('cabeca', 'Cabelo', 'Esfera', (0, 0.45, -0.06), (0, 0, 0), (0.79, 0.64, 0.72), 'js_cabelo')
    for i, (x, y, z, rx, rz) in enumerate(((-0.22, 0.62, 0.1, -20, 40), (0.0, 0.7, 0.12, -30, 0), (0.2, 0.64, 0.08, -20, -45), (-0.3, 0.5, -0.1, 0, 70),
                                           (0.28, 0.55, -0.12, 0, -60), (0.1, 0.72, -0.15, 30, -20), (-0.1, 0.7, -0.2, 40, 25))):
        c.p('cabeca', 'Tufo%d' % i, 'Cone', (x, y, z), (rx, 0, rz), (0.1, 0.18, 0.1), 'js_cabelo')
    c.p('cabeca', 'Banana', 'Esfera', (0.1, 0.77, 0.0), (0, 0, 0), (0.12, 0.08, 0.12), 'js_banana')
    for i, a in enumerate((0, 120, 240)):
        c.p('cabeca', 'Casca%d' % i, 'CaixaRedonda', (0.1, 0.75, 0.0), (0, a, 0), (0.05, 0.03, 0.26), 'js_banana', 0.5)
    c.p('cabeca', 'BananaPonta', 'Cilindro', (0.1, 0.83, 0.0), (0, 0, 0), (0.025, 0.02, 0.025), 'js_banana_escura')
    c.efeito = 'Sujo'
    return c

# ------------------------------------------------------------------ 19. Vicente
def vicente():
    c = Ch(18, 'C18_Vicente', 'Vicente'); esqueleto(c)
    corpo_base(c, 'vi_pele', 'vi_tshirt', 'vi_calca', 'branco')
    c.p('raiz', 'Cinto', 'CaixaRedonda', (0, 0.64, 0), (0, 0, 0), (0.44, 0.05, 0.3), 'vi_cinto', 0.4)
    c.p('raiz', 'Fivela', 'CaixaRedonda', (0, 0.64, 0.155), (0, 0, 0), (0.07, 0.05, 0.02), 'metal', 0.5)
    c.p('tronco', 'Gola', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.21, 0.025, 0.19), 'vi_tshirt')
    cabeca_base(c, 'vi_pele', 'vi_cabelo', boca='sorriso')
    # buzzcut loiro: rente à cabeça
    c.p('cabeca', 'Buzz', 'Esfera', (0, 0.4, -0.035), (0, 0, 0), (0.765, 0.66, 0.705), 'vi_cabelo')
    c.p('cabeca', 'BuzzFrente', 'CaixaRedonda', (0, 0.56, 0.2), (-35, 0, 0), (0.42, 0.05, 0.16), 'vi_cabelo', 0.5)
    c.sim('cabeca', 'cabeca', 'BuzzLado', 'Esfera', (-0.31, 0.42, 0.02), (0, 0, 0), (0.12, 0.18, 0.22), 'vi_cabelo')
    return c

# ------------------------------------------------------------------ 20. Santos Gym
def santos_gym():
    c = Ch(19, 'C19_SantosGym', 'Santos Gym')
    esqueleto(c, ombro=(0.36, 0.34), abrir=18)
    P = 'santos_pele'
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.21, 0.1519, 0.21), 'sg_fato')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.19, 0.1181, 0.19), 'sg_fato')
        c.p('canela' + lado, 'Punho' + lado, 'Cilindro', (0, -0.17, 0), (0, 0, 0), (0.17, 0.02, 0.17), 'sg_faixa')
        c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.21, 0.13, 0.32), 'sg_tenis', 0.35)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.216, 0.045, 0.326), 'branco', 0.3)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.4, 0.22, 0.28), 'sg_fato', 0.4)
    # tronco de culturista: peito e dorsais largos, cintura fina e abdominais à mostra (regata "cavada")
    c.p('tronco', 'Peito', 'CaixaRedonda', (0, 0.26, 0), (0, 0, 0), (0.64, 0.3, 0.34), P, 0.45)
    c.p('tronco', 'Dorsais', 'CaixaRedonda', (0, 0.12, -0.01), (0, 0, 0), (0.5, 0.16, 0.3), P, 0.45)
    c.p('tronco', 'Cintura', 'CaixaRedonda', (0, 0.0, 0), (0, 0, 0), (0.36, 0.18, 0.25), P, 0.45)
    c.sim('tronco', 'tronco', 'Peitoral', 'Esfera', (-0.125, 0.27, 0.14), (0, 0, 0), (0.25, 0.17, 0.13), P)
    c.sim('tronco', 'tronco', 'Dorsal', 'Esfera', (-0.24, 0.17, -0.02), (0, 0, 12), (0.14, 0.24, 0.22), P)
    for k, y in enumerate((0.165, 0.105, 0.045)):
        c.sim('tronco', 'tronco', 'Abdominal%d' % k, 'CaixaRedonda', (-0.045, y, 0.118), (0, 0, 0), (0.075, 0.05, 0.03), 'sg_abs', 0.6)
    c.sim('tronco', 'tronco', 'Obliquo', 'Capsula', (-0.16, 0.04, 0.07), (0, 0, -12), (0.06, 0.07, 0.06), P)
    c.p('tronco', 'LinhaAlba', 'CaixaRedonda', (0, 0.07, 0.12), (0, 0, 0), (0.008, 0.19, 0.02), 'sg_linha', 0.5)
    # regata de alças finas (stringer): costas tapadas, peito e abdominais à mostra
    c.sim('tronco', 'tronco', 'Alca', 'CaixaRedonda', (-0.2, 0.3, 0.12), (8, 0, 14), (0.05, 0.22, 0.05), 'sg_regata', 0.4)
    c.sim('tronco', 'tronco', 'AlcaOmbro', 'CaixaRedonda', (-0.17, 0.41, 0.0), (0, 0, 0), (0.06, 0.04, 0.3), 'sg_regata', 0.4)
    c.p('tronco', 'RegataCostas', 'CaixaRedonda', (0, 0.2, -0.16), (0, 0, 0), (0.46, 0.38, 0.04), 'sg_regata', 0.4)
    c.p('tronco', 'RegataRisca', 'CaixaRedonda', (0, 0.06, -0.165), (0, 0, 0), (0.42, 0.03, 0.045), 'sg_faixa', 0.4)
    c.sim('tronco', 'tronco', 'Trapezio', 'Esfera', (-0.15, 0.39, -0.03), (0, 0, -25), (0.2, 0.11, 0.2), P)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.4, 0), (0, 0, 0), (0.18, 0.06, 0.18), P)
    for lado in 'ED':
        c.p('braco' + lado, 'Deltoide' + lado, 'Esfera', (0, -0.02, 0), (0, 0, 0), (0.22, 0.2, 0.22), P)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.11, 0), (0, 0, 0), (0.17, 0.12, 0.17), P)
        c.p('braco' + lado, 'Biceps' + lado, 'Esfera', (0, -0.12, 0.05), (0, 0, 0), (0.17, 0.16, 0.14), P)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.16, 0.08, 0.16), P)
        c.p('antebraco' + lado, 'Pulseira' + lado, 'Cilindro', (0, -0.1, 0), (0, 0, 0), (0.15, 0.025, 0.15), 'sg_faixa')
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.155, 0.01), (0, 0, 0), (0.16, 0.16, 0.16), P)
    cabeca_de(c, 12)
    return c

# ------------------------------------------------------------------ 21. Hélder
def helder():
    c = Ch(20, 'C20_Helder', 'Hélder'); esqueleto(c)
    corpo_base(c, 'he_pele', 'he_polo', 'he_calca', 'branco')
    c.p('tronco', 'Gola', 'CaixaRedonda', (0, 0.37, 0.05), (0, 0, 0), (0.3, 0.06, 0.24), 'he_polo_gola', 0.5)
    c.sim('tronco', 'tronco', 'GolaPonta', 'CaixaRedonda', (-0.06, 0.34, 0.15), (-20, 0, 25), (0.1, 0.06, 0.02), 'he_polo_gola', 0.5)
    c.p('tronco', 'Botoes', 'CaixaRedonda', (0, 0.3, 0.155), (0, 0, 0), (0.04, 0.1, 0.01), 'he_polo_gola', 0.5)
    c.p('tronco', 'Emblema', 'CaixaRedonda', (0.12, 0.24, 0.155), (0, 0, 0), (0.06, 0.06, 0.015), 'he_emblema', 0.3)
    cabeca_base(c, 'he_pele', 'he_cabelo', boca='sorriso')
    # quase careca: só um rapado curto dos lados e atrás, topo da cabeça à mostra (com brilho)
    c.p('cabeca', 'Rapado', 'Esfera', (0, 0.36, -0.04), (0, 0, 0), (0.755, 0.56, 0.7), 'he_cabelo')
    c.p('cabeca', 'Brilho', 'Esfera', (0.06, 0.64, 0.08), (-20, 0, -15), (0.16, 0.05, 0.12), 'he_brilho')
    return c

# ------------------------------------------------------------------ 22. Espectro (a personagem lendária)
def espectro():
    import math
    c = Ch(21, 'C21_Espectro', 'Espectro'); esqueleto(c)
    B, K, A, R, O = 'es_preto', 'es_capa', 'es_armadura', 'es_runa', 'es_olho'
    # pernas com grevas e botas de espigões
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), B)
        c.p('perna' + lado, 'Coxote' + lado, 'CaixaRedonda', (0, -0.08, 0.04), (8, 0, 0), (0.19, 0.2, 0.12), A, 0.45)
        c.p('perna' + lado, 'VeiaCoxa' + lado, 'Capsula', (s_ * 0.07, -0.13, 0.05), (0, 0, s_ * 6), (0.012, 0.09, 0.012), R)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), B)
        c.p('canela' + lado, 'Greva' + lado, 'CaixaRedonda', (0, -0.08, 0.055), (-6, 0, 0), (0.15, 0.2, 0.08), A, 0.4)
        c.p('canela' + lado, 'Joelheira' + lado, 'Cone', (0, 0.0, 0.08), (70, 0, 0), (0.08, 0.12, 0.08), A)
        c.p('canela' + lado, 'Bota' + lado, 'CaixaRedonda', (0, -0.21, 0.05), (0, 0, 0), (0.21, 0.13, 0.33), A, 0.35)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.255, 0.05), (0, 0, 0), (0.215, 0.04, 0.335), R, 0.3)
        c.p('canela' + lado, 'Espigao' + lado, 'Cone', (s_ * 0.1, -0.17, -0.06), (0, 0, -s_ * 80), (0.05, 0.1, 0.05), A)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.44, 0.22, 0.3), B, 0.4)
    c.p('raiz', 'Cinto', 'CaixaRedonda', (0, 0.62, 0), (0, 0, 0), (0.46, 0.06, 0.32), A, 0.4)
    c.p('raiz', 'Fivela', 'Esfera', (0, 0.62, 0.16), (0, 0, 0), (0.09, 0.09, 0.04), R)
    # saiote de farrapos à volta da anca
    for k in range(10):
        a = k * 36
        x, z = math.sin(math.radians(a)) * 0.21, math.cos(math.radians(a)) * 0.15
        c.p('raiz', 'Farrapo%d' % k, 'Cone', (x, 0.56, z), (180, a, 0), (0.15, 0.24 + 0.08 * (k % 3 == 0), 0.07), K)
    # tronco com peitoral de armadura e runas a brilhar
    c.p('tronco', 'Peito', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.5, 0.48, 0.32), B, 0.45)
    c.p('tronco', 'Peitoral', 'CaixaRedonda', (0, 0.22, 0.05), (0, 0, 0), (0.44, 0.32, 0.26), A, 0.4)
    c.p('tronco', 'Abdomen', 'CaixaRedonda', (0, 0.0, 0.07), (0, 0, 0), (0.3, 0.14, 0.2), A, 0.4)
    c.p('tronco', 'Runa', 'CaixaRedonda', (0, 0.23, 0.182), (0, 0, 45), (0.07, 0.07, 0.02), R, 0.4)
    c.p('tronco', 'RunaAnel', 'Cilindro', (0, 0.23, 0.18), (90, 0, 0), (0.15, 0.004, 0.15), R)
    for k in range(4):
        a = math.radians(45 + k * 90)
        c.p('tronco', 'RunaRaio%d' % k, 'CaixaRedonda', (math.cos(a) * 0.1, 0.23 + math.sin(a) * 0.1, 0.18), (0, 0, math.degrees(a)), (0.08, 0.012, 0.01), R, 0.5)
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('tronco', 'Veia' + lado, 'Capsula', (s_ * 0.13, 0.07, 0.16), (0, 0, s_ * 25), (0.012, 0.09, 0.012), R)
        c.p('tronco', 'Costela' + lado, 'CaixaRedonda', (s_ * 0.12, 0.12, 0.165), (0, 0, s_ * 20), (0.1, 0.02, 0.02), A, 0.5)
    # capa comprida e rasgada nas costas
    c.p('tronco', 'Gola', 'CaixaRedonda', (0, 0.38, -0.08), (20, 0, 0), (0.5, 0.12, 0.2), K, 0.5)
    c.p('tronco', 'Capa', 'CaixaRedonda', (0, 0.0, -0.2), (8, 0, 0), (0.56, 0.78, 0.05), K, 0.3)
    c.p('tronco', 'CapaForro', 'CaixaRedonda', (0, 0.02, -0.18), (8, 0, 0), (0.5, 0.72, 0.02), R, 0.3)
    c.p('tronco', 'SigiloCapa', 'Cilindro', (0, 0.08, -0.232), (90 + 8, 0, 0), (0.3, 0.005, 0.3), R)
    c.p('tronco', 'SigiloCapaMeio', 'Cilindro', (0, 0.08, -0.237), (90 + 8, 0, 0), (0.26, 0.006, 0.26), K)
    for k in range(3):
        a = k * 120
        c.p('tronco', 'SigiloTraco%d' % k, 'CaixaRedonda', (0, 0.08, -0.242), (8, 0, a), (0.24, 0.015, 0.01), R, 0.5)
    c.p('tronco', 'SigiloOlho', 'Esfera', (0, 0.08, -0.246), (0, 0, 0), (0.07, 0.04, 0.02), O)
    for k in range(5):
        c.p('tronco', 'CapaPonta%d' % k, 'Cone', (-0.22 + k * 0.11, -0.4, -0.25), (180, 0, 0), (0.12, 0.16 + 0.06 * (k % 2), 0.04), K)
    # braços com ombreiras de espigões, braceletes, veias e garras
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.15, 0.1313, 0.15), B)
        c.p('braco' + lado, 'Ombreira' + lado, 'Esfera', (s_ * 0.02, 0.0, 0), (0, 0, 0), (0.26, 0.2, 0.26), A)
        for k in range(3):
            c.p('braco' + lado, 'OmbroEspigao%d' % k + lado, 'Cone', (s_ * 0.06, 0.06, -0.07 + k * 0.07), (0, 0, -s_ * (30 + k * 10)), (0.06, 0.17 - k * 0.03, 0.06), A)
        c.p('braco' + lado, 'VeiaBraco' + lado, 'Capsula', (s_ * 0.05, -0.1, 0.05), (0, 0, 0), (0.012, 0.08, 0.012), R)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.15, 0.0687, 0.15), B)
        c.p('antebraco' + lado, 'Bracelete' + lado, 'Cilindro', (0, -0.06, 0), (0, 0, 0), (0.18, 0.05, 0.18), A)
        c.p('antebraco' + lado, 'BraceleteRuna' + lado, 'Cilindro', (0, -0.06, 0), (0, 0, 0), (0.185, 0.01, 0.185), R)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.14, 0.14, 0.14), B)
        for k in range(3):
            c.p('antebraco' + lado, 'Garra%d' % k + lado, 'Cone', ((k - 1) * 0.035, -0.2, 0.05), (180 - 20, 0, (k - 1) * 12), (0.03, 0.08, 0.03), R)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), B)
    # cabeça: rosto de sombra, olhos e boca a brilhar, dois chifres curvos e uma coroa flutuante
    K2 = 'cabeca'
    c.p(K2, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.72, 0.68, 0.66), B)
    c.p(K2, 'Elmo', 'Esfera', (0, 0.4, -0.03), (0, 0, 0), (0.76, 0.6, 0.7), A)
    c.p(K2, 'ElmoCrista', 'CaixaRedonda', (0, 0.62, 0.02), (0, 0, 0), (0.06, 0.18, 0.5), A, 0.5)
    c.p(K2, 'Maxilar', 'CaixaRedonda', (0, 0.16, 0.12), (0, 0, 0), (0.42, 0.14, 0.34), B, 0.5)
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p(K2, 'Olho' + lado, 'Esfera', (s_ * 0.13, 0.36, 0.3), (0, s_ * 18, -s_ * 18), (0.15, 0.06, 0.05), O)
        c.p(K2, 'OlhoCentro' + lado, 'Esfera', (s_ * 0.13, 0.36, 0.322), (0, 0, -s_ * 18), (0.06, 0.03, 0.02), 'brilho')
        c.p(K2, 'Sobrolho' + lado, 'CaixaRedonda', (s_ * 0.13, 0.43, 0.31), (-10, s_ * 18, s_ * 25), (0.17, 0.035, 0.05), A, 0.5)
        c.p(K2, 'Bochecha' + lado, 'Capsula', (s_ * 0.22, 0.26, 0.26), (0, 0, s_ * 30), (0.015, 0.06, 0.015), R)
        # chifre: 20 segmentos sobrepostos a afinar; sai do elmo para o lado, sobe e curva para dentro na ponta
        def ch(t):
            return (s_ * (0.24 + 0.24 * math.sin(t * math.pi * 0.55) - 0.1 * t ** 3),
                    0.5 + 0.62 * t ** 1.25, -0.04 - 0.14 * t)
        N = 20
        for k in range(N):
            t = k / (N - 1.0)
            x, y, z = ch(t)
            r = 0.17 * (1 - t * 0.8)
            c.p(K2, 'Chifre%d' % k + lado, 'Esfera', (x, y, z), (0, 0, 0), (r, r * 1.15, r), A)
        x0, y0, z0 = ch(0.97); x1, y1, z1 = ch(1.0)
        ang = math.degrees(math.atan2(x1 - x0, y1 - y0))
        c.p(K2, 'ChifrePonta' + lado, 'Cone', (x1, y1 + 0.03, z1), (0, 0, -ang), (0.045, 0.13, 0.045), R)
        for k, t in enumerate((0.3, 0.55, 0.78)):
            x, y, z = ch(t); x2, y2, _ = ch(t + 0.03)
            ang = math.degrees(math.atan2(x2 - x, y2 - y))
            r = 0.17 * (1 - t * 0.8) * 1.04
            c.p(K2, 'ChifreAnel%d' % k + lado, 'Cilindro', (x, y, z), (0, 0, -ang), (r, 0.008, r), R)
    # boca de dentes a brilhar
    for k in range(7):
        x = -0.09 + k * 0.03
        c.p(K2, 'Dente%d' % k, 'Cone', (x, 0.22 + (0.012 if k % 2 else 0), 0.315), (180 if k % 2 == 0 else 0, 0, 0), (0.025, 0.035, 0.02), O)
    c.p(K2, 'Boca', 'CaixaRedonda', (0, 0.22, 0.3), (0, 0, 0), (0.22, 0.03, 0.03), 'boca', 0.5)
    # coroa de espinhos entre os chifres
    for k in range(7):
        a = math.radians(-60 + k * 20)
        c.p(K2, 'Coroa%d' % k, 'Cone', (math.sin(a) * 0.2, 0.68, math.cos(a) * 0.2 - 0.05), (-math.cos(a) * 15, 0, -math.sin(a) * 15), (0.04, 0.12 + 0.05 * (k == 3), 0.04), R)
    c.efeito = 'Aura'
    return c

# ------------------------------------------------------------------ 23. Cria do Rio
def cria():
    c = Ch(22, 'C22_CriaRio', 'Cria do Rio'); esqueleto(c)
    P = 'cr_pele'
    # calções pretos até ao joelho, meias brancas e chinelos
    for lado in 'ED':
        c.p('perna' + lado, 'Calcao' + lado, 'Capsula', (0, -0.11, 0), (0, 0, 0), (0.22, 0.16, 0.22), 'cr_preto')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.15, 0.12, 0.15), P)
        c.p('canela' + lado, 'Meia' + lado, 'Cilindro', (0, -0.17, 0), (0, 0, 0), (0.16, 0.06, 0.16), 'cr_meia')
        c.p('canela' + lado, 'Chinelo' + lado, 'CaixaRedonda', (0, -0.255, 0.05), (0, 0, 0), (0.2, 0.04, 0.32), 'cr_preto', 0.3)
        c.p('canela' + lado, 'Tira' + lado, 'CaixaRedonda', (0, -0.215, 0.09), (0, 0, 0), (0.19, 0.04, 0.08), 'cr_vermelho', 0.4)
        c.p('canela' + lado, 'Pe' + lado, 'CaixaRedonda', (0, -0.21, 0.05), (0, 0, 0), (0.15, 0.07, 0.25), 'cr_meia', 0.5)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.44, 0.22, 0.3), 'cr_preto', 0.4)
    # camisola às riscas vermelhas e pretas
    c.p('tronco', 'Camisola', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.47, 0.45, 0.3), 'cr_vermelho', 0.4)
    for i, y in enumerate((-0.01, 0.1, 0.21, 0.32)):
        c.p('tronco', 'Risca%d' % i, 'CaixaRedonda', (0, y, 0), (0, 0, 0), (0.48, 0.05, 0.31), 'cr_preto', 0.4)
    c.p('tronco', 'Gola', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.21, 0.025, 0.19), 'cr_preto')
    for lado in 'ED':
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.13, 0.1313, 0.13), P)
        c.p('braco' + lado, 'Manga' + lado, 'CaixaRedonda', (0, -0.045, 0), (0, 0, 0), (0.18, 0.17, 0.18), 'cr_vermelho', 0.5)
        c.p('braco' + lado, 'MangaRisca' + lado, 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.185, 0.02, 0.185), 'cr_preto')
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.13, 0.0687, 0.13), P)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), P)
    c.p('antebraco' + 'E', 'Relogio', 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.15, 0.025, 0.15), 'cr_ouro')
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), P)
    # fio de ouro
    import math
    for i in range(9):
        a = math.radians(-80 + i * 20)
        c.p('tronco', 'Fio%d' % i, 'Esfera', (math.sin(a) * 0.12, 0.35 - math.cos(a) * 0.1 + 0.1, 0.13 + math.cos(a) * 0.035), (0, 0, 0), (0.035, 0.035, 0.035), 'cr_ouro')
    c.p('tronco', 'Medalha', 'Cilindro', (0, 0.24, 0.165), (90, 0, 0), (0.06, 0.008, 0.06), 'cr_ouro')
    # cabeça: cabelo "nevado" e boné preto e vermelho
    cabeca_base(c, P, 'cr_preto', boca='malandro')
    c.p('cabeca', 'Nevado', 'Esfera', (0, 0.42, -0.05), (0, 0, 0), (0.765, 0.62, 0.71), 'cr_nevado')
    c.p('cabeca', 'Bone', 'Esfera', (0, 0.52, -0.02), (-8, 0, 0), (0.78, 0.46, 0.76), 'cr_preto')
    c.p('cabeca', 'BoneFrente', 'CaixaRedonda', (0, 0.6, 0.2), (-14, 0, 0), (0.42, 0.18, 0.12), 'cr_vermelho', 0.5)
    c.p('cabeca', 'Pala', 'CaixaRedonda', (0, 0.55, 0.42), (-12, 0, 0), (0.46, 0.035, 0.28), 'cr_preto', 0.3)
    c.p('cabeca', 'BoneBotao', 'Esfera', (0, 0.76, -0.02), (0, 0, 0), (0.06, 0.03, 0.06), 'cr_vermelho')
    return c

# ------------------------------------------------------------------ 24. Guna do Porto
def guna():
    c = Ch(23, 'C23_GunaPorto', 'Guna do Porto'); esqueleto(c)
    P, F, R = 'gu_pele', 'gu_fato', 'gu_risca'
    corpo_base(c, P, F, F, 'gu_tenis', sola='branco', manga_curta=False)
    for lado, s in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'RiscaPerna' + lado, 'CaixaRedonda', (s * 0.085, -0.13, 0), (0, 0, 0), (0.012, 0.3, 0.03), R, 0.5)
        c.p('canela' + lado, 'RiscaCanela' + lado, 'CaixaRedonda', (s * 0.085, -0.1, 0), (0, 0, 0), (0.012, 0.22, 0.03), R, 0.5)
        c.p('braco' + lado, 'RiscaBraco' + lado, 'CaixaRedonda', (s * 0.075, -0.1, 0), (0, 0, 0), (0.012, 0.24, 0.03), R, 0.5)
        c.p('antebraco' + lado, 'RiscaAnte' + lado, 'CaixaRedonda', (s * 0.075, -0.05, 0), (0, 0, 0), (0.012, 0.12, 0.03), R, 0.5)
        c.p('canela' + lado, 'Meia' + lado, 'Cilindro', (0, -0.165, 0), (0, 0, 0), (0.175, 0.04, 0.175), 'branco')
    c.p('tronco', 'Fecho', 'CaixaRedonda', (0, 0.2, 0.152), (0, 0, 0), (0.02, 0.42, 0.015), 'metal', 0.5)
    c.p('tronco', 'Gola', 'Cilindro', (0, 0.39, 0), (0, 0, 0), (0.24, 0.05, 0.22), F)
    c.sim('tronco', 'tronco', 'RiscaOmbro', 'CaixaRedonda', (-0.2, 0.3, 0), (0, 0, -40), (0.012, 0.16, 0.3), R, 0.5)
    import math
    for i in range(11):
        a = math.radians(-75 + i * 15)
        c.p('tronco', 'Fio%d' % i, 'Esfera', (math.sin(a) * 0.12, 0.42 - math.cos(a) * 0.13 + 0.03, 0.14 + math.cos(a) * 0.03), (0, 0, 0), (0.04, 0.04, 0.04), 'gu_ouro')
    c.p('tronco', 'Cruz', 'CaixaRedonda', (0, 0.28, 0.17), (0, 0, 0), (0.035, 0.08, 0.015), 'gu_ouro', 0.4)
    c.p('tronco', 'CruzB', 'CaixaRedonda', (0, 0.295, 0.17), (0, 0, 0), (0.07, 0.025, 0.015), 'gu_ouro', 0.4)
    c.p('antebraco' + 'D', 'Pulseira', 'Cilindro', (0, -0.1, 0), (0, 0, 0), (0.16, 0.025, 0.16), 'gu_ouro')
    # cabeça: degradê, bigodinho, brinco e boné em cima da cabeça com a pala para cima
    cabeca_base(c, P, 'gu_cabelo', boca='malandro')
    c.p('cabeca', 'Cabelo', 'Esfera', (0, 0.45, -0.05), (0, 0, 0), (0.77, 0.62, 0.71), 'gu_cabelo')
    c.p('cabeca', 'Bigode', 'CaixaRedonda', (0, 0.272, 0.315), (8, 0, 0), (0.16, 0.022, 0.03), 'gu_cabelo', 0.5)
    c.p('cabeca', 'Brinco', 'Esfera', (0.365, 0.23, 0.0), (0, 0, 0), (0.035, 0.035, 0.035), 'gu_ouro')
    c.p('cabeca', 'Bone', 'Esfera', (0, 0.66, -0.02), (-14, 0, 6), (0.66, 0.34, 0.64), 'gu_bone')
    c.p('cabeca', 'Pala', 'CaixaRedonda', (0.0, 0.76, 0.3), (-48, 0, 6), (0.4, 0.03, 0.26), 'gu_bone', 0.3)
    c.p('cabeca', 'PalaRisca', 'CaixaRedonda', (0.0, 0.772, 0.31), (-48, 0, 6), (0.3, 0.012, 0.1), R, 0.3)
    return c

# ------------------------------------------------------------------ 25. João o Limpo (skin muito rara)
def joao_limpo():
    import math
    c = Ch(24, 'C24_JoaoLimpo', 'João o Limpo'); esqueleto(c)
    corpo_base(c, 'jl_pele', None, 'jl_tunica', 'jl_sandalia', sola='jl_ouro', braco='jl_tunica')
    # túnica branca impecável até aos joelhos, cinto dourado, dobras
    c.p('tronco', 'Tunica', 'CaixaRedonda', (0, 0.15, 0), (0, 0, 0), (0.5, 0.5, 0.33), 'jl_tunica', 0.5)
    c.p('raiz', 'Saia', 'Cone', (0, 0.36, 0), (0, 0, 0), (0.62, 0.42, 0.46), 'jl_tunica')
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c.p('raiz', 'Prega%d' % i, 'CaixaRedonda', (math.sin(a) * 0.24, 0.42, math.cos(a) * 0.18), (0, i * 60 + 30, -8), (0.02, 0.2, 0.03), 'jl_dobra', 0.5)
    c.p('raiz', 'Cinto', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.46, 0.06, 0.33), 'jl_ouro', 0.5)
    c.p('raiz', 'Fivela', 'Esfera', (0, 0.6, 0.165), (0, 0, 0), (0.08, 0.08, 0.03), 'jl_ouro')
    c.p('tronco', 'Gola', 'CaixaRedonda', (0, 0.38, 0.02), (0, 0, 0), (0.32, 0.05, 0.25), 'jl_ouro', 0.5)
    c.p('tronco', 'Faixa', 'CaixaRedonda', (0.04, 0.17, 0.16), (0, 0, 40), (0.07, 0.56, 0.03), 'jl_ouro', 0.5)
    c.p('tronco', 'Medalha', 'Cilindro', (-0.1, 0.27, 0.17), (90, 0, 0), (0.09, 0.01, 0.09), 'jl_ouro')
    c.p('tronco', 'MedalhaBrilho', 'Esfera', (-0.1, 0.27, 0.18), (0, 0, 0), (0.035, 0.035, 0.01), 'jl_brilho')
    for lado in 'ED':
        c.p('antebraco' + lado, 'Punho' + lado, 'Cilindro', (0, -0.1, 0), (0, 0, 0), (0.16, 0.02, 0.16), 'jl_ouro')
    # asas de anjo nas costas (três camadas de penas cada)
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('tronco', 'AsaRaiz' + lado, 'Esfera', (s_ * 0.12, 0.25, -0.2), (0, 0, s_ * 20), (0.14, 0.14, 0.08), 'jl_asa')
        c.p('tronco', 'Asa' + lado, 'Esfera', (s_ * 0.36, 0.36, -0.25), (0, s_ * 15, s_ * -28), (0.52, 0.3, 0.05), 'jl_asa')
        c.p('tronco', 'AsaPonta' + lado, 'Esfera', (s_ * 0.58, 0.52, -0.27), (0, s_ * 15, s_ * -50), (0.26, 0.14, 0.045), 'jl_asa')
        for k in range(5):
            ang = 25 + k * 16
            r = 0.2 + k * 0.08
            x = s_ * (0.16 + math.cos(math.radians(ang)) * r)
            y = 0.2 + math.sin(math.radians(ang)) * r * 0.7
            c.p('tronco', 'Pena%d' % k + lado, 'Esfera', (x, y, -0.24 - k * 0.012), (0, s_ * 15, s_ * (ang - 90)), (0.13, 0.32 - k * 0.02, 0.04), 'jl_asa' if k % 2 == 0 else 'jl_asa_sombra')
        for k in range(4):
            x = s_ * (0.2 + k * 0.08)
            c.p('tronco', 'PenaBaixa%d' % k + lado, 'Esfera', (x, 0.12 - k * 0.02, -0.25), (0, s_ * 15, s_ * (-20 - k * 10)), (0.08, 0.22, 0.035), 'jl_asa_sombra')
    # cabeça: limpinho, cabelo penteado com risca e brilho, bochechas coradas, sorriso
    cabeca_base(c, 'jl_pele', 'jl_cabelo', boca='sorriso')
    c.p('cabeca', 'Cabelo', 'Esfera', (0, 0.47, -0.04), (0, 0, 0), (0.77, 0.6, 0.71), 'jl_cabelo')
    c.p('cabeca', 'Franja', 'CaixaRedonda', (0.08, 0.6, 0.2), (-25, 0, -18), (0.4, 0.09, 0.2), 'jl_cabelo', 0.6)
    c.p('cabeca', 'Risca', 'CaixaRedonda', (-0.12, 0.66, 0.08), (-20, 0, 8), (0.02, 0.02, 0.36), 'jl_pele', 0.4)
    c.p('cabeca', 'BrilhoCabelo', 'Esfera', (0.12, 0.72, 0.05), (0, 0, -20), (0.14, 0.04, 0.1), 'jl_brilho')
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('cabeca', 'Bochecha' + lado, 'Esfera', (s_ * 0.2, 0.27, 0.27), (0, 0, 0), (0.08, 0.045, 0.03), 'jl_bochecha')
        c.p('cabeca', 'Brilhinho' + lado, 'Esfera', (s_ * 0.33, 0.48, 0.18), (0, 0, 45), (0.035, 0.035, 0.035), 'jl_brilho')
    # auréola dourada a flutuar por cima da cabeça
    for k in range(28):
        a = math.radians(k * 360 / 28)
        c.p('cabeca', 'Aureola%d' % k, 'Esfera', (math.cos(a) * 0.25, 0.92, math.sin(a) * 0.25 - 0.02), (0, -k * 360 / 28, 0), (0.075, 0.055, 0.075), 'jl_aureola')
    c.efeito = 'Anjo'
    return c

def novas():
    return [joao(), vicente(), santos_gym(), helder(), espectro(), cria(), guna(), joao_limpo()]
