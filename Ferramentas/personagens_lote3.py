# Personagens 26-30 (lote 3): Mentelisa, Dragão Azul, Gavião, Coxinha, Paula.
# Todas com o esqueleto do Paulo (ou próprio, como a Francesinha) para os emotes funcionarem.
import json, math
from personagens_extra import Ch, MATS, esqueleto, olhos

MATS.update({
    # Mentelisa
    'ml_pele': ('#e9c69c', 0.45, 0), 'ml_cabelo': ('#3a2414', 0.35, 0), 'ml_veu': ('#1c140e', 0.3, 0),
    'ml_vestido': ('#3b3a22', 0.3, 0), 'ml_manga': ('#b8862e', 0.4, 0), 'ml_bordado': ('#d9a843', 0.7, 0.5),
    'ml_moldura': ('#c99a2e', 0.85, 0.9), 'ml_moldura_esc': ('#7a5a18', 0.6, 0.6), 'ml_tela': ('#5a6a3a', 0.2, 0),
    # Dragão Azul
    'dr_azul': ('#1f5fd6', 0.55, 0.1), 'dr_azul_esc': ('#123a8a', 0.5, 0.1), 'dr_barriga': ('#f2f6ff', 0.45, 0),
    'dr_chifre': ('#f2c230', 0.8, 0.6), 'dr_asa': ('#7fb4ff', 0.45, 0), 'dr_garra': ('#f4f4f2', 0.6, 0),
    'dr_olho': ('#ffffff', 0.9, 0, None, '#bfe0ff', 0.8), 'dr_iris': ('#38a0ff', 0.9, 0, None, '#2f8cff', 1.5),
    'dr_narina': ('#0b1e4a', 0.3, 0),
    # Gavião
    'gv_preto': ('#141416', 0.5, 0.05), 'gv_branco': ('#f6f6f4', 0.5, 0), 'gv_bico': ('#f2b81c', 0.7, 0.1),
    'gv_bico_ponta': ('#3a3a3a', 0.6, 0), 'gv_garra': ('#e6a91a', 0.6, 0), 'gv_iris': ('#ffcf3a', 0.9, 0, None, '#ffb000', 0.6),
    # Coxinha
    'cx_massa': ('#d48a2c', 0.35, 0), 'cx_massa_esc': ('#a8621c', 0.3, 0), 'cx_pao': ('#e6a854', 0.3, 0),
    'cx_frango': ('#f0d7a6', 0.3, 0), 'cx_catupiry': ('#fbf6e8', 0.6, 0), 'cx_perna': ('#e8b06a', 0.35, 0),
    'cx_tenis': ('#2fa84f', 0.4, 0), 'cx_guardanapo': ('#fafafa', 0.3, 0), 'cx_bochecha': ('#f08a6a', 0.3, 0),
    # Paula
    'pa_cabelo': ('#120c08', 0.35, 0), 'pa_batom': ('#c2245a', 0.7, 0), 'pa_bochecha': ('#e57a7a', 0.3, 0),
    'pa_brinco': ('#f2c230', 0.9, 0.9), 'pa_unha': ('#e8306e', 0.8, 0), 'pa_saia': ('#2b4a88', 0.3, 0),
})

ELENCO = '/home/claude/prev/elenco.json'

def copia_de(c, cid, excluir=lambda n: False):
    """Copia as peças de uma personagem existente (mesmo esqueleto do Paulo)."""
    d = json.load(open(ELENCO))['chars'][str(cid)]
    mapa = {'raiz': 'raiz'}
    for k, n in d['nodes'].items():
        nm = n['nome']
        for chave in ('PernaE', 'PernaD', 'CanelaE', 'CanelaD', 'BracoE', 'BracoD', 'AntebracoE', 'AntebracoD', 'Cabeca'):
            if nm == chave: mapa[k] = chave[0].lower() + chave[1:]
        if nm.startswith('Tronco'): mapa[k] = 'tronco'
    for p in d['parts']:
        if excluir(p['nome']) or p['pai'] not in mapa: continue
        c.p(mapa[p['pai']], p['nome'], p['forma'], p['pos'], p['rot'], p['esc'], p['mat'], p['param'])

def membros(c, pele, calca, sapato, sola='sola_escura', manga=None):
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), calca)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), calca)
        if sapato:
            c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.2, 0.13, 0.31), sapato, 0.35)
            c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.206, 0.045, 0.316), sola, 0.3)
        m = manga or pele
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.14, 0.1313, 0.14), m)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.14, 0.0687, 0.14), m)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), pele)

# ------------------------------------------------------------------ 26. Mentelisa (a Mona Lisa mentalista)
def mentelisa():
    c = Ch(25, 'C25_Mentelisa', 'Mentelisa'); esqueleto(c)
    P = 'ml_pele'
    membros(c, P, 'ml_vestido', 'ml_veu', manga='ml_manga')
    for lado in 'ED':
        c.p('braco' + lado, 'Fofo' + lado, 'Esfera', (0, -0.05, 0), (0, 0, 0), (0.2, 0.2, 0.2), 'ml_manga')
        c.p('antebraco' + lado, 'Prega' + lado, 'Cilindro', (0, -0.02, 0), (0, 0, 0), (0.16, 0.012, 0.16), 'ml_bordado')
    # vestido escuro com decote redondo bordado a ouro e saia comprida
    c.p('tronco', 'Vestido', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.46, 0.45, 0.3), 'ml_vestido', 0.45)
    c.p('tronco', 'Decote', 'Esfera', (0, 0.33, 0.1), (0, 0, 0), (0.3, 0.14, 0.12), P)
    for k in range(9):
        a = math.radians(-70 + k * 17.5)
        c.p('tronco', 'Bordado%d' % k, 'Esfera', (math.sin(a) * 0.16, 0.3 - math.cos(a) * 0.08, 0.152), (0, 0, 0), (0.035, 0.025, 0.015), 'ml_bordado')
    c.p('raiz', 'Saia', 'Cone', (0, 0.12, 0), (0, 0, 0), (0.6, 0.62, 0.5), 'ml_vestido')
    c.p('raiz', 'Cinta', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.44, 0.06, 0.31), 'ml_bordado', 0.5)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), P)
    # moldura dourada às costas (é um quadro!)
    for nome, pos, esc in (('MolduraCima', (0, 0.62, -0.22), (0.9, 0.08, 0.06)), ('MolduraBaixo', (0, -0.32, -0.22), (0.9, 0.08, 0.06)),
                           ('MolduraE', (-0.41, 0.15, -0.22), (0.08, 1.02, 0.06)), ('MolduraD', (0.41, 0.15, -0.22), (0.08, 1.02, 0.06))):
        c.p('tronco', nome, 'CaixaRedonda', pos, (0, 0, 0), esc, 'ml_moldura', 0.4)
    c.p('tronco', 'Tela', 'CaixaRedonda', (0, 0.15, -0.24), (0, 0, 0), (0.78, 0.9, 0.02), 'ml_tela', 0.2)
    for x, y in ((-0.41, 0.62), (0.41, 0.62), (-0.41, -0.32), (0.41, -0.32)):
        c.p('tronco', 'Canto%d%d' % (int(x > 0), int(y > 0)), 'Esfera', (x, y, -0.2), (0, 0, 0), (0.12, 0.12, 0.08), 'ml_moldura_esc')
    # cabeça: sem sobrancelhas, olhar meio fechado de quem sabe tudo, sorriso enigmático
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.72, 0.7, 0.66), P)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.12, 0.36, 0.3), (-4, 19.28 * s, 0), (0.1, 0.12, 0.06), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.14 - 0.03, 0.375, 0.315), (0, 0, 0), (0.028, 0.028, 0.02), 'brilho')
        c.p(K, 'Palpebra' + lado, 'Esfera', (s * 0.12, 0.395, 0.298), (-8, 19.28 * s, 0), (0.118, 0.08, 0.07), P)
        c.p(K, 'Pestana' + lado, 'CaixaRedonda', (s * 0.12, 0.36, 0.322), (0, 19.28 * s, -6 * s), (0.11, 0.012, 0.02), 'ml_cabelo', 0.5)
    c.p(K, 'Sorriso', 'MeioDisco', (0.015, 0.24, 0.31), (10, 0, -6), (0.11, 0.035, 0.03), 'boca')
    c.p(K, 'Covinha', 'Esfera', (0.08, 0.255, 0.3), (0, 0, 0), (0.02, 0.02, 0.01), 'ml_vestido')
    c.p(K, 'Nariz', 'Esfera', (0, 0.3, 0.33), (0, 0, 0), (0.06, 0.08, 0.05), P)
    # cabelo comprido com risca ao meio, a cair pelos ombros, e o véu fino por cima
    c.p(K, 'Cabelo', 'Esfera', (0, 0.47, -0.05), (0, 0, 0), (0.76, 0.56, 0.7), 'ml_cabelo')
    c.p(K, 'Risca', 'CaixaRedonda', (0, 0.66, 0.12), (-30, 0, 0), (0.015, 0.02, 0.2), P, 0.4)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Franja' + lado, 'Esfera', (s * 0.17, 0.55, 0.2), (0, 0, s * -35), (0.3, 0.14, 0.16), 'ml_cabelo')
        for k in range(4):
            c.p(K, 'Madeixa%d' % k + lado, 'Esfera', (s * (0.33 + 0.02 * (k % 2)), 0.33 - k * 0.14, 0.02 - k * 0.02), (0, 0, s * 6), (0.13, 0.2, 0.17), 'ml_cabelo')
    c.p(K, 'CabeloTras', 'CaixaRedonda', (0, 0.12, -0.2), (0, 0, 0), (0.56, 0.5, 0.14), 'ml_cabelo', 0.5)
    c.p(K, 'Veu', 'Esfera', (0, 0.5, -0.06), (0, 0, 0), (0.79, 0.58, 0.73), 'ml_veu')
    return c

# ------------------------------------------------------------------ 27. Dragão Azul (lendário)
def dragao():
    c = Ch(26, 'C26_Dragao', 'Dragão Azul'); esqueleto(c, abrir=16)
    A, B = 'dr_azul', 'dr_barriga'
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.12, 0), (0, 0, 0), (0.21, 0.15, 0.21), A)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.19, 0.12, 0.19), A)
        c.p('canela' + lado, 'Pe' + lado, 'CaixaRedonda', (0, -0.21, 0.05), (0, 0, 0), (0.22, 0.12, 0.3), A, 0.5)
        for k in range(3):
            c.p('canela' + lado, 'Unha%d' % k + lado, 'Cone', ((k - 1) * 0.06, -0.24, 0.2), (90, 0, 0), (0.05, 0.07, 0.05), 'dr_garra')
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.16, 0.13, 0.16), A)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.15, 0.07, 0.15), A)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.15, 0.01), (0, 0, 0), (0.16, 0.16, 0.16), A)
        for k in range(3):
            c.p('antebraco' + lado, 'Garra%d' % k + lado, 'Cone', ((k - 1) * 0.04, -0.21, 0.06), (160, 0, (k - 1) * 15), (0.035, 0.07, 0.035), 'dr_garra')
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.46, 0.24, 0.32), A, 0.45)
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.52, 0.5, 0.34), A, 0.5)
    c.p('tronco', 'Barriga', 'CaixaRedonda', (0, 0.12, 0.12), (0, 0, 0), (0.34, 0.5, 0.14), B, 0.5)
    for k in range(5):
        c.p('tronco', 'Risca%d' % k, 'CaixaRedonda', (0, -0.06 + k * 0.09, 0.19), (0, 0, 0), (0.3, 0.015, 0.02), 'dr_azul_esc', 0.5)
    for k in range(5):
        c.p('tronco', 'Espinho%d' % k, 'Cone', (0, 0.4 - k * 0.11, -0.17 - k * 0.005), (-60, 0, 0), (0.08, 0.13, 0.08), B)
    # asas
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('tronco', 'AsaOsso' + lado, 'Capsula', (s_ * 0.3, 0.42, -0.2), (0, 0, s_ * -55), (0.05, 0.22, 0.05), A)
        for k in range(3):
            c.p('tronco', 'AsaPele%d' % k + lado, 'Esfera', (s_ * (0.28 + k * 0.1), 0.38 - k * 0.05, -0.22), (0, s_ * 10, s_ * (-30 - k * 15)), (0.2, 0.38 - k * 0.06, 0.03), 'dr_asa')
        c.p('tronco', 'AsaGarra' + lado, 'Cone', (s_ * 0.52, 0.62, -0.2), (0, 0, s_ * -30), (0.04, 0.08, 0.04), 'dr_garra')
    # cauda
    for k in range(7):
        t = k / 6.0
        c.p('raiz', 'Cauda%d' % k, 'Esfera', (0.06 * math.sin(t * 3), 0.5 - t * 0.3 + 0.12 * t * t, -0.22 - t * 0.5), (0, 0, 0), (0.2 - t * 0.13, 0.2 - t * 0.13, 0.2 - t * 0.12), A)
    c.p('raiz', 'CaudaPonta', 'Cone', (0.06 * math.sin(3), 0.32, -0.74), (-80, 0, 0), (0.14, 0.16, 0.04), 'dr_chifre')
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.17, 0.05, 0.17), A)
    # cabeça: focinho, narinas, olhos grandes, chifres dourados e crista
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.7, 0.62, 0.64), A)
    c.p(K, 'Focinho', 'Esfera', (0, 0.22, 0.26), (0, 0, 0), (0.46, 0.28, 0.32), A)
    c.p(K, 'FocinhoClaro', 'Esfera', (0, 0.18, 0.29), (0, 0, 0), (0.38, 0.18, 0.28), B)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Narina' + lado, 'Esfera', (s * 0.07, 0.27, 0.41), (0, 0, 0), (0.04, 0.03, 0.02), 'dr_narina')
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.14, 0.41, 0.25), (0, s * 22, 0), (0.15, 0.17, 0.08), 'dr_olho')
        c.p(K, 'Iris' + lado, 'Esfera', (s * 0.135, 0.41, 0.285), (0, s * 22, 0), (0.08, 0.11, 0.04), 'dr_iris')
        c.p(K, 'Pupila' + lado, 'Esfera', (s * 0.133, 0.41, 0.3), (0, s * 22, 0), (0.03, 0.08, 0.02), 'olho')
        c.p(K, 'Sobrolho' + lado, 'CaixaRedonda', (s * 0.14, 0.5, 0.25), (-10, s * 22, s * -15), (0.17, 0.04, 0.06), 'dr_azul_esc', 0.5)
        c.p(K, 'Chifre' + lado, 'Cone', (s * 0.2, 0.58, -0.05), (-35, 0, s * -20), (0.11, 0.3, 0.11), 'dr_chifre')
        c.p(K, 'Orelha' + lado, 'Cone', (s * 0.33, 0.42, -0.04), (0, 0, s * -70), (0.12, 0.17, 0.05), 'dr_asa')
        c.p(K, 'Presa' + lado, 'Cone', (s * 0.12, 0.13, 0.37), (180, 0, 0), (0.04, 0.06, 0.04), 'dr_garra')
    c.p(K, 'Boca', 'MeioDisco', (0, 0.15, 0.39), (14, 0, 0), (0.24, 0.08, 0.05), 'boca')
    for k in range(4):
        c.p(K, 'Crista%d' % k, 'Cone', (0, 0.66 - k * 0.07, -0.05 - k * 0.1), (-40 - k * 15, 0, 0), (0.07, 0.15, 0.07), B)
    c.efeito = 'AuraAzul'
    return c

# ------------------------------------------------------------------ 28. Gavião (preto e branco)
def gaviao():
    c = Ch(27, 'C27_Gaviao', 'Gavião'); esqueleto(c, abrir=16)
    PR, BR = 'gv_preto', 'gv_branco'
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Calca' + lado, 'Esfera', (0, -0.06, 0), (0, 0, 0), (0.22, 0.2, 0.22), PR)
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.14, 0), (0, 0, 0), (0.12, 0.14, 0.12), 'gv_garra')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.1, 0.12, 0.1), 'gv_garra')
        for k in range(3):
            c.p('canela' + lado, 'Dedo%d' % k + lado, 'Capsula', ((k - 1) * 0.06, -0.23, 0.08), (80, (k - 1) * 20, 0), (0.05, 0.08, 0.05), 'gv_garra')
            c.p('canela' + lado, 'Unha%d' % k + lado, 'Cone', ((k - 1) * 0.08, -0.24, 0.17), (100, 0, 0), (0.035, 0.06, 0.035), 'gv_bico_ponta')
        c.p('canela' + lado, 'DedoTras' + lado, 'Capsula', (0, -0.23, -0.06), (-80, 0, 0), (0.05, 0.07, 0.05), 'gv_garra')
        # asas em vez de braços: penas pretas com pontas brancas
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.16, 0.14, 0.16), PR)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.14, 0.08, 0.14), PR)
        for k in range(4):
            c.p('antebraco' + lado, 'Pena%d' % k + lado, 'Esfera', (s_ * 0.03, -0.1 - k * 0.035, -0.04 + k * 0.03), (0, 0, s_ * (10 + k * 6)), (0.09, 0.2, 0.04), PR)
            c.p('antebraco' + lado, 'PenaPonta%d' % k + lado, 'Esfera', (s_ * 0.035, -0.19 - k * 0.035, -0.04 + k * 0.03), (0, 0, s_ * (10 + k * 6)), (0.08, 0.07, 0.042), BR)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.15, 0.04), (0, 0, 0), (0.13, 0.13, 0.13), PR)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.44, 0.24, 0.32), PR, 0.45)
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.5, 0.5, 0.34), PR, 0.5)
    c.p('tronco', 'Peito', 'Esfera', (0, 0.18, 0.1), (0, 0, 0), (0.38, 0.48, 0.2), BR)
    for k in range(8):
        x = (-0.12 + (k % 4) * 0.08); y = 0.28 - (k // 4) * 0.14
        c.p('tronco', 'Malha%d' % k, 'Cone', (x, y, 0.19), (180, 0, 0), (0.05, 0.05, 0.02), PR)
    # cauda em leque (penas pretas e brancas)
    for k in range(5):
        a = (k - 2) * 15
        c.p('raiz', 'Cauda%d' % k, 'CaixaRedonda', (math.sin(math.radians(a)) * 0.12, 0.45, -0.3), (-60, a, 0), (0.09, 0.36, 0.03), BR if k % 2 else PR, 0.5)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.17, 0.05, 0.17), BR)
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.66, 0.62, 0.64), BR)
    c.p(K, 'Capuz', 'Esfera', (0, 0.42, -0.06), (0, 0, 0), (0.68, 0.52, 0.62), PR)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Mascara' + lado, 'Esfera', (s * 0.16, 0.38, 0.22), (0, s * 25, s * 10), (0.24, 0.12, 0.1), PR)
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.14, 0.38, 0.27), (0, s * 22, 0), (0.12, 0.12, 0.06), 'gv_iris')
        c.p(K, 'Pupila' + lado, 'Esfera', (s * 0.135, 0.38, 0.298), (0, s * 22, 0), (0.055, 0.07, 0.02), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.15 - 0.02, 0.405, 0.31), (0, 0, 0), (0.025, 0.025, 0.015), 'brilho')
        c.p(K, 'Sobrolho' + lado, 'CaixaRedonda', (s * 0.14, 0.46, 0.27), (-10, s * 22, s * -22), (0.18, 0.045, 0.06), PR, 0.5)
    # bico adunco amarelo
    c.p(K, 'Bico', 'Esfera', (0, 0.28, 0.33), (0, 0, 0), (0.18, 0.15, 0.2), 'gv_bico')
    c.p(K, 'BicoGancho', 'Cone', (0, 0.25, 0.42), (150, 0, 0), (0.08, 0.13, 0.08), 'gv_bico_ponta')
    c.p(K, 'BicoBaixo', 'Esfera', (0, 0.21, 0.31), (0, 0, 0), (0.12, 0.06, 0.12), 'gv_bico')
    # crista de penas para trás
    for k in range(5):
        c.p(K, 'Crista%d' % k, 'Esfera', ((k - 2) * 0.07, 0.62 - abs(k - 2) * 0.03, -0.2), (-50, 0, (k - 2) * -12), (0.07, 0.24, 0.05), PR if k % 2 == 0 else BR)
    c.efeito = 'AuraPB'
    return c

# ------------------------------------------------------------------ 29. Coxinha (meme, como a Francesinha)
def coxinha():
    c = Ch(28, 'C28_Coxinha', 'Coxinha')
    c.g('tronco', 'raiz', 'Tronco', (0, 0.5, 0))
    c.g('pernaE', 'raiz', 'PernaE', (-0.14, 0.42, 0)); c.g('canelaE', 'pernaE', 'CanelaE', (0, -0.2, 0))
    c.g('pernaD', 'raiz', 'PernaD', (0.14, 0.42, 0)); c.g('canelaD', 'pernaD', 'CanelaD', (0, -0.2, 0))
    c.g('bracoE', 'tronco', 'BracoE', (-0.36, 0.22, 0), (0, 0, -14)); c.g('antebracoE', 'bracoE', 'AntebracoE', (0, -0.22, 0))
    c.g('bracoD', 'tronco', 'BracoD', (0.36, 0.22, 0), (0, 0, 14)); c.g('antebracoD', 'bracoD', 'AntebracoD', (0, -0.22, 0))
    c.g('cabeca', 'tronco', 'Cabeca', (0, 0.42, 0))
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.12, 0.12, 0.12), 'cx_perna')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.12, 0.1, 0.12), 'cx_perna')
        c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.19, 0.045), (0, 0, 0), (0.2, 0.12, 0.3), 'cx_tenis', 0.4)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.235, 0.045), (0, 0, 0), (0.206, 0.04, 0.306), 'branco', 0.3)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.1, 0.12, 0.1), 'cx_perna')
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.1, 0.07, 0.1), 'cx_perna')
        c.p('antebraco' + lado, 'Luva' + lado, 'Esfera', (0, -0.14, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), 'branco')
    # corpo em gota: base redonda, guardanapo de papel à volta, panado com migalhas
    c.p('tronco', 'Base', 'Esfera', (0, 0.06, 0), (0, 0, 0), (0.72, 0.62, 0.66), 'cx_massa')
    c.p('tronco', 'Guardanapo', 'Cone', (0, -0.27, 0), (0, 0, 0), (0.78, 0.22, 0.72), 'cx_guardanapo')
    for k in range(10):
        a = k * 36
        c.p('tronco', 'Dobra%d' % k, 'CaixaRedonda', (math.sin(math.radians(a)) * 0.36, -0.2, math.cos(math.radians(a)) * 0.33), (0, a, 10), (0.03, 0.14, 0.06), 'cx_guardanapo', 0.4)
    rng = [(0.18, 0.24, 0.27), (-0.22, 0.12, 0.27), (0.27, -0.02, 0.22), (-0.08, 0.3, 0.28), (0.05, -0.12, 0.31), (-0.3, -0.05, 0.18),
           (0.3, 0.2, 0.12), (-0.25, 0.28, 0.1), (0.0, 0.05, -0.33), (0.2, 0.1, -0.28), (-0.2, 0.0, -0.28)]
    for k, (x, y, z) in enumerate(rng):
        c.p('tronco', 'Migalha%d' % k, 'Esfera', (x, y, z), (0, 0, 0), (0.05, 0.035, 0.04), 'cx_massa_esc')
    # cara na barriga
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p('tronco', 'Olho' + lado, 'Esfera', (s * 0.12, 0.13, 0.31), (0, s * 15, 0), (0.11, 0.15, 0.05), 'olho')
        c.p('tronco', 'Brilho' + lado, 'Esfera', (s * 0.12 - 0.02, 0.165, 0.333), (0, 0, 0), (0.035, 0.035, 0.02), 'brilho')
        c.p('tronco', 'Bochecha' + lado, 'Esfera', (s * 0.2, 0.02, 0.28), (0, 0, 0), (0.08, 0.045, 0.03), 'cx_bochecha')
        c.p('tronco', 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.12, 0.25, 0.3), (-10, s * 15, s * -8), (0.11, 0.025, 0.03), 'cx_massa_esc', 0.5)
    c.p('tronco', 'Boca', 'MeioDisco', (0, 0.0, 0.322), (10, 0, 0), (0.15, 0.1, 0.04), 'boca')
    c.p('tronco', 'Dentes', 'CaixaRedonda', (0, -0.005, 0.338), (10, 0, 0), (0.12, 0.022, 0.02), 'dente', 0.5)
    # bico da coxinha (a cabeça), com uma dentada a mostrar o frango e o catupiry a escorrer
    K = 'cabeca'
    c.p(K, 'Bico', 'Cone', (0, -0.18, 0), (0, 0, 0), (0.6, 0.62, 0.56), 'cx_massa')
    c.p(K, 'Dentada', 'Esfera', (0.06, 0.2, 0.08), (0, 0, 20), (0.2, 0.12, 0.18), 'cx_frango')
    for k in range(6):
        c.p(K, 'Fio%d' % k, 'Capsula', (0.02 + (k % 3) * 0.04, 0.22, 0.04 + (k // 3) * 0.05), (60, k * 30, 0), (0.025, 0.05, 0.025), 'cx_pao')
    c.p(K, 'Catupiry', 'Esfera', (0.08, 0.25, 0.12), (0, 0, 0), (0.12, 0.07, 0.12), 'cx_catupiry')
    for k, (x, z, l) in enumerate(((0.15, 0.16, 0.12), (0.02, 0.18, 0.08), (0.12, 0.05, 0.1))):
        c.p(K, 'Escorre%d' % k, 'Capsula', (x, 0.17, z), (0, 0, 0), (0.04, l, 0.04), 'cx_catupiry')
    c.p(K, 'Ponta', 'Esfera', (-0.02, 0.38, -0.02), (0, 0, 0), (0.08, 0.06, 0.08), 'cx_massa')
    return c

# ------------------------------------------------------------------ 30. Paula (o Paulo versão feminina)
def paula():
    c = Ch(29, 'C29_Paula', 'Paula'); esqueleto(c)
    # o corpo e a t-shirt do Paulo, a cabeça sem o cabelo nem as sobrancelhas grossas
    copia_de(c, 0, excluir=lambda n: n.startswith('Cabelo') or n.startswith('Onda') or n.startswith('Sobrancelha') or n.startswith('Sorriso') or n.startswith('Dentes')
             or n.startswith('Perna') or n == 'Anca')
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.15, 0.1519, 0.15), 'paulo_pele')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.15, 0.1181, 0.15), 'paulo_pele')
    # saia de ganga
    c.p('raiz', 'Saia', 'Cone', (0, 0.4, 0), (0, 0, 0), (0.56, 0.32, 0.44), 'calca_ganga')
    c.p('raiz', 'Cos', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.44, 0.08, 0.31), 'calca_ganga', 0.5)
    K = 'cabeca'
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.125, 0.48, 0.2873), (-18, 21.3 * s, -14 * s), (0.12, 0.018, 0.03), 'pa_cabelo', 0.5)
        for k in range(3):
            c.p(K, 'Pestana%d' % k + lado, 'CaixaRedonda', (s * (0.08 + k * 0.04), 0.44 + (0.01 if k == 1 else 0), 0.31), (0, 19 * s, s * (-30 + k * 30)), (0.012, 0.05, 0.012), 'pa_cabelo', 0.5)
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.2, 0.27, 0.27), (0, 0, 0), (0.08, 0.045, 0.03), 'pa_bochecha')
        c.p(K, 'Brinco' + lado, 'Cilindro', (s * 0.36, 0.22, 0.0), (0, 0, 90), (0.1, 0.008, 0.1), 'pa_brinco')
    c.p(K, 'Sorriso', 'MeioDisco', (0, 0.235, 0.3025), (14, 0, 0), (0.17, 0.11, 0.07), 'pa_batom')
    c.p(K, 'Dentes', 'CaixaRedonda', (0, 0.223, 0.3167), (14, 0, 0), (0.14, 0.03, 0.04), 'dente', 0.5)
    # cabelo comprido e cacheado, com volume
    c.p(K, 'Cabelo', 'Esfera', (0, 0.46, -0.07), (0, 0, 0), (0.82, 0.68, 0.74), 'pa_cabelo')
    for k in range(7):
        x = -0.27 + k * 0.09
        c.p(K, 'CachoFrente%d' % k, 'Esfera', (x, 0.6 + 0.05 * math.cos(x * 6), 0.2 - abs(x) * 0.3), (0, 0, 0), (0.13, 0.11, 0.13), 'pa_cabelo')
    for s, lado in ((-1, 'E'), (1, 'D')):
        for k in range(5):
            c.p(K, 'Cacho%d' % k + lado, 'Esfera', (s * (0.34 + 0.03 * (k % 2)), 0.42 - k * 0.12, -0.04 - k * 0.03), (0, 0, 0), (0.16, 0.15, 0.16), 'pa_cabelo')
    for k in range(6):
        c.p(K, 'CachoTras%d' % k, 'Esfera', ((k % 3 - 1) * 0.16, 0.25 - (k // 3) * 0.15, -0.28), (0, 0, 0), (0.18, 0.17, 0.16), 'pa_cabelo')
    return c

def lote3():
    return [mentelisa(), dragao(), gaviao(), coxinha(), paula()]
